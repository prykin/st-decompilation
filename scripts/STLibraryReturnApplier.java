// Apply only the exact fresh candidate which passed a rollback trial and compiler/ABI gates.
// @category SubmarineTitans.Recovery
public class STLibraryReturnApplier extends STLibraryReturnTrial {
    @Override protected boolean persistentApplication() { return true; }
}
