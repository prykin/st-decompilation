import unittest
from pathlib import Path
import shutil
import subprocess
import tempfile

import st_library_stack_views as stack
import st_library_views as views
from st_source_tree import code_mask
import test_st_library_views as fixtures


class StackViewTests(unittest.TestCase):
    def fixture(self):
        f = fixtures.LibraryViewTests().facts()
        f.types = {"/undefined4": dict(length="4"), "/Frame": dict(length="24")}
        body = """void f() {
  undefined4 *cursor;
  int n;
  undefined4 buffer [4];
  undefined4 contained;
  cursor = buffer;
  for (n = 8; n != 0; n = n + -1) {
    *cursor = 0;
    cursor = cursor + 1;
  }
  contained = 1;
  consume(buffer);
}
"""
        f.slots["00001000"] = [dict(name=name, storage=f"Stack[{hex(offset)}]:{size}",
            kind="local", type="/undefined4" if size == 4 else "/undefined", source="DEFAULT", length=str(size))
            for name, offset, size in (("buffer", -40, 1), ("contained", -24, 4), ("next", -8, 4))]
        texts = ((0x1000, "PUSH EBP", 0x1001), (0x1001, "MOV EBP,ESP", 0x1010),
                 (0x1010, "MOV ECX,0x8", 0x1011), (0x1011, "XOR EAX,EAX", 0x1012),
                 (0x1012, "LEA EDI,[EBP + -0x24]", 0x1013), (0x1013, "STOSD.REP ES:EDI", 0x1014),
                 (0x1014, "MOV dword ptr [EBP + -0x14],0x1", 0x1015), (0x1015, "LEA EAX,[EBP + -0x24]", 0x1016),
                 (0x1016, "RET", None))
        for at, text, nxt in texts:
            f.ins["00001000", f"{at:08X}"] = dict(address=f"{at:08X}", instruction=text, mnemonic=text.split()[0],
                flow="FALL_THROUGH" if nxt else "TERMINATOR", fallthrough=f"{nxt:08X}" if nxt else "", targets="")
        def op(code, out, args, anchor):
            fixtures.LibraryViewTests().op(f, code, out, args, anchor)
        op("PTRSUB", "unique:1:4@00001012:0", ["register:10:4", "const:ffffffd8:4"], "00001012")
        op("PTRSUB", "unique:5:4@00001015:0", ["register:10:4", "const:ffffffd8:4"], "00001015")
        op("MULTIEQUAL", "register:1c:4@00001013:0", ["unique:1:4@00001012:0", "unique:3:4@00001013:2"], "00001013")
        op("PTRADD", "unique:3:4@00001013:2", ["register:1c:4@00001013:0", "const:1:4", "const:4:4"], "00001013")
        op("STORE", "", ["const:1a1:4", "register:1c:4@00001013:0", "const:0:4"], "00001013")
        for at in ("00001013", "00001014"):
            f.raw_ops["00001000", at] = [" ---  STORE (const, 0x1a1, 4), (unique, 0x1, 4), (register, 0x0, 4)"]
        for line, name, at, node in ((6, "buffer", "00001012", ""), (6, "cursor", "00001012", ""),
                (8, "cursor", "00001013", ""), (9, "cursor", "00001013", ""),
                (11, "contained", "00001014", "stack:ffffffffffffffe8:4@00001014:0"), (12, "buffer", "00001015", "")):
            f.tokens["00001000", line].append(dict(text=name, anchor=at, node=node))
        return f, body

    def candidates(self, f, body):
        return stack.generate(f, "00001000", body, code_mask(body))

    def assert_refused(self, f, body):
        rows = self.candidates(f, body)
        self.assertTrue(rows)
        self.assertTrue(all(r["status"] == "review" for r in rows), rows)

    def test_exact_span_and_contained_store_share_one_word_carrier(self):
        f, body = self.fixture()
        rows = self.candidates(f, body)
        self.assertEqual(len(rows), 3)
        result = views.apply_body(body, rows)
        self.assertIn("undefined4 buffer [8];", result)
        self.assertIn("STLibraryView<undefined4, 0x10>(buffer) = 1;", result)
        self.assertNotIn("contained", result)
        self.assertEqual(body.count("\n"), result.count("\n"))
        self.assertIn("*cursor = 0;", result)
        self.assertIn("consume(buffer);", result)

    def test_protected_or_nongeneric_overlap_rejects_whole_bundle(self):
        for key, value in (("source", "USER_DEFINED"), ("source", "IMPORTED"), ("type", "/int")):
            f, body = self.fixture()
            f.slots["00001000"][1][key] = value
            self.assert_refused(f, body)

    def test_missing_or_foreign_stack_anchors_refuse(self):
        f, body = self.fixture()
        f.tokens["00001000", 11][0]["node"] = "stack:ffffffffffffffe4:4@00001014:0"
        self.assert_refused(f, body)
        f, body = self.fixture()
        f.ops["00001000", "00001015"][0]["args"][1] = "const:ffffffdc:4"
        self.assert_refused(f, body)

    def test_raw_width_and_forward_high_cursor_are_required(self):
        f, body = self.fixture()
        f.raw_ops["00001000", "00001013"] = []
        self.assert_refused(f, body)
        f, body = self.fixture()
        f.defs["00001000", "unique:3:4@00001013:2"]["args"][1] = "const:ffffffff:4"
        self.assert_refused(f, body)
        f, body = self.fixture()
        f.defs["00001000", "register:1c:4@00001013:0"]["args"][0] = "unique:foreign:4"
        self.assert_refused(f, body)

    def test_mid_chain_entry_cancels_constant_and_root_proof(self):
        f, body = self.fixture()
        f.ins["00001000", "00001100"] = dict(address="00001100", instruction="JMP 0x1012", mnemonic="JMP",
            flow="UNCONDITIONAL_JUMP", targets="00001012", fallthrough="")
        self.assert_refused(f, body)

    def test_extra_cursor_lifetime_and_escaping_overlap_are_not_silently_merged(self):
        f, body = self.fixture()
        f.tokens["00001000", 20] = [dict(text="cursor", anchor="00001100", node="")]
        self.assert_refused(f, body)
        f, body = self.fixture()
        self.assert_refused(f, body.replace("contained = 1", "consume(&contained)"))

    def test_boundary_does_not_truncate_or_swallow_another_object(self):
        f, body = self.fixture()
        f.slots["00001000"][2]["storage"] = "Stack[-0x4]:4"
        self.assert_refused(f, body)
        f, body = self.fixture()
        f.slots["00001000"].append(dict(name="frame", storage="Stack[-0x38]:1", kind="local", type="/undefined",
                                      source="DEFAULT", length="1"))
        body += "  Frame frame;\n"
        self.assert_refused(f, body)

    def test_no_rule_without_oversized_zero_loop_or_with_comments_only(self):
        f, body = self.fixture()
        self.assertEqual(self.candidates(f, body.replace("buffer [4]", "buffer [8]")), [])
        self.assertEqual(self.candidates(f, "/*" + body + "*/"), [])

    def test_a_second_frame_definition_cancels_machine_coordinates(self):
        f, body = self.fixture()
        f.ins["00001000", "00001100"] = dict(address="00001100", instruction="MOV EBP,EAX", mnemonic="MOV",
            flow="FALL_THROUGH", targets="", fallthrough="00001101")
        self.assert_refused(f, body)

    def test_assignment_result_must_not_escape_as_a_proxy(self):
        f, body = self.fixture()
        self.assert_refused(f, body.replace("contained = 1;", "consume(contained = 1);"))

    def test_multiple_spans_do_not_publish_overlapping_edit_bundles(self):
        f, body = self.fixture()
        loop = stack.LOOP.search(code_mask(body)).group()
        self.assert_refused(f, body + loop)

    def test_neutral_carrier_and_subspan_store_share_actual_bytes(self):
        compiler = shutil.which("clang++") or shutil.which("g++")
        if compiler is None:
            self.skipTest("native C++ compiler unavailable; ILP32 corpus audit is separate")
        with tempfile.TemporaryDirectory(prefix="st-stack-storage-") as tmp:
            root = Path(tmp)
            source = root / "test.cpp"
            source.write_text('''#include <cstdint>
#include "library-reference-views.hpp"
int main() {
    using undefined4 = std::uint32_t;
    struct { undefined4 before; undefined4 buffer[8]; undefined4 after; } c;
    c.before = 0x12345678; c.after = 0x87654321;
    auto *cursor = c.buffer;
    for (int n = 8; n != 0; n = n + -1) { *cursor = 0; cursor = cursor + 1; }
    STLibraryView<undefined4, 0x10>(c.buffer) = 0xa1b2c3d4;
    if (c.before != 0x12345678 || c.after != 0x87654321) return 1;
    for (int i = 0; i < 8; ++i) {
        if (c.buffer[i] != (i == 4 ? 0xa1b2c3d4 : 0)) return 2;
    }
    static_assert(sizeof(c.buffer) == 32);
    return 0;
}
''')
            command = [compiler, "-std=c++17", "-Wall", "-Wextra", "-Werror", "-I",
                       str(Path(__file__).resolve().parents[1] / "config"), str(source), "-o", str(root / "test")]
            subprocess.run(command, check=True, capture_output=True, timeout=30)
            subprocess.run([str(root / "test")], check=True, capture_output=True, timeout=30)


if __name__ == "__main__":
    unittest.main()
