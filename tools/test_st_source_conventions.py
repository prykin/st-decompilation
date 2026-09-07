"""Calling conventions are source input, not optional decompiler decoration."""
import unittest
from pathlib import Path

from sttool.source.conventions import declaration_convention, restore_convention
from st_source_tree import GenerationError, SourceTreeGenerator, TypeEmitter
from sttool.source.library import LibraryReferenceGenerator


class ConventionTests(unittest.TestCase):
    def test_default_stdcall_and_recursion(self):
        text = '/* __cdecl wrong() {} */\nint\nst::fn_00001000(int x) { return st::fn_00001000(x); }'
        expected = text.replace('st::fn_00001000', '__stdcall st::fn_00001000', 1)
        self.assertEqual(restore_convention(text, 'st::fn_00001000', '__stdcall'), expected)
        self.assertEqual(restore_convention(expected, 'st::fn_00001000', '__stdcall'), expected)

    def test_callback_parameter_is_not_the_own_convention(self):
        text = 'void f(void (__cdecl *callback)(int)) { callback(1); }'
        self.assertEqual(restore_convention(text, 'f', '__stdcall'),
                         'void __stdcall f(void (__cdecl *callback)(int)) { callback(1); }')

    def test_unknown_or_custom_is_not_inferred(self):
        text = 'int __fastcall f(int x) { return x; }'
        for expected in ('unknown', None, '__custom_ebp'):
            self.assertEqual(restore_convention(text, 'f', expected), text)

    def test_explicit_mismatch_refused(self):
        with self.assertRaisesRegex(GenerationError, 'mismatch'):
            restore_convention('int __cdecl f(int x) { return x; }', 'f', '__stdcall')

    def test_call_and_nested_declarator_refused(self):
        for text in ('void g() { f(); }', 'int x; int f();', 'f();',
                     'int (__cdecl *f())(int) { return 0; }'):
            with self.subTest(text=text), self.assertRaises(GenerationError):
                restore_convention(text, 'f', '__stdcall')

    def test_noreturn_multiline_and_comments_preserved(self):
        text = '#include "ignored.h"\n[[noreturn]] void\n/* retained */ f() { trap(); }'
        expected = text.replace(' f()', ' __stdcall f()')
        self.assertEqual(restore_convention(text, 'f', '__stdcall'), expected)
        self.assertEqual(declaration_convention(expected, 'f')[0], '__stdcall')

    def test_game_and_library_paths_share_the_rule(self):
        function = dict(address='00001000', name='run', qualified_name='run',
                        calling_convention='__stdcall', parameters=[], callees=[])
        for cls, method in ((SourceTreeGenerator, '_transform_body'),
                            (LibraryReferenceGenerator, '_reference_body')):
            generator = SourceTreeGenerator(Path('.'), Path('.'), Path('out'), Path('receipt'))
            generator.type_emitter = TypeEmitter([], generator.issues)
            actual = getattr(cls, method)(generator, function, 'int run() { return 3; }')
            self.assertIn('int __stdcall st::fn_00001000()', actual)
            declaration = generator._body_declaration('00001000', actual)
            self.assertIn('int __stdcall fn_00001000()', declaration)


if __name__ == '__main__':
    unittest.main()
