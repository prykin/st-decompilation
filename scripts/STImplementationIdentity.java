// Content-only identity of one flat Ghidra source bundle dependency closure.
// No Program facts, timestamps, absolute paths, or semantic cache versions.
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.regex.Pattern;

public final class STImplementationIdentity {
    private static final Pattern LOCAL = Pattern.compile("\\bST[A-Z][A-Za-z0-9_]*\\b");
    private STImplementationIdentity() {}

    public static SortedMap<String, String> dependencies(Path source) throws Exception {
        Path root = source.toAbsolutePath().normalize().getParent();
        var pending = new ArrayDeque<Path>();
        var result = new TreeMap<String, String>();
        pending.add(source.toAbsolutePath().normalize());
        while (!pending.isEmpty()) {
            Path path = pending.removeFirst();
            String name = path.getFileName().toString();
            if (result.containsKey(name)) continue;
            byte[] bytes = Files.readAllBytes(path);
            result.put(name, hash(bytes));
            // Include references in comments and script-name strings conservatively.
            // This also captures dynamic runScript("ST...java") dependencies.
            var matcher = LOCAL.matcher(new String(bytes, StandardCharsets.UTF_8));
            while (matcher.find()) {
                Path dependency = root.resolve(matcher.group() + ".java");
                if (Files.isRegularFile(dependency)) pending.add(dependency);
            }
        }
        return Collections.unmodifiableSortedMap(result);
    }

    public static String digest(Path source) throws Exception {
        var dependencies = dependencies(source);
        if (dependencies.size() == 1) return dependencies.values().iterator().next();
        var value = new StringBuilder("st-producer-bundle-v1\n");
        dependencies.forEach((name, hash) -> value.append("scripts/").append(name)
            .append('\0').append(hash).append('\n'));
        return hash(value.toString().getBytes(StandardCharsets.UTF_8));
    }

    private static String hash(byte[] bytes) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));
    }
}
