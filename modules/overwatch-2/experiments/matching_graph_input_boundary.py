"""Immutable validation and canonicalization boundary for synthetic matching graphs.

This module is intentionally isolated from the production evaluator. It uses
exact Fraction arithmetic and preserves the original immutable input snapshot.
"""
from dataclasses import dataclass
from fractions import Fraction
from typing import Optional, Tuple


Partition = Tuple[str, str, str, str]


@dataclass(frozen=True)
class IntervalNode:
    node_id: str
    start_frame: int
    end_frame: int
    partition: Optional[Tuple[str, ...]]


@dataclass(frozen=True)
class CandidateEdge:
    prediction_id: str
    truth_id: str
    iou: Fraction


@dataclass(frozen=True)
class MatchingGraphInput:
    predictions: Tuple[IntervalNode, ...]
    truths: Tuple[IntervalNode, ...]
    candidate_edges: Tuple[CandidateEdge, ...]
    threshold: Fraction


@dataclass(frozen=True)
class MatchingEdge:
    prediction_id: str
    truth_id: str
    iou: Fraction


@dataclass(frozen=True)
class NormalizedMatchingGraph:
    raw_snapshot: MatchingGraphInput
    prediction_ids: Tuple[str, ...]
    truth_ids: Tuple[str, ...]
    edges: Tuple[MatchingEdge, ...]
    threshold: Fraction


class MatchingGraphValidationError(ValueError):
    """Stable machine-readable validation failure."""

    def __init__(self, code: str, input_path: str, message: str) -> None:
        self.code = code
        self.input_path = input_path
        self.message = message
        super().__init__(f"{code} at {input_path}: {message}")


def _reject(code: str, path: str, message: str) -> None:
    raise MatchingGraphValidationError(code, path, message)


def _validate_partition(partition: object, path: str) -> Partition:
    if partition is None:
        _reject(
            "PARTITION_METADATA_OMITTED",
            path,
            "partition metadata must be explicitly supplied",
        )
    if isinstance(partition, tuple) and len(partition) == 0:
        _reject(
            "PARTITION_METADATA_EMPTY",
            path,
            "an explicitly empty partition is not a valid partition",
        )
    if not isinstance(partition, tuple) or len(partition) != 4:
        _reject(
            "INVALID_PARTITION_METADATA",
            path,
            "partition must be a four-item tuple",
        )
    for index, value in enumerate(partition):
        if not isinstance(value, str) or not value.strip():
            _reject(
                "INVALID_PARTITION_METADATA",
                f"{path}[{index}]",
                "partition components must be non-empty strings",
            )
    return partition  # type: ignore[return-value]


def _validate_nodes(nodes: object, collection_name: str) -> Tuple[IntervalNode, ...]:
    if not isinstance(nodes, tuple):
        _reject(
            "INVALID_NODE_COLLECTION",
            collection_name,
            "node collection must be an immutable tuple",
        )

    seen = set()
    validated = []
    for index, node in enumerate(nodes):
        path = f"{collection_name}[{index}]"
        if not isinstance(node, IntervalNode):
            _reject("INVALID_NODE", path, "expected an IntervalNode")
        if not isinstance(node.node_id, str) or not node.node_id.strip():
            _reject("INVALID_NODE_ID", f"{path}.node_id", "node ID must be a non-empty string")
        if node.node_id in seen:
            _reject("DUPLICATE_NODE_ID", f"{path}.node_id", "node ID is duplicated in this namespace")
        seen.add(node.node_id)

        if (
            isinstance(node.start_frame, bool)
            or not isinstance(node.start_frame, int)
            or isinstance(node.end_frame, bool)
            or not isinstance(node.end_frame, int)
            or node.start_frame < 0
            or node.end_frame < 0
        ):
            _reject(
                "INVALID_FRAME_COORDINATE",
                path,
                "frame coordinates must be nonnegative integers, not booleans",
            )
        if node.end_frame <= node.start_frame:
            _reject(
                "INVALID_INTERVAL",
                path,
                "interval must be non-empty and half-open with end_frame > start_frame",
            )
        _validate_partition(node.partition, f"{path}.partition")
        validated.append(node)
    return tuple(validated)


def _temporal_iou(left: IntervalNode, right: IntervalNode) -> Fraction:
    intersection = max(
        0,
        min(left.end_frame, right.end_frame)
        - max(left.start_frame, right.start_frame),
    )
    union = max(left.end_frame, right.end_frame) - min(
        left.start_frame, right.start_frame
    )
    return Fraction(intersection, union)


