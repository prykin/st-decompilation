// Whole-game export/ABI controls for the exact coupled private-prefix candidate.
// Always rolls back; genuine phase receipts do not grant persistent application.
// @category SubmarineTitans.Audit
import java.nio.file.*;
import java.util.List;

public final class STLibraryPrivatePrefixSourceTrial extends STLibraryPrivatePrefixTrial {
    private STLibraryCorpusControl corpus;
    @Override protected String probeMode() { return "rollback_only_full_source_probe"; }
    @Override protected void beforeCandidate(Path plan) throws Exception {
        Path repo = getSourceFile().getFile(false).toPath().getParent().getParent().toRealPath();
        corpus = new STLibraryCorpusControl(repo, plan, output.getParent(), currentProgram.getName(),
            (name, args) -> runScript(name, args));
        println("Private-prefix game control: before; isolated export, no Program save");
        corpus.before();
    }
    @Override protected void examineCandidate(Path plan) throws Exception {
        Path repo = getSourceFile().getFile(false).toPath().getParent().getParent().toRealPath();
        Path gate = output.resolve("abi-gate"); Files.createDirectory(gate);
        for (String name : List.of("export_receipt.json", "abi_fixture_baseline.tsv"))
            Files.copy(repo.resolve("recovery").resolve(currentProgram.getName()).resolve(name), gate.resolve(name));
        runScript("STAbiRegressionGate.java", new String[]{repo.resolve("decomp").resolve(currentProgram.getName()).toString(),
            gate.toString(), repo.resolve("config").toString(), "library-return-trial"});
        println("Private-prefix game control: after; isolated export, no Program save");
        corpus.after();
    }
    @Override protected void finishControls() throws Exception {
        if (corpus != null) corpus.close();
    }
}
