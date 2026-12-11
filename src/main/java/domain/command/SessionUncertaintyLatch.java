package domain.command;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.concurrent.atomic.AtomicReference;

/**
 * Fail-closed bridge-session uncertainty state shared across service reconstruction.
 * Only the recovery coordinator may complete or abort an explicit recovery transition.
 */
public final class SessionUncertaintyLatch {
    public enum State { CLEAR, LATCHED, RECOVERING }

    /** Redacted, immutable summary shown to the user during explicit recovery. */
    public record UnresolvedOutcome(
            String commandId,
            CommandAdmissionQueue.Kind kind,
            long bridgeSessionGeneration,
            String reasonCode) {
        public UnresolvedOutcome {
            if (commandId == null || commandId.isBlank() || commandId.length() > 128
                    || !commandId.equals(commandId.strip())
                    || commandId.codePoints().anyMatch(Character::isISOControl)) {
                throw new IllegalArgumentException("Unresolved command ID must be canonical");
            }
            Objects.requireNonNull(kind, "kind");
            if (bridgeSessionGeneration < 0) {
                throw new IllegalArgumentException("Unresolved source session generation must be nonnegative");
            }
            if (reasonCode == null || !reasonCode.matches("[A-Z][A-Z0-9_]{0,63}")) {
                throw new IllegalArgumentException("Unresolved reason must be a stable uppercase identifier");
            }
        }
    }

    private record Snapshot(State state, List<UnresolvedOutcome> unresolvedOutcomes) {
        private Snapshot {
            unresolvedOutcomes = List.copyOf(unresolvedOutcomes);
        }
    }

    private final AtomicReference<Snapshot> snapshot =
            new AtomicReference<>(new Snapshot(State.CLEAR, List.of()));

    /**
     * Records ambiguous delivery without discarding other unresolved commands.
     * This matters while dispatch concurrency remains a separate open gate.
     */
    public void markUncertain(UnresolvedOutcome outcome) {
        Objects.requireNonNull(outcome, "outcome");
        while (true) {
            Snapshot current = snapshot.get();
            List<UnresolvedOutcome> unresolved = new ArrayList<>(current.unresolvedOutcomes());
            boolean alreadyRecorded = unresolved.stream()
                    .anyMatch(existing -> existing.commandId().equals(outcome.commandId()));
            if (!alreadyRecorded) unresolved.add(outcome);
            Snapshot latched = new Snapshot(State.LATCHED, unresolved);
            if (snapshot.compareAndSet(current, latched)) return;
        }
    }

    public boolean isLatched() {
        return snapshot.get().state() != State.CLEAR;
    }

    public List<UnresolvedOutcome> unresolvedOutcomes() {
        return snapshot.get().unresolvedOutcomes();
    }

    /** Only ordinary activation is blocked; a new explicit Stop retains its normal gates. */
    public boolean blocks(CommandAdmissionQueue.Kind kind) {
        return kind == CommandAdmissionQueue.Kind.ACTIVATE
                && snapshot.get().state() != State.CLEAR;
    }

    boolean beginRecovery() {
        while (true) {
            Snapshot current = snapshot.get();
            if (current.state() != State.LATCHED || current.unresolvedOutcomes().isEmpty()) return false;
            Snapshot recovering = new Snapshot(State.RECOVERING, current.unresolvedOutcomes());
            if (snapshot.compareAndSet(current, recovering)) return true;
        }
    }

    boolean isRecoveryInProgress() {
        return snapshot.get().state() == State.RECOVERING;
    }

    boolean abortRecovery() {
        while (true) {
            Snapshot current = snapshot.get();
            if (current.state() != State.RECOVERING) return false;
            if (snapshot.compareAndSet(current,
                    new Snapshot(State.LATCHED, current.unresolvedOutcomes()))) return true;
        }
    }

    boolean completeRecovery() {
        while (true) {
            Snapshot current = snapshot.get();
            if (current.state() != State.RECOVERING) return false;
            if (snapshot.compareAndSet(current, new Snapshot(State.CLEAR, List.of()))) return true;
        }
    }
}
