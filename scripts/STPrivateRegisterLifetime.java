// Closed single-definition machine register lifetime; no datatype inference.
import java.util.*;

public final class STPrivateRegisterLifetime {
    private STPrivateRegisterLifetime() {}
    public record Step(String at, List<String> successors, boolean terminal,
            boolean reads, boolean writes, boolean restore, boolean callPreserves) {}

    public static Set<String> prove(String load, String next, Collection<Step> steps) {
        Map<String, Step> graph = new HashMap<>();
        for (Step s : steps) if (graph.put(s.at(), s) != null)
            throw new IllegalArgumentException("Duplicate machine lifetime instruction");
        record State(String at, boolean live) {}
        Deque<State> pending = new ArrayDeque<>();
        Map<String, Boolean> seen = new TreeMap<>();
        pending.add(new State(next, true));
        boolean restored = false, returned = false;
        while (!pending.isEmpty()) {
            State state = pending.removeFirst();
            if (state.at().equals(load)) throw new IllegalArgumentException("Image load repeats inside lifetime");
            Boolean previous = seen.putIfAbsent(state.at(), state.live());
            if (previous != null) {
                if (previous != state.live()) throw new IllegalArgumentException("Live/restored register join");
                continue;
            }
            Step s = graph.get(state.at());
            if (s == null || !s.callPreserves()) throw new IllegalArgumentException("Open machine lifetime edge/call: " + state.at());
            boolean live = state.live();
            if (s.restore()) {
                if (!live || !s.writes()) throw new IllegalArgumentException("Unmatched register restoration");
                live = false; restored = true;
            } else if (s.writes() || !live && s.reads()) {
                throw new IllegalArgumentException("Reused or partially overwritten register lifetime: " + s.at());
            }
            if (s.terminal()) {
                if (live || !s.successors().isEmpty()) throw new IllegalArgumentException("Unrestored/open register return");
                returned = true;
            } else {
                if (s.successors().isEmpty()) throw new IllegalArgumentException("Missing machine continuation");
                for (String at : s.successors()) pending.add(new State(at, live));
            }
        }
        if (!restored || !returned) throw new IllegalArgumentException("No closed register restore/return path");
        return Collections.unmodifiableSet(seen.keySet());
    }
}
