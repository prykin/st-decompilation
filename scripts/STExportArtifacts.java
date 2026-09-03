// Transactional filesystem primitives only; no Program reads or export policy.
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;

public final class STExportArtifacts {
    private STExportArtifacts() {}
    @FunctionalInterface public interface WriterAction { void write(BufferedWriter writer) throws IOException; }
    public static void atomicWrite(Path path, WriterAction action) throws IOException {
        Files.createDirectories(path.getParent());
        Path temporary = path.resolveSibling(path.getFileName() + ".tmp");
        try (BufferedWriter writer = Files.newBufferedWriter(temporary, StandardCharsets.UTF_8)) {
            action.write(writer);
        }
        try { Files.move(temporary, path, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE); }
        catch (AtomicMoveNotSupportedException ignored) {
            Files.move(temporary, path, StandardCopyOption.REPLACE_EXISTING);
        }
    }
    public static void writeText(Path path, String text) throws IOException {
        atomicWrite(path, writer -> writer.write(text));
    }
    public static void writeJson(Path path, String json) throws IOException {
        writeText(path, json + System.lineSeparator());
    }
    public static void writeJsonArray(Path path, java.util.List<String> rows) throws IOException {
        atomicWrite(path, writer -> {
            writer.write("[\n");
            for (int i=0;i<rows.size();i++) {
                writer.write("  " + rows.get(i));
                writer.write(i+1==rows.size() ? "\n" : ",\n");
            }
            writer.write("]\n");
        });
    }
    public static String sha256Text(String value) throws Exception {
        byte[] hash=MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8));
        return java.util.HexFormat.of().formatHex(hash);
    }
    public static String sha256File(Path path) throws IOException {
        try { return sha256Text(Files.readString(path, StandardCharsets.UTF_8)); }
        catch (Exception problem) { throw new IOException("Could not hash " + path + ": " + problem.getMessage(), problem); }
    }
}
