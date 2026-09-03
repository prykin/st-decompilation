// Read-only provider smoke: compile/load every source; never execute its run().
// @category SubmarineTitans.Audit
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import ghidra.app.script.GhidraScript;

public class STScriptLoadAudit extends GhidraScript {
    @Override protected void run() throws Exception {
        end(true);
        String[] args = getScriptArgs();
        if (args.length != 1) throw new IllegalArgumentException("Expected audit output directory");
        Path output = Path.of(args[0]);
        Files.createDirectories(output);
        Path scripts = getSourceFile().getFile(false).toPath().getParent();
        var rows = new ArrayList<String>();
        rows.add("source\tkind\tclass");
        int runnable = 0, helpers = 0;
        Class<?> pipelineType = null;
        STScriptLoading.preloadRuntimeTypes();
        long modification = currentProgram == null ? -1 : currentProgram.getModificationNumber();
        try (var paths = Files.list(scripts)) {
            for (Path source : paths.filter(p -> p.getFileName().toString().matches("ST[A-Za-z0-9_]+\\.java"))
                    .sorted(Comparator.comparing(p -> p.getFileName().toString())).toList()) {
                monitor.checkCancelled();
                var loaded = STScriptLoading.load(source, writer);
                if (loaded.kind().equals("loaded")) runnable++; else helpers++;
                rows.add(source.getFileName() + "\t" + loaded.kind() + "\t" + loaded.type().getName());
                if (source.getFileName().toString().equals("STRecoveryPipeline.java")) {
                    pipelineType = loaded.type();
                    pipelineType.getDeclaredMethod("preloadRuntimeTypes").invoke(null);
                }
            }
        }
        if (pipelineType == null)
            throw new IllegalStateException("Recovery pipeline source was not loaded");
        List<String> nested = new ArrayList<>();
        for (Class<?> type : pipelineType.getDeclaredClasses()) {
            Class.forName(type.getName(), true, pipelineType.getClassLoader());
            nested.add(type.getName());
        }
        nested.sort(String::compareTo);
        rows.add("<runtime-nested>\tverified\t" + String.join(",", nested));
        if (currentProgram != null && modification != currentProgram.getModificationNumber())
            throw new IllegalStateException("Provider loading changed the Program");
        Files.write(output.resolve("script_load_audit.tsv"), rows, StandardCharsets.UTF_8);
        println("Source loading passed: scripts=" + runnable + ", helpers=" + helpers);
    }
}
