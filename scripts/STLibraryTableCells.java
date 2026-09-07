// Read exact initialized image cells selected by a bound virtual-tail audit.
// No type, function, flow, reference or signature mutation.
//@category SubmarineTitans.Recovery

import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Data;
import ghidra.program.model.mem.MemoryBlock;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public class STLibraryTableCells extends GhidraScript {
    @Override protected void run() throws Exception {
        end(true);
        if (currentProgram == null || getScriptArgs().length != 2 ||
                currentProgram.getDefaultPointerSize() != 4 || currentProgram.getLanguage().isBigEndian())
            throw new IllegalArgumentException("Expected a little-endian 32-bit Program and <plan> <machine-output>");
        Path plan = Path.of(getScriptArgs()[0]), out = Path.of(getScriptArgs()[1]);
        long modification = currentProgram.getModificationNumber();
        runScript("STEvidenceLedger.java", new String[]{"fingerprint", out.toString()});
        String semantic = Files.readString(out.resolve(currentProgram.getName()).resolve("program_semantic.sha256")).trim();
        STLibraryScope scope = new STLibraryScope(plan, semantic);
        Path selection = plan.resolve("table_cells.tsv");
        if (!STLibraryScope.sha(selection).equals(scope.binding.get("table_cells.tsv")) ||
                !STLibraryScope.sha(getSourceFile().getFile(false).toPath()).equals(scope.binding.get("table_collector_sha256")))
            throw new IllegalStateException("Stale image-cell plan or collector");
        String[] keys = {"table", "table_type", "table_length", "cell", "offset", "target", "chain"};
        List<String> rows = new ArrayList<>();
        Set<String> seen = new HashSet<>();
        for (Map<String, String> item : STLibraryScope.rows(selection)) {
            monitor.checkCancelled();
            Address table = toAddr(item.get("table")), cell = toAddr(item.get("cell"));
            int offset = Integer.parseInt(item.get("offset"));
            Data data = currentProgram.getListing().getDefinedDataAt(table);
            if (!seen.add(item.get("cell")) || data == null || offset < 0 || offset % 4 != 0 ||
                    !table.add(offset).equals(cell) || data.getLength() != Integer.parseInt(item.get("table_length")) ||
                    offset + 4L > data.getLength() || !data.getDataType().getPathName().equals(item.get("table_type")))
                throw new IllegalStateException("Changed/ambiguous physical table cell: " + cell);
            MemoryBlock block = currentProgram.getMemory().getBlock(cell);
            if (block == null || !block.isInitialized() || !block.contains(cell.add(3)))
                throw new IllegalStateException("Image cell is not completely initialized: " + cell);
            String word = String.format(Locale.ROOT, "%08X", Integer.toUnsignedLong(currentProgram.getMemory().getInt(cell)));
            if (!word.equals(item.get("target")) || getFunctionAt(toAddr(word)) == null || !scope.inspected.containsKey(word))
                throw new IllegalStateException("Recorded target differs from actual image word: " + cell);
            List<String> values = new ArrayList<>();
            for (String key : keys) values.add(item.get(key));
            values.add("true"); values.add(Boolean.toString(block.isWrite())); values.add(word);
            rows.add(row(values));
        }
        if (modification != currentProgram.getModificationNumber())
            throw new IllegalStateException("Program changed during image-cell capture");
        List<String> header = new ArrayList<>(Arrays.asList(keys));
        header.addAll(List.of("initialized", "writable", "word"));
        write(out.resolve("table_cells.tsv"), header, rows);
        List<String> manifest = List.of(
            row(List.of("schema", "st-library-virtual-tails-v1")),
            row(List.of("producer", STLibraryScope.sha(getSourceFile().getFile(false).toPath()))),
            row(List.of("plan", STLibraryScope.sha(plan.resolve("binding.tsv")))),
            row(List.of("table_cells", STLibraryScope.sha(out.resolve("table_cells.tsv")))));
        write(out.resolve("table_cells_manifest.tsv"), List.of("key", "value"), manifest);
        println("Exact image-cell capture: " + rows.size() + " cells; no Program changes");
    }

    private static String row(List<String> values) {
        return String.join("\t", values.stream().map(v -> "\"" + v.replace("\"", "\"\"") + "\"").toList());
    }
    private static void write(Path path, List<String> header, List<String> rows) throws Exception {
        Files.writeString(path, row(header) + "\n" + String.join("\n", rows) + (rows.isEmpty() ? "" : "\n"), StandardCharsets.UTF_8);
    }
}
