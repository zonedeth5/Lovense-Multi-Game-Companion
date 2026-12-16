package lmgc;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.function.Consumer;

/** Simulated device: records calls, never touches the network. Default on first launch. */
public final class DryRunTransport implements DeviceTransport {
    private final List<String> calls = Collections.synchronizedList(new ArrayList<>());
    private final Consumer<String> log;

    public DryRunTransport(Consumer<String> log) {
        this.log = log == null ? s -> { } : log;
    }

    @Override
    public Health getToys() {
        calls.add("GetToys");
        return new Health(true, 1, List.of("dryrun-toy-1"), "dry-run: 1 simulated toy");
    }

    @Override
    public void vibrate(int level, int seconds) {
        calls.add("Vibrate:" + level + "/" + seconds + "s");
        log.accept("[dry-run] Vibrate level " + level + " for " + seconds + "s");
    }

    @Override
    public void stop() {
        calls.add("Stop");
        log.accept("[dry-run] Stop");
    }

    public List<String> calls() {
        synchronized (calls) {
            return new ArrayList<>(calls);
        }
    }

    @Override
    public String describe() {
        return "Dry run (no device)";
    }
}