def normalize_matching_graph(raw: MatchingGraphInput) -> NormalizedMatchingGraph:
    """Validate the complete admissible edge set and return canonical immutable data.

    The caller supplies the candidate edge set. Every supplied edge is checked,
    and the supplied identities must equal the full set implied by nodes,
    partitions, exact temporal IoU, and the inclusive threshold.
    """
    if not isinstance(raw, MatchingGraphInput):
        _reject("INVALID_GRAPH_INPUT", "input", "expected MatchingGraphInput")

    if not isinstance(raw.threshold, Fraction) or not (
        Fraction(0, 1) < raw.threshold <= Fraction(1, 1)
    ):
        _reject(
            "INVALID_THRESHOLD",
            "threshold",
            "threshold must be an exact Fraction satisfying 0 < threshold <= 1",
        )

    predictions = _validate_nodes(raw.predictions, "predictions")
    truths = _validate_nodes(raw.truths, "truths")
    if not isinstance(raw.candidate_edges, tuple):
        _reject(
            "INVALID_EDGE_COLLECTION",
            "candidate_edges",
            "candidate edge collection must be an immutable tuple",
        )

    prediction_by_id = {node.node_id: node for node in predictions}
    truth_by_id = {node.node_id: node for node in truths}
    supplied = {}
    validated_edges = []

    for index, edge in enumerate(raw.candidate_edges):
        path = f"candidate_edges[{index}]"
        if not isinstance(edge, CandidateEdge):
            _reject("INVALID_EDGE", path, "expected a CandidateEdge")
        if not isinstance(edge.prediction_id, str) or not isinstance(edge.truth_id, str):
            _reject("INVALID_EDGE_IDENTITY", path, "edge endpoint IDs must be strings")
        if edge.prediction_id not in prediction_by_id or edge.truth_id not in truth_by_id:
            _reject(
                "UNKNOWN_EDGE_ENDPOINT",
                path,
                "edge must reference one known prediction and one known truth",
            )

        identity = (edge.prediction_id, edge.truth_id)
        if identity in supplied:
            _reject(
                "DUPLICATE_EDGE_IDENTITY",
                path,
                "candidate edge identity must occur exactly once",
            )
        supplied[identity] = edge

        if not isinstance(edge.iou, Fraction):
            _reject(
                "EDGE_IOU_NOT_FRACTION",
                f"{path}.iou",
                "edge IoU must be represented by fractions.Fraction",
            )

        prediction = prediction_by_id[edge.prediction_id]
        truth = truth_by_id[edge.truth_id]
        if prediction.partition != truth.partition:
            _reject(
                "EDGE_PARTITION_MISMATCH",
                path,
                "prediction and truth partition tuples must match exactly",
            )

        expected_iou = _temporal_iou(prediction, truth)
        if edge.iou != expected_iou:
            _reject(
                "EDGE_IOU_MISMATCH",
                f"{path}.iou",
                f"supplied IoU {edge.iou} differs from recomputed exact IoU {expected_iou}",
            )
        if expected_iou < raw.threshold:
            if expected_iou == 0:
                _reject(
                    "EXTRA_INADMISSIBLE_EDGE",
                    path,
                    "disjoint or otherwise ineligible pair cannot be supplied as an edge",
                )
            _reject(
                "EDGE_BELOW_THRESHOLD",
                path,
                "candidate edge IoU is below the inclusive threshold",
            )

        validated_edges.append(MatchingEdge(edge.prediction_id, edge.truth_id, expected_iou))

    admissible = set()
    for prediction in predictions:
        for truth in truths:
            if prediction.partition != truth.partition:
                continue
            if _temporal_iou(prediction, truth) >= raw.threshold:
                admissible.add((prediction.node_id, truth.node_id))

    supplied_identities = set(supplied)
    missing = sorted(admissible - supplied_identities)
    if missing:
        prediction_id, truth_id = missing[0]
        _reject(
            "MISSING_ADMISSIBLE_EDGE",
            "candidate_edges",
            f"missing admissible edge ({prediction_id!r}, {truth_id!r})",
        )

    extra = sorted(supplied_identities - admissible)
    if extra:
        prediction_id, truth_id = extra[0]
        _reject(
            "EXTRA_INADMISSIBLE_EDGE",
            "candidate_edges",
            f"unexpected inadmissible edge ({prediction_id!r}, {truth_id!r})",
        )

    return NormalizedMatchingGraph(
        raw_snapshot=raw,
        prediction_ids=tuple(sorted(prediction_by_id)),
        truth_ids=tuple(sorted(truth_by_id)),
        edges=tuple(
            sorted(
                validated_edges,
                key=lambda item: (item.prediction_id, item.truth_id),
            )
        ),
        threshold=raw.threshold,
    )
