// Shared isolated whole-corpus controls for rollback-only library experiments.
// No Program ownership: the invoking script supplies its existing runner/transaction.
import java.nio.file.*;
import java.util.*;
import java.util.stream.Stream;

public final class STLibraryCorpusControl implements AutoCloseable {
    @FunctionalInterface public interface Runner { void run(String name, String[] arguments) throws Exception; }
    private final Path repository, root, original;
    private final String program;
    private final Runner runner;
    private final Map<String, String> inventory = new TreeMap<>();
    private Path before;

    public STLibraryCorpusControl(Path repository, Path plan, Path stage, String program, Runner runner) throws Exception {
        this.repository = repository.toRealPath(); this.program = program; this.runner = runner;
        plan = plan.toRealPath(); stage = stage.toRealPath();
        if (!plan.startsWith(this.repository.resolve(".st-local")) || !stage.startsWith(this.repository.resolve(".st-local")))
            throw new IllegalStateException("Full source trial must remain in ignored local staging");
        Map<String, String> binding = new TreeMap<>();
        for (var row : STLibraryScope.rows(plan.resolve("source_binding.tsv")))
            if (binding.put(row.get("key"), row.get("value")) != null) throw new IllegalStateException("Duplicate source binding");
        if (!"st-library-private-source-trial-v1".equals(binding.get("schema")) ||
                !STLibraryScope.sha(plan.resolve("binding.tsv")).equals(binding.get("private_plan_sha256")) ||
                !STLibraryScope.sha(plan.resolve("source_files.tsv")).equals(binding.get("source_files_sha256")))
            throw new IllegalStateException("No exact full-source trial binding");
        for (var row : binding.entrySet()) {
            String key = row.getKey();
            if (key.startsWith("scripts/") || key.startsWith("tools/") || key.startsWith("config/") ||
                    key.startsWith("recovery/") || key.startsWith("decomp/") || key.startsWith("src/")) {
                Path source = this.repository.resolve(key).normalize();
                if (!source.toRealPath().startsWith(this.repository) || !STLibraryScope.sha(source).equals(row.getValue()))
                    throw new IllegalStateException("Changed full-source trial input: " + key);
            }
        }
        root = stage.resolve("full-source");
        if (Files.exists(root)) throw new IllegalStateException("Full source trial output already exists");
        Files.createDirectory(root);
        original = this.repository.resolve("decomp").resolve(program);
        for (var row : STLibraryScope.rows(plan.resolve("source_files.tsv"))) {
            String name = row.get("path");
            if (Path.of(name).isAbsolute() || !original.resolve(name).normalize().startsWith(original) ||
                    inventory.put(name, row.get("sha256")) != null)
                throw new IllegalStateException("Unsafe/duplicate source inventory");
        }
        if (inventory.isEmpty() || !fileHashes(original).equals(inventory))
            throw new IllegalStateException("Accepted corpus differs from sealed source control");
    }

    public Path root() { return root; }
    public void before() throws Exception {
        if (before != null) throw new IllegalStateException("Duplicate before corpus control");
        before = export("before", original, original);
    }
    public void after() throws Exception {
        if (before == null) throw new IllegalStateException("Missing before corpus control");
        export("after", before, before);
    }
    private Path export(String phase, Path seed, Path baseline) throws Exception {
        Path phaseRoot = root.resolve(phase), corpusRoot = phaseRoot.resolve("decomp"), corpus = corpusRoot.resolve(program);
        copyTree(seed, corpus); // Real copies: no accepted inode is exposed to the exporter.
        Path recoveryRoot = phaseRoot.resolve("recovery"), recovery = recoveryRoot.resolve(program);
        Files.createDirectories(recovery);
        Files.copy(repository.resolve("recovery").resolve(program).resolve("local_lifetime_proposals.tsv"),
            recovery.resolve("local_lifetime_proposals.tsv"));
        runner.run("STDecompExport.java", new String[]{corpusRoot.toString()});
        runner.run("STEvidenceLedger.java", new String[]{"record", recoveryRoot.toString()});
        runner.run("STExportRegressionGate.java", new String[]{corpus.toString(), baseline.toString(), recovery.toString()});
        return corpus;
    }
    @Override public void close() throws Exception {
        if (!fileHashes(original).equals(inventory)) throw new IllegalStateException("Source trial changed accepted corpus bytes");
        List<String> files = new ArrayList<>(); files.add(STLibraryViewFacts.row("path", "sha256"));
        for (var entry : fileHashes(root).entrySet()) files.add(STLibraryViewFacts.row(entry.getKey(), entry.getValue()));
        Files.writeString(root.resolve("files.tsv"), String.join("\n", files) + "\n");
    }
    public static Map<String, String> fileHashes(Path root) throws Exception {
        Map<String, String> files = new TreeMap<>();
        try (Stream<Path> paths = Files.walk(root)) {
            for (Path path : paths.sorted().toList()) {
                if (Files.isSymbolicLink(path)) throw new IllegalStateException("Source trial refuses symlinks");
                if (Files.isRegularFile(path)) files.put(root.relativize(path).toString().replace('\\', '/'), STLibraryScope.sha(path));
            }
        }
        return files;
    }
    private static void copyTree(Path source, Path destination) throws Exception {
        if (Files.exists(destination)) throw new IllegalStateException("Source control destination already exists");
        try (Stream<Path> paths = Files.walk(source)) {
            for (Path path : paths.sorted().toList()) {
                if (Files.isSymbolicLink(path)) throw new IllegalStateException("Source trial refuses symlinks");
                Path target = destination.resolve(source.relativize(path));
                if (Files.isDirectory(path)) Files.createDirectories(target);
                else if (Files.isRegularFile(path)) Files.copy(path, target);
                else throw new IllegalStateException("Non-regular source control input");
            }
        }
    }
}
