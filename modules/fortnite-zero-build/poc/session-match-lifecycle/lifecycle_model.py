"""Pure offline reference model for FTNZB session/match lifecycle v0.1.0."""
from dataclasses import dataclass, field
from enum import Enum

class MatchState(str, Enum):
    NO_MATCH = "NO_MATCH"
    MATCH_CANDIDATE = "MATCH_CANDIDATE"
    MATCH_ACTIVE = "MATCH_ACTIVE"
    MATCH_ENDED = "MATCH_ENDED"
    MATCH_AMBIGUOUS = "MATCH_AMBIGUOUS"

class Decision(str, Enum):
    ACCEPTED_START = "ACCEPTED_START"
    ACCEPTED_END = "ACCEPTED_END"
    ACCEPTED_OBSERVATION = "ACCEPTED_OBSERVATION"
    DUPLICATE = "DUPLICATE"
    REJECTED_INVALID_PROVENANCE = "REJECTED_INVALID_PROVENANCE"
    REJECTED_INVALID_SCHEMA = "REJECTED_INVALID_SCHEMA"
    REJECTED_STALE_GENERATION = "REJECTED_STALE_GENERATION"
    REJECTED_PROVIDER_GATE = "REJECTED_PROVIDER_GATE"
    REJECTED_MODE_GATE = "REJECTED_MODE_GATE"
    REJECTED_GAP = "REJECTED_GAP"
    REJECTED_ORPHAN_END = "REJECTED_ORPHAN_END"
    REJECTED_UNKNOWN_EVENT = "REJECTED_UNKNOWN_EVENT"
    REJECTED_NO_ACTIVE_EPOCH = "REJECTED_NO_ACTIVE_EPOCH"

@dataclass
class LifecycleModel:
    app_instance_id: str
    provider_generation: int | None = None
    connected: bool = False
    healthy: bool = False
    subscribed: bool = False
    mode: str = "UNKNOWN"
    mode_fresh: bool = False
    mode_conflict: bool = False
    match_state: MatchState = MatchState.NO_MATCH
    epoch_counter: int = 0
    active_epoch_id: str | None = None
    gap_detected: bool = False
    gap_generation: int | None = None
    gap_recovery_generation: int | None = None
    buffer_configured: bool = False
    seen_observation_ids: set[str] = field(default_factory=set)

    def configure_provider(self, generation: int, *, connected: bool, healthy: bool, subscribed: bool) -> None:
        if self.provider_generation != generation:
            self.provider_generation = generation
            self.active_epoch_id = None
            self.match_state = MatchState.NO_MATCH
            self.mode, self.mode_fresh, self.mode_conflict = "UNKNOWN", False, False
            self.buffer_configured = False
            self.gap_recovery_generation = generation if self.gap_detected and generation != self.gap_generation else None
        self.connected, self.healthy, self.subscribed = connected, healthy, subscribed

    def configure_mode(self, mode: str, *, generation: int, fresh: bool, conflict: bool = False) -> None:
        if generation != self.provider_generation:
            self.mode, self.mode_fresh, self.mode_conflict = "UNKNOWN", False, True
            self._suspend_if_active()
            return
        self.mode = mode if mode in {"ZERO_BUILD", "NON_ZERO_BUILD"} else "UNKNOWN"
        self.mode_fresh, self.mode_conflict = fresh, conflict
        if not self._mode_ready:
            self._suspend_if_active()

    def configure_buffer(self, *, generation: int, configured: bool) -> None:
        if generation == self.provider_generation:
            self.buffer_configured = configured

    def detect_gap(self) -> None:
        self.gap_detected = True
        self.gap_generation = self.provider_generation
        self.gap_recovery_generation = None
        self._suspend_if_active()

    def restart(self, new_app_instance_id: str) -> None:
        self.app_instance_id = new_app_instance_id
        self.provider_generation = None
        self.connected = self.healthy = self.subscribed = False
        self.mode, self.mode_fresh, self.mode_conflict = "UNKNOWN", False, False
        self.match_state, self.active_epoch_id = MatchState.NO_MATCH, None
        self.gap_detected = False
        self.gap_generation = self.gap_recovery_generation = None
        self.buffer_configured = False
        self.seen_observation_ids.clear()
        self.epoch_counter = 0

    @property
    def _provider_ready(self) -> bool:
        return self.provider_generation is not None and self.connected and self.healthy and self.subscribed

    @property
    def _mode_ready(self) -> bool:
        return self.mode == "ZERO_BUILD" and self.mode_fresh and not self.mode_conflict

    @property
    def observation_eligible(self) -> bool:
        return self._provider_ready and self._mode_ready and self.match_state == MatchState.MATCH_ACTIVE and self.active_epoch_id is not None and not self.gap_detected

    def apply(self, event: dict) -> Decision:
        """Admit a minimized synthetic event; never emits commands or targets."""
        oid = event.get("observation_id")
        if not isinstance(oid, str) or not oid.strip():
            return Decision.REJECTED_INVALID_PROVENANCE
        if oid in self.seen_observation_ids:
            return Decision.DUPLICATE
        self.seen_observation_ids.add(oid)
        if event.get("provenance_valid") is not True:
            return Decision.REJECTED_INVALID_PROVENANCE
        if event.get("schema_valid") is not True:
            return Decision.REJECTED_INVALID_SCHEMA
        if event.get("generation") != self.provider_generation:
            return Decision.REJECTED_STALE_GENERATION
        kind = event.get("kind")
        if kind not in {"matchStart", "matchEnd", "observation"}:
            return Decision.REJECTED_UNKNOWN_EVENT
        if not self._provider_ready:
            if kind == "matchStart": self.match_state = MatchState.MATCH_CANDIDATE
            return Decision.REJECTED_PROVIDER_GATE
        if not self._mode_ready:
            if kind == "matchStart": self.match_state = MatchState.MATCH_CANDIDATE
            return Decision.REJECTED_MODE_GATE
        if self.gap_detected:
            can_recover = (kind == "matchStart" and self.gap_recovery_generation == self.provider_generation
                           and self.buffer_configured and self.provider_generation != self.gap_generation)
            if not can_recover:
                return Decision.REJECTED_GAP
            self.gap_detected = False
            self.gap_generation = self.gap_recovery_generation = None
        if kind == "matchStart":
            if self.match_state == MatchState.MATCH_ACTIVE:
                return Decision.DUPLICATE
            self.epoch_counter += 1
            self.active_epoch_id = f"{self.app_instance_id}:epoch:{self.epoch_counter}"
            self.match_state = MatchState.MATCH_ACTIVE
            return Decision.ACCEPTED_START
        if kind == "matchEnd":
            if self.match_state != MatchState.MATCH_ACTIVE or self.active_epoch_id is None:
                return Decision.REJECTED_ORPHAN_END
            self.active_epoch_id = None
            self.match_state = MatchState.MATCH_ENDED
            return Decision.ACCEPTED_END
        return Decision.ACCEPTED_OBSERVATION if self.observation_eligible else Decision.REJECTED_NO_ACTIVE_EPOCH

    def _suspend_if_active(self) -> None:
        if self.match_state in {MatchState.MATCH_ACTIVE, MatchState.MATCH_CANDIDATE}:
            self.match_state, self.active_epoch_id = MatchState.MATCH_AMBIGUOUS, None
