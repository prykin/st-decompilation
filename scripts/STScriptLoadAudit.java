// Read-only provider smoke: compile/load every source; never execute its run().
// @category SubmarineTitans.Audit
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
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
        long modification = currentProgram == null ? -1 : currentProgram.getModificationNumber();
        try (var paths = Files.list(scripts)) {
            for (Path source : paths.filter(p -> p.getFileName().toString().matches("ST[A-Za-z0-9_]+\\.java"))
                    .sorted(Comparator.comparing(p -> p.getFileName().toString())).toList()) {
                monitor.checkCancelled();
                var loaded = STScriptLoading.load(source, writer);
                if (loaded.kind().equals("loaded")) runnable++; else helpers++;
                rows.add(source.getFileName() + "\t" + loaded.kind() + "\t" + loaded.type().getName());
            }
        }
        if (currentProgram != null && modification != currentProgram.getModificationNumber())
            throw new IllegalStateException("Provider loading changed the Program");
        Files.write(output.resolve("script_load_audit.tsv"), rows, StandardCharsets.UTF_8);
        println("Source loading passed: scripts=" + runnable + ", helpers=" + helpers);
    }
}
