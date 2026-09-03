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
        System.out.println("Java neutral contracts passed");
    }
}
