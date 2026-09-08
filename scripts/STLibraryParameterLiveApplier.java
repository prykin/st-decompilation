// Apply only the exact saved-clone candidate backed by replayed historical controls.
// This is not export/snapshot publication or library/provider acceptance.
// @category SubmarineTitans.Recovery
import java.nio.file.*;
import java.util.*;

public final class STLibraryParameterLiveApplier extends STLibraryParameterApplier {
    @Override protected String promotionSchema() { return "st-library-parameter-live-promotion-v1"; }
    @Override protected String promotionStatus() { return "passed_exact_live_candidate"; }
    @Override protected String applicationStatus() { return "applied_live_unpublished"; }
    @Override protected String promotionProducer() { return "tools/st_library_parameter_live.py"; }

    @Override protected void authorizeProject(Path repository, Map<String, String> contract) throws Exception {
        Path actual = repository.resolve(contract.get("project_root")).normalize().toRealPath();
        Path allowed = repository.resolve("proj").toRealPath();
        var locator = currentProgram.getDomainFile().getProjectLocator();
        if (!actual.equals(allowed) || locator == null ||
                !Path.of(locator.getLocation()).toRealPath().equals(allowed) ||
                !locator.getName().equals(contract.get("project_name")))
            throw new IllegalStateException("Live parameter promotion does not authorize this project");
    }

    @Override protected void additionalBindings(Path repository, Map<String, String> contract,
            Map<String, String> files) throws Exception {
        bound(repository, "scripts/STLibraryParameterLiveApplier.java", files);
        for (var item : Map.of("history_archive", "history_sha256", "history_replay", "history_replay_sha256",
                "predecessor_epoch", "predecessor_epoch_sha256", "predecessor_receipt", "predecessor_receipt_sha256").entrySet())
            if (!STLibraryScope.sha(bound(repository, contract.get(item.getKey()), files)).equals(contract.get(item.getValue())))
                throw new IllegalStateException("Changed historical/live promotion binding: " + item.getKey());
    }
}
