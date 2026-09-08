// Complete isolated game exports around the exact rollback-only private-parameter mutation.
// @category SubmarineTitans.Audit
import java.nio.file.*;
import java.util.*;

public final class STLibraryPrivateSourceTrial extends STLibraryPrivateParameterTrial {
    @Override protected void applyProposals(List<Map<String, String>> proposals) throws Exception {
        Path repository = getSourceFile().getFile(false).toPath().getParent().getParent().toRealPath();
        Path plan = Path.of(getScriptArgs()[0]).toRealPath();
        Path stage = Path.of(getScriptArgs()[1]).getParent().toRealPath();
        STLibrarySourceControl.run(repository, plan, stage, currentProgram, monitor,
            (name, args) -> runScript(name, args), () -> super.applyProposals(proposals));
    }
}
