// Shared, fail-closed selection contract for opt-in library analysis.
// This helper does not grant mutation authority or trust Listing signatures.
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;

public final class STLibraryScope {
    public final Map<String, String> binding;
    public final Map<String, String> selected = new TreeMap<>();
    public final Map<String, String> inspected = new TreeMap<>();
    public final List<Map<String, String>> globals;

    public STLibraryScope(Path root, String semantic) throws Exception {
        binding = new TreeMap<>();
        for (var row : rows(root.resolve("binding.tsv"))) {
            if (binding.put(row.get("key"), row.get("value")) != null)
                throw new IllegalArgumentException("Duplicate scope binding");
        }
        if (!"st-library-scope-v1".equals(binding.get("schema")) ||
            !"audit_only".equals(binding.get("mode")) ||
            !semantic.equals(binding.get("program_semantic_sha256")))
            throw new IllegalArgumentException("Wrong scope mode or Program snapshot");
        for (String file : List.of("selection.tsv", "inspect_functions.tsv", "inspect_globals.tsv"))
            if (!sha(root.resolve(file)).equals(binding.get(file)))
                throw new IllegalArgumentException("Stale scope selection: " + file);
        for (var row : rows(root.resolve("selection.tsv"))) {
            String address = row.get("address"), family = row.get("family");
            if (!address.matches("[0-9A-F]{8}") || !family.matches("LIBRARY_[A-Z0-9_]+") ||
                selected.put(address, family) != null)
                throw new IllegalArgumentException("Invalid/duplicate selected member");
        }
        if (selected.isEmpty()) throw new IllegalArgumentException("Empty scope");
        for (var row : rows(root.resolve("inspect_functions.tsv")))
            if (inspected.put(row.get("address"), row.get("role")) != null)
                throw new IllegalArgumentException("Duplicate inspection member");
        if (!inspected.keySet().containsAll(selected.keySet()))
            throw new IllegalArgumentException("Incomplete selected inspection");
        globals = rows(root.resolve("inspect_globals.tsv"));
    }

    public boolean includes(String address, Set<String> actualLibraryTags) {
        String family = selected.get(address);
        return family != null && actualLibraryTags.equals(Set.of(family));
    }

    public static String sha(Path path) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(path)));
    }

    public static List<Map<String, String>> rows(Path path) throws Exception {
        List<String> lines = Files.readAllLines(path, StandardCharsets.UTF_8);
        if (lines.isEmpty()) throw new IllegalArgumentException("Empty TSV: " + path.getFileName());
        List<String> header = cells(lines.get(0));
        List<Map<String, String>> rows = new ArrayList<>();
        for (String line : lines.subList(1, lines.size())) {
            List<String> values = cells(line);
            if (values.size() != header.size()) throw new IllegalArgumentException("Invalid scope TSV row");
            Map<String, String> row = new TreeMap<>();
            for (int i = 0; i < header.size(); i++) row.put(header.get(i), values.get(i));
            rows.add(row);
        }
        return rows;
    }

    private static List<String> cells(String line) {
        List<String> values = new ArrayList<>();
        StringBuilder value = new StringBuilder();
        boolean quoted = false;
        for (int i = 0; i < line.length(); i++) {
            char c = line.charAt(i);
            if (c == '"') {
                if (quoted && i + 1 < line.length() && line.charAt(i + 1) == '"') { value.append(c); i++; }
                else quoted = !quoted;
            }
            else if (c == '\t' && !quoted) { values.add(value.toString()); value.setLength(0); }
            else value.append(c);
        }
        if (quoted) throw new IllegalArgumentException("Unclosed TSV quote");
        values.add(value.toString());
        return values;
    }
}
