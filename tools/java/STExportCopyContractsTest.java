import java.lang.reflect.Method;

/** Complete exporter-loop tests with Ghidra classes, but no Program or project. */
public class STExportCopyContractsTest {
    private static String normalize(String method, String source) throws Exception {
        Method pass = STDecompExport.class.getDeclaredMethod(method, String.class);
        pass.setAccessible(true);
        Object result = pass.invoke(new STDecompExport(), source);
        Method code = result.getClass().getDeclaredMethod("code");
        code.setAccessible(true);
        return (String)code.invoke(result);
    }
    private static void require(boolean condition, String reason) {
        if (!condition) throw new AssertionError(reason);
    }
    public static void main(String[] args) throws Exception {
        String copy = """
void copy(undefined4 *source, uint size)
{
  byte *destination;
  uint counter;
  destination = buffer;
  for (counter = size >> 2; counter != 0; counter = counter - 1) {
    *(undefined4 *)destination = *source;
    source = (undefined4 *)((int)source + 4);
    destination = destination + 4;
  }
  for (counter = size & 3; counter != 0; counter = counter - 1) {
    *destination = *(byte *)source;
    source = (undefined4 *)((int)source + 1);
    destination = destination + 1;
  }
}
""";
        String folded = normalize("normalizeBulkCopyLoops", copy);
        require(folded.contains("memmove(destination, source, size);"), "explicit byte address advance must fold");
        require(!folded.contains("for ("), "complete copy, not one partial loop");
        require(normalize("normalizeBulkCopyLoops", folded).equals(folded), "copy pass is idempotent");
        String badStep = copy.replace("destination = destination + 4;", "destination = destination + 1;");
        require(normalize("normalizeBulkCopyLoops", badStep).equals(badStep), "overlapping one-byte step cannot become a dword copy");
        String badRoot = copy.replace("((int)source + 4)", "((int)other + 4)");
        require(normalize("normalizeBulkCopyLoops", badRoot).equals(badRoot), "foreign pointer advance refused");
        String zero = """
void zero(byte *destination, uint size)
{
  uint counter;
  for (counter = size >> 2; counter != 0; counter = counter - 1) {
    *(undefined4 *)destination = 0;
    destination = destination + 4;
  }
  for (counter = size & 3; counter != 0; counter = counter - 1) {
    *destination = 0;
    destination = destination + 1;
  }
}
""";
        require(normalize("normalizeBulkZeroLoops", zero).contains("memset(destination, 0, size);"), "complete byte cursor zero span");
        String badZero = zero.replace("destination = destination + 4;", "destination = destination + 1;");
        require(normalize("normalizeBulkZeroLoops", badZero).equals(badZero), "zero span also preserves pointer units");
        System.out.println("Exporter copy/zero integration contracts passed without opening a Program");
    }
}
