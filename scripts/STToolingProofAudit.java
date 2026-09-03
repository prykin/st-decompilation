// Read-only replay of one analyzer into an ignored, isolated comparison directory.
// @category SubmarineTitans.Tests
import java.nio.file.*;
import ghidra.app.script.GhidraScript;
import ghidra.app.script.GhidraScriptUtil;
import ghidra.app.script.ScriptControls;
import generic.jar.ResourceFile;

public class STToolingProofAudit extends GhidraScript {
    @Override protected void run() throws Exception {
        end(true);
        String[] args = getScriptArgs();
        if (args.length != 3 || !args[1].matches("ST[A-Za-z0-9_]+Analyzer\\.java"))
            throw new IllegalArgumentException("Expected source directory, analyzer basename, ignored output");
        Path source = Path.of(args[0]).resolve(args[1]).toRealPath();
        String implementation = STImplementationIdentity.digest(source);
        Path output = Path.of(args[2]).toAbsolutePath().normalize();
        if (!output.toString().contains("/.st-local/"))
            throw new IllegalArgumentException("Proof comparison output must be ignored");
        var resolved = new ResourceFile(source.toFile());
        var provider = GhidraScriptUtil.getProvider(resolved);
        GhidraScript child = provider.getScriptInstance(resolved, writer);
        if (child == null || !Files.isSameFile(source, child.getSourceFile().getFile(false).toPath()))
            throw new IllegalStateException("Foreign analyzer source resolution: " + args[1]);
        long before = currentProgram.getModificationNumber();
        child.setScriptArgs(new String[] { output.toString() });
        child.execute(state, new ScriptControls(writer, writer, false, monitor));
        if (currentProgram.getModificationNumber() != before)
            throw new IllegalStateException("Read-only analyzer changed Program");
        if (!implementation.equals(STImplementationIdentity.digest(source)))
            throw new IllegalStateException("Analyzer implementation changed during proof replay");
        Files.writeString(output.resolve("tooling-proof-passed.txt"),
            "analyzer=" + args[1] + "\nimplementation_sha256=" + implementation +
            "\nprogram_unchanged=true\n");
    }
}
