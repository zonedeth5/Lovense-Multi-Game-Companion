from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction
from collections import Counter, defaultdict
from typing import Optional, Iterable

@dataclass(frozen=True)
class Frame:
    decoder_index: int
    ordinal: Optional[int]
    pts: Optional[int]
    tb_num: Optional[int]
    tb_den: Optional[int]
    segment: str
    @property
    def exact_time(self):
        if self.pts is None or self.tb_num is None or self.tb_den is None:
            return None
        if self.tb_num <= 0 or self.tb_den <= 0:
            return None
        return Fraction(self.pts * self.tb_num, self.tb_den)

@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    segment: str
    start: int
    end: int

@dataclass(frozen=True)
class Observation:
    chunk_id: str
    segment: str
    marker_ordinal: Optional[int]
    role: str = "primary"

@dataclass(frozen=True)
class Result:
    status: str
    gaps: tuple[int, ...]
    excess: tuple[tuple[int, int], ...]
    errors: tuple[str, ...]
    unresolved: tuple[str, ...]
    quarantined_decoder_indices: tuple[int, ...]

def exact_time(pts: int, tb_num: int, tb_den: int) -> Fraction:
    if tb_num <= 0 or tb_den <= 0:
        raise ValueError("time base must be positive")
    return Fraction(pts * tb_num, tb_den)

def verify(frames: Iterable[Frame], chunks: Iterable[Chunk],
           observations: Iterable[Observation], segment_domains: dict[str, tuple[int,int]]) -> Result:
    frames = tuple(frames); chunks = tuple(chunks); observations = tuple(observations)
    errors, unresolved = [], []
    by_ord = {}
    for f in frames:
        if f.ordinal is None or f.exact_time is None:
            continue
        if f.ordinal in by_ord:
            errors.append("duplicate_source_ordinal")
        by_ord[f.ordinal] = f
    eligible = by_ord
    quarantined = tuple(sorted(f.decoder_index for f in frames if f.ordinal is None or f.exact_time is None))

    for seg, (lo, hi) in segment_domains.items():
        if lo >= hi:
            errors.append(f"empty_or_reversed_domain:{seg}")
            continue
        actual = {ordinal for ordinal, frame in eligible.items() if frame.segment == seg}
        expected = set(range(lo, hi))
        if actual != expected:
            errors.append(f"source_ordinal_domain_mismatch:{seg}")
        seg_chunks = sorted((c for c in chunks if c.segment == seg), key=lambda c:(c.start,c.end,c.chunk_id))
        if not seg_chunks:
            errors.append(f"missing_chunks:{seg}")
            continue
        if seg_chunks[0].start != lo or seg_chunks[-1].end != hi:
            errors.append(f"outer_boundary_mismatch:{seg}")
        for c in seg_chunks:
            if c.start >= c.end:
                errors.append(f"empty_chunk:{c.chunk_id}")
            if c.start < lo or c.end > hi:
                errors.append(f"chunk_outside_domain:{c.chunk_id}")
        for left, right in zip(seg_chunks, seg_chunks[1:]):
            if left.end != right.start:
                errors.append(f"partition_gap_or_overlap:{left.chunk_id}:{right.chunk_id}")
        time_groups = defaultdict(list)
        for ordinal, frame in eligible.items():
            if frame.segment == seg:
                time_groups[frame.exact_time].append(ordinal)
        for same_time in time_groups.values():
            if len(same_time) > 1:
                owners = {c.chunk_id for c in seg_chunks
                          if any(c.start <= o < c.end for o in same_time)}
                if len(owners) > 1:
                    errors.append(f"equal_pts_group_split:{seg}:{min(same_time)}")

    chunk_by_id = {c.chunk_id:c for c in chunks}
    counts = Counter()
    for ob in observations:
        chunk = chunk_by_id.get(ob.chunk_id)
        if chunk is None:
            errors.append(f"unknown_chunk:{ob.chunk_id}")
            continue
        if chunk.segment != ob.segment:
            errors.append(f"cross_segment_observation:{ob.chunk_id}")
            continue
        if ob.role == "unresolved" or ob.marker_ordinal is None:
            unresolved.append(f"unresolved_correspondence:{ob.chunk_id}")
            continue
        frame = eligible.get(ob.marker_ordinal)
        if frame is None:
            errors.append(f"unknown_or_quarantined_marker:{ob.marker_ordinal}")
            continue
        if frame.segment != ob.segment:
            errors.append(f"observation_segment_mismatch:{ob.marker_ordinal}")
            continue
        if ob.role == "context":
            continue
        if ob.role != "primary":
            errors.append(f"unknown_observation_role:{ob.role}")
            continue
        if not (chunk.start <= ob.marker_ordinal < chunk.end):
            errors.append(f"primary_marker_outside_owning_interval:{ob.marker_ordinal}")
            continue
        counts[ob.marker_ordinal] += 1

    gaps = tuple(sorted(o for o in eligible if counts[o] == 0 and eligible[o].segment in segment_domains))
    excess = tuple(sorted((o,n) for o,n in counts.items() if n > 1))
    if gaps and not unresolved:
        errors.append("physical_primary_gap")
    if excess:
        errors.append("physical_primary_duplicate")
    for ordinal, frame in eligible.items():
        domain = segment_domains.get(frame.segment)
        if domain is None or not (domain[0] <= ordinal < domain[1]):
            errors.append(f"eligible_ordinal_outside_domain:{ordinal}")
    status = "FAIL" if errors else ("UNKNOWN" if unresolved or gaps else "PASS")
    return Result(status, gaps, excess, tuple(sorted(set(errors))),
                  tuple(sorted(unresolved)), quarantined)
