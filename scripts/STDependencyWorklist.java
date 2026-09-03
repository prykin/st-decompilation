// Pure dependency/worklist primitives. No Program, Ghidra, or evidence policy.
import java.util.*;

public final class STDependencyWorklist {
    private STDependencyWorklist() { }

    public static <K, V> Set<K> changedKeys(Map<K, V> before, Map<K, V> after) {
        Set<K> result = new LinkedHashSet<>();
        result.addAll(before.keySet());
        result.addAll(after.keySet());
        result.removeIf(key -> Objects.equals(before.get(key), after.get(key)) &&
            before.containsKey(key) == after.containsKey(key));
        return Collections.unmodifiableSet(result);
    }

    public static <K> boolean affected(Set<K> dependencies, Set<K> changed) {
        if (dependencies.isEmpty() || changed.isEmpty()) return false;
        Set<K> smaller = dependencies.size() <= changed.size() ? dependencies : changed;
        Set<K> larger = smaller == dependencies ? changed : dependencies;
        for (K value : smaller) if (larger.contains(value)) return true;
        return false;
    }
}
