import java.nio.file.*;
import java.util.*;

public class STToolingContractsTest {
    static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
    public static void main(String[] args) throws Exception {
        Path root = Path.of(args[0]), temporary = Path.of(args[1]);
        String value = "\\\t\r\n\"тест";
        require(STArtifactIO.unescapeLegacy(STArtifactIO.escapeLegacy(value)).equals(value), "TSV roundtrip");
        require(STArtifactIO.unescapeLegacy("last\\").equals("last\\"), "TSV trailing escape");
        require(STArtifactIO.unescapeLegacy("\\q").equals("q"), "legacy unknown escape");
        STPipelineRegistry.validateSources(root.resolve("scripts"));
        require(STPipelineRegistry.inputs().size() == STPipelineRegistry.outputs().size(), "registry coverage");
        var step = STPipelineRegistry.STEPS.stream().filter(s -> s.script().equals("STSwitchEnumAnalyzer.java")).findFirst().orElseThrow();
        require(step.dependencyKind("switch_enum_domains.tsv").equals("previous_epoch_feedback"), "feedback is explicit");
        STPipelineRegistry.validateDependencyGraph();
        var producer = new STPipelineRegistry.Step("STOneAnalyzer.java", List.of(),
            List.of("one.tsv"));
        var consumer = new STPipelineRegistry.Step("STTwoAnalyzer.java", List.of("one.tsv"),
            List.of("two.tsv"));
        STPipelineRegistry.validateDependencyGraph(List.of(producer, consumer));
        try {
            STPipelineRegistry.validateDependencyGraph(List.of(new STPipelineRegistry.Step(
                "STMissingAnalyzer.java", List.of("missing.tsv"), List.of("result.tsv"))));
            throw new AssertionError("missing producer accepted");
        }
        catch (IllegalStateException expected) {}
        try {
            STPipelineRegistry.validateDependencyGraph(List.of(
                new STPipelineRegistry.Step("STCycleOneAnalyzer.java", List.of("two.tsv"),
                    List.of("one.tsv")),
                new STPipelineRegistry.Step("STCycleTwoAnalyzer.java", List.of("one.tsv"),
                    List.of("two.tsv"))));
            throw new AssertionError("dependency cycle accepted");
        }
        catch (IllegalStateException expected) {}
        require(STPipelineRegistry.ABI_REFRESH.repeated().stream()
            .map(STPipelineRegistry.Action::id).toList().equals(List.of(
                "abi-consistency", "return-semantics", "prototype-cycle", "abi-pass-gate")),
            "ABI refresh order is declarative and stable");
        require(STPipelineRegistry.ABI_REFRESH.repeated().get(3).phase(7)
            .equals("abi-refresh-pass-7"), "fixed-point gate phase");
        try { new STPipelineRegistry.Step("STBadAnalyzer.java", List.of("../bad"), List.of("x")); throw new AssertionError("foreign input accepted"); }
        catch (IllegalArgumentException expected) {}
        Path scripts = Files.createDirectory(temporary.resolve("scripts"));
        Files.writeString(scripts.resolve("STLeaf.java"), "class STLeaf {}\n");
        Files.writeString(scripts.resolve("STEntry.java"), "class STEntry { STLeaf value; }\n");
        String before = STImplementationIdentity.digest(scripts.resolve("STEntry.java"));
        Files.writeString(scripts.resolve("STLeaf.java"), "class STLeaf { int x; }\n");
        require(!before.equals(STImplementationIdentity.digest(scripts.resolve("STEntry.java"))), "helper invalidation");
        Files.writeString(scripts.resolve("STLeaf.java"), "class STLeaf { STEntry value; }\n");
        require(STImplementationIdentity.dependencies(scripts.resolve("STEntry.java")).size() == 2, "dependency cycle termination");
        require(STExportText.normalizeTypedNullPointers("(Thing *)0x0").code().equals("nullptr"), "typed null");
        require(STExportText.normalizeNullSwitchCases("case nullptr:").code().equals("case 0:"), "null switch");
        require(STExportText.normalizeSimpleByteOffsetDereferences("*(int *)(value + 2)").replacements() == 0, "wide storage preserved");
        require(STExportText.normalizeSimpleByteOffsetDereferences("*(byte *)(value + 2)").code().equals("((byte *)value)[2]"), "byte view");
        String once = STExportText.normalizeDetachedSemicolons("fn()\n;\n").code();
        require(STExportText.normalizeDetachedSemicolons(once).replacements() == 0, "text pass idempotence");
        require(STExportText.exactPointerAdvance("p = p + 1;", "p", "uint *", 4, 4), "word element step");
        require(STExportText.exactPointerAdvance("p = p + 4;", "p", "byte *", 1, 4), "byte cursor word step");
        require(STExportText.exactPointerAdvance("p = p + 2;", "p", "short *", 2, 4), "two narrow elements");
        require(STExportText.exactPointerAdvance("p = (undefined4 *)((int)p + 4);", "p", "undefined4*", 4, 4), "explicit word-byte step");
        require(STExportText.exactPointerAdvance("p = (undefined4 *)((int)p + 1);", "p", "undefined4 *", 4, 1), "explicit tail-byte step");
        require(STExportText.exactPointerAdvance("p = (Owner::Prefix *)((int)p + 0x4);", "p", "Owner::Prefix*", 60, 4), "prefix byte cursor");
        require(!STExportText.exactPointerAdvance("p = p + 1;", "p", "byte *", 1, 4), "byte step is not word step");
        require(!STExportText.exactPointerAdvance("p = p + 1;", "p", "short *", 2, 4), "short step is not word step");
        require(!STExportText.exactPointerAdvance("p = p + 1;", "p", "Node *", 60, 4), "record step is not word step");
        require(!STExportText.exactPointerAdvance("p = p + 1;", "p", "void *", 0, 1), "unknown pointee refused");
        require(!STExportText.exactPointerAdvance("p = (short *)((int)p + 4);", "p", "uint *", 4, 4), "changed cast type refused");
        require(!STExportText.exactPointerAdvance("p = (uint *)((int)other + 4);", "p", "uint *", 4, 4), "foreign root refused");
        require(!STExportText.exactPointerAdvance("p = (uint *)((int)p + 4 + f());", "p", "uint *", 4, 4), "compound step refused");
        require(!STExportText.exactPointerAdvance("p = p + 0x7fffffffffffffff;", "p", "uint *", 4, 4), "overflow refused");
        Map<String, String> oldSeeds = Map.of("same", "T", "changed", "A", "removed", "R");
        Map<String, String> newSeeds = Map.of("same", "T", "changed", "B", "added", "N");
        Set<String> changed = STDependencyWorklist.changedKeys(oldSeeds, newSeeds);
        require(changed.equals(Set.of("changed", "removed", "added")), "changed seed keys");
        require(STDependencyWorklist.affected(Set.of("same", "added"), changed), "affected dependency");
        require(!STDependencyWorklist.affected(Set.of("same"), changed), "unaffected dependency");
        var fingerprintInput = new STExportFingerprint.Input("types", "fn", "sig", "cc", "",
            false, "", false, false, "", "", "params", "locals", List.of("tag"),
            List.of("caller"), List.of("callee"), List.of(
                new STExportFingerprint.Callee("B", "s2", "cc", ""),
                new STExportFingerprint.Callee("A", "s1", "cc", "fix")),
            List.of("string"), List.of("global"), List.of("comment"), "symbols", "",
            List.of(new STExportFingerprint.CodeUnitBytes("00100000", new byte[] { 1, 2 }, "")));
        var fingerprint = STExportFingerprint.compute(fingerprintInput);
        require(!fingerprint.canonical().equals(fingerprint.paddedCallFixup()),
            "legacy absent-fixup cache transition retained");
        require(fingerprint.equals(STExportFingerprint.compute(fingerprintInput)),
            "function fingerprint deterministic");
        fingerprintInput.instructions().get(0).bytes()[0] = 99;
        require(fingerprint.equals(STExportFingerprint.compute(fingerprintInput)),
            "function fingerprint instruction bytes are immutable");
        System.out.println("Java neutral contracts passed");
    }
}
