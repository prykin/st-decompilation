import ghidra.program.model.address.*;
import ghidra.program.model.pcode.*;
import java.util.*;

/** Exact initial-image COPY contracts; no Program, project or ABI mutation. */
public class STPrivateImageAnchorContractsTest {
    private static final AddressSpace RAM = new GenericAddressSpace("ram", 32, AddressSpace.TYPE_RAM, 1);
    private static final AddressSpace UNIQUE = new GenericAddressSpace("unique", 32, AddressSpace.TYPE_UNIQUE, 2);
    private static final Address ENTRY = RAM.getAddress(0x1000), LOAD = RAM.getAddress(0x1006), IMAGE = RAM.getAddress(0x8000);

    private static PcodeOp copy(Address at, Varnode source, int outputSize) {
        return new PcodeOp(at, 0, PcodeOp.COPY, new Varnode[]{source}, new Varnode(UNIQUE.getAddress(0), outputSize));
    }
    private static boolean accepts(PcodeOp op) {
        return STLibraryPrivatePrefixTrial.exactInitialImageCopy(op, IMAGE, LOAD, ENTRY);
    }
    private static void require(boolean value, String reason) {
        if (!value) throw new AssertionError(reason);
    }
    public static void main(String[] args) {
        require(accepts(copy(LOAD, new Varnode(IMAGE, 4), 4)), "exact physical image copy");
        require(accepts(copy(ENTRY, new Varnode(IMAGE, 4), 4)), "independently proved entry-hoisted copy");
        require(!accepts(copy(RAM.getAddress(0x1020), new Varnode(IMAGE, 4), 4)), "late use cannot become an entry anchor");
        require(!accepts(copy(LOAD, new Varnode(IMAGE.add(4), 4), 4)), "neighboring image word is a different origin");
        require(!accepts(copy(LOAD, new Varnode(IMAGE, 2), 4)), "partial input");
        require(!accepts(copy(LOAD, new Varnode(IMAGE, 4), 2)), "partial output");
        VarnodeAST rewritten = new VarnodeAST(IMAGE, 4, 1);
        rewritten.setDef(copy(ENTRY, new Varnode(UNIQUE.getAddress(4), 4), 4));
        require(!accepts(copy(LOAD, rewritten, 4)), "post-write RAM version is not the initial image value");
        require(!accepts(new PcodeOp(LOAD, 0, PcodeOp.INDIRECT,
            new Varnode[]{new Varnode(IMAGE, 4)}, new Varnode(UNIQUE.getAddress(0), 4))), "call effect is not a preserved local copy");
        require(!accepts(null), "missing copy");
        var read = new STPrivateRegisterLifetime.Step("1", List.of("2", "3"), false, true, false, false, true);
        var arm = new STPrivateRegisterLifetime.Step("2", List.of("3"), false, false, false, false, true);
        var restore = new STPrivateRegisterLifetime.Step("3", List.of("4"), false, false, true, true, true);
        var ret = new STPrivateRegisterLifetime.Step("4", List.of(), true, false, false, false, true);
        require(STPrivateRegisterLifetime.prove("0", "1", List.of(read, arm, restore, ret)).size() == 4, "complete branch/restore coverage");
        for (var broken : List.of(
                new STPrivateRegisterLifetime.Step("2", List.of("3"), false, false, true, false, true),
                new STPrivateRegisterLifetime.Step("2", List.of("3"), false, false, false, false, false),
                new STPrivateRegisterLifetime.Step("2", List.of("0"), false, false, false, false, true),
                new STPrivateRegisterLifetime.Step("2", List.of("5"), false, false, false, false, true),
                new STPrivateRegisterLifetime.Step("2", List.of("4"), false, false, false, false, true),
                new STPrivateRegisterLifetime.Step("2", List.of("3"), false, false, true, true, true))) {
            boolean refused = false;
            try { STPrivateRegisterLifetime.prove("0", "1", List.of(read, broken, restore, ret)); }
            catch (IllegalArgumentException expected) { refused = true; }
            require(refused, "partial/reused/open/call-clobbered lifetime must be refused");
        }
        System.out.println("Private image-anchor contracts passed without opening a Program");
    }
}
