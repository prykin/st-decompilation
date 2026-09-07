import struct
import unittest

import st_windows_x86_probe as probe


def coff(machine=0x14c, timestamp=0):
    return struct.pack("<HHIIIHH", machine, 1, timestamp, 0, 0, 0, 0) + bytes(40)


def archive(name="integer.obj/", timestamp=0, body=None):
    body = coff() if body is None else body
    header = f"{name:<16}{timestamp:<12}{0:<6}{0:<6}{100644:<8}{len(body):<10}`\n".encode("ascii")
    return b"!<arch>\n" + header + body + (b"\n" if len(body) % 2 else b"")


def pe():
    data = bytearray(1024)
    data[:2] = b"MZ"
    struct.pack_into("<I", data, 0x3c, 128)
    data[128:132] = b"PE\0\0"
    struct.pack_into("<HHIIIHH", data, 132, 0x14c, 1, 0, 0, 0, 224, 2)
    struct.pack_into("<H", data, 152, 0x10b)
    struct.pack_into("<I", data, 168, 0x1000)
    struct.pack_into("<H", data, 220, 3)
    struct.pack_into("<IIII", data, 384, 16, 0x1000, 512, 512)
    struct.pack_into("<I", data, 412, 0x60000020)
    return data


class WindowsProbeTests(unittest.TestCase):
    def test_coff_rejects_wrong_architecture_timestamp_and_bounds(self):
        self.assertEqual(probe.coff_header(coff())["machine"], "I386")
        for data in (coff(0x8664), coff(timestamp=7), coff()[:40], b"!<arch>\n"):
            with self.assertRaises(probe.ProbeError):
                probe.coff_header(data)

    def test_archive_keeps_exact_member_bytes_without_wall_time(self):
        self.assertEqual(probe.archive_members(archive()), [("integer.obj", coff())])
        for data in (archive(timestamp=1), archive()[:-1], archive(name="/100"), b"ELF"):
            with self.assertRaises(probe.ProbeError):
                probe.archive_members(data)

    def test_pe_requires_executable_x86_entry_and_pinned_timestamp(self):
        data = pe()
        self.assertEqual(probe.pe_header(data)["entry_rva"], 0x1000)
        for offset, fmt, value in ((132, "H", 0x8664), (136, "I", 5), (152, "H", 0x20b),
                                   (168, "I", 0x2000), (220, "H", 2), (412, "I", 0x40000040)):
            bad = bytearray(data)
            struct.pack_into("<" + fmt, bad, offset, value)
            with self.assertRaises(probe.ProbeError):
                probe.pe_header(bad)

    def assembly(self):
        names = {"_st_fixture_cdecl": "ret", "_st_fixture_stdcall@8": "ret 8",
                 "_st_fixture_thiscall": "mov eax, dword ptr [ecx + 1]\nret 4",
                 "@st_fixture_fastcall@8": "lea eax, [ecx + edx]\nret",
                 "_st_fixture_x87": "fld qword ptr [esp + 4]\nret",
                 "_st_fixture_byte": "mov al, byte ptr [esp + 4]\nret",
                 "_st_fixture_word": "mov ax, word ptr [esp + 4]\nret"}
        return "\n".join("00000000 <" + name + ">:\n" + "\n".join(" 0: " + line for line in body.splitlines())
                         for name, body in names.items())

    def test_machine_abi_controls_reject_cleanup_receiver_and_x87_regression(self):
        assembly = self.assembly()
        self.assertEqual(probe.abi_controls(assembly, "")["thiscall_cleanup"], 4)
        for before, after in (("ret 8", "ret"), ("[ecx + 1]", "[edx + 1]"),
                              ("[ecx + edx]", "[ecx + ecx]"), ("fld qword", "movsd xmm0, qword"),
                              ("_st_fixture_stdcall@8", "_st_fixture_stdcall")):
            with self.subTest(before=before), self.assertRaises(probe.ProbeError):
                probe.abi_controls(assembly.replace(before, after), "")

    def test_duplicate_disassembly_function_is_not_a_second_independent_proof(self):
        assembly = self.assembly()
        with self.assertRaises(probe.ProbeError):
            probe.abi_controls(assembly, assembly)

    def test_source_transport_keeps_declarations_and_definitions(self):
        source = probe.convention_transport_source()
        for convention in ('cdecl', 'stdcall', 'thiscall', 'fastcall'):
            self.assertEqual(source.count('__' + convention + ' st_fixture_transport_' + convention), 2)

    def test_transport_control_rejects_syntax_valid_cdecl_substitution(self):
        functions = {'_st_fixture_transport_cdecl': 'ret', '_st_fixture_transport_stdcall@8': 'ret 8',
                     '_st_fixture_transport_thiscall': 'mov eax, dword ptr [ecx]\nret 4',
                     '@st_fixture_transport_fastcall@8': 'lea eax, [ecx + edx]\nret'}
        assembly = '\n'.join('00000000 <' + name + '>:\n' + '\n'.join(' 0: ' + line for line in body.splitlines())
                             for name, body in functions.items())
        self.assertEqual(len(probe.transport_abi_controls(assembly)), 4)
        for bad in (assembly.replace('@8', ''), assembly.replace('ret 8', 'ret'),
                    assembly.replace('[ecx]', '[edx]'), assembly.replace('[ecx + edx]', '[ecx + ecx]')):
            with self.assertRaises(probe.ProbeError):
                probe.transport_abi_controls(bad)


if __name__ == "__main__":
    unittest.main()
