import copy
import unittest

import st_library_continuations as continuation
import st_link_surface as link
import test_st_library_breakpoints as fixtures


class ContinuationAuditTests(unittest.TestCase):
    def fixture(self):
        site, facts, blocks, tokens = fixtures.BreakpointTests().fixture()
        function = site['function']
        instructions = [dict(function=a, address=at, **r) for (a, at), r in facts.ins.items()]
        instructions.insert(0, dict(function=function, address=function, mnemonic='JMP', length='2',
            instruction='JMP 0x1020', fallthrough='', targets=site['address'], flow='UNCONDITIONAL_JUMP'))
        instructions[1].update(instruction='INT3', flow='CALL_TERMINATOR', fallthrough='', targets='')
        instructions[2].update(length='3', mnemonic='RET', instruction='RET 0x4', flow='TERMINATOR', fallthrough='', targets='')
        raw = [dict(function=function, address=site['address'], sequence='0', pcode='raw INT3')]
        high = [dict(function=function, anchor=site['address'], sequence='0', opcode='CALLOTHER', output='', inputs='const:660:4')]
        return instructions, raw, high, tokens, blocks, [site], {function}

    def test_exact_proved_resumption_closes_only_normal_return_cleanup(self):
        args = self.fixture()
        original = copy.deepcopy(args[0])
        proofs = continuation.prove(*args)
        result = continuation.cleanup('00001000', args[0], proofs)
        self.assertEqual(result, dict(cleanup=4, return_sites='00001021'))
        self.assertEqual(args[0], original)
        self.assertNotIn('return_type', result)
        self.assertIsNone(continuation.cleanup('00001000', args[0], []))

    def test_missing_duplicate_foreign_trap_or_edited_high_successor_refused(self):
        for edit in (
            lambda a: a[5].clear(),
            lambda a: a[5].append(dict(a[5][0])),
            lambda a: a[5][0].update(function='00002000'),
            lambda a: a[4][0].update(successors=''),
            lambda a: a[4][1].update(start='00001022'),
            lambda a: a[2][0].update(output='register:0:4'),
            lambda a: a[2][0].update(opcode='CALLIND'),
            lambda a: a[3].append(dict(a[3][0], anchor='00001019')),
            lambda a: a[0].append(dict(a[0][0])),
        ):
            args = self.fixture()
            edit(args)
            with self.subTest(edit=edit), self.assertRaises(link.InventoryError):
                continuation.prove(*args)

    def test_cleanup_cannot_borrow_a_foreign_unproved_or_changed_continuation(self):
        args = self.fixture()
        proofs = continuation.prove(*args)
        for changed in ([*proofs, proofs[0]], [dict(proofs[0], status='review')],
                        [dict(proofs[0], continuation='00001022')],
                        [dict(proofs[0], function='00002000')]):
            self.assertIsNone(continuation.cleanup('00001000', args[0], changed))
        args[0][-1]['instruction'] = 'JMP EAX'
        args[0][-1]['mnemonic'] = 'JMP'
        self.assertIsNone(continuation.cleanup('00001000', args[0], proofs))

    def test_selection_is_deduplicated_exact_terminal_chain_not_names(self):
        cells = [dict(chain='00001000|00002000'), dict(chain='00002000'), dict(chain='00003000')]
        self.assertEqual([r['function'] for r in continuation.targets(cells)], ['00002000', '00003000'])
        self.assertTrue(all('read-only' in r['reason'] for r in continuation.targets(cells)))
        for chain in ('', '00001000|', 'name', '00001000|name'):
            with self.assertRaises(link.InventoryError):
                continuation.targets([dict(chain=chain)])


if __name__ == '__main__':
    unittest.main()
