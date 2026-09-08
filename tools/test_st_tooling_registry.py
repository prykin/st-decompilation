import csv
from pathlib import Path
import re
import subprocess
import unittest


class RegistryTests(unittest.TestCase):
    def test_parameter_domain_option_reaches_the_read_only_handler(self):
        root = Path(__file__).resolve().parents[1]
        for count, accepted in ((0, False), (1, True), (2, True), (3, False)):
            result = subprocess.run(["bash", "-c", 'source "$1"; st_validate_command library-parameter-trial "$2" "$3"',
                                     "--", str(root / "docker/commands.sh"), str(count), str(root / "docker/commands.tsv")],
                                    capture_output=True, timeout=10)
            self.assertEqual(result.returncode == 0, accepted, result.stderr)
        body = (root / "docker/st-command.sh").read_text().split('    library-parameter-trial)\n', 1)[1].split('        ;;', 1)[0]
        self.assertIn('"${2:-all}" == pointer-cells', body)
        self.assertIn('with_project_read_lock', body)
        self.assertIn('parameter "${2:-all}"', body)

    def test_command_registry_matches_every_handler_and_lock(self):
        root=Path(__file__).resolve().parents[1]
        text=(root/'docker/st-command.sh').read_text().split('case "$command" in\n',1)[1]
        handlers={}
        for names,body in re.findall(r'^    ([A-Za-z][A-Za-z0-9_|-]*)\)\n(.*?)^        ;;',text,re.M|re.S):
            for name in names.split('|'):handlers[name]=body
        with (root/'docker/commands.tsv').open() as stream:
            rows=list(csv.DictReader(stream,delimiter='\t'))
        self.assertEqual(len(rows),len({r['command'] for r in rows}))
        self.assertEqual({r['command'] for r in rows},set(handlers))
        for row in rows:
            body=handlers[row['command']]
            access='write' if 'with_project_lock ' in body or 'exec 9>' in body else 'read' if 'with_project_read_lock ' in body else 'none'
            self.assertEqual(row['project_access'],access,row['command'])

    def test_pipeline_schedule_keeps_abi_barriers_explicit(self):
        root=Path(__file__).resolve().parents[1]
        pipeline=(root/'scripts/STRecoveryPipeline.java').read_text()
        self.assertIn('STPipelineRegistry.validateSources',pipeline)
        self.assertIn('STAbiRegressionGate.java',pipeline)
        self.assertIn('requireNoOpenTransaction',pipeline)
        self.assertIn('STImplementationIdentity.digest',pipeline)

    def test_mutating_headless_commands_reject_save_failures(self):
        root=Path(__file__).resolve().parents[1]
        wrapper=(root/'docker/st-command.sh').read_text()
        save_guard=re.search(
            r'ghidra_save_failed\(\) \{(.*?)^\}',wrapper,re.M|re.S)
        self.assertIsNotNone(save_guard)
        self.assertIn('Error during analysis:',save_guard.group(1))
        self.assertIn('Save failed for processed file:',save_guard.group(1))
        recovery=re.search(r'run_recovery\(\) \{(.*?)^\}',wrapper,re.M|re.S)
        script=re.search(r'run_script\(\) \{(.*?)^\}',wrapper,re.M|re.S)
        self.assertIsNotNone(recovery)
        self.assertIsNotNone(script)
        self.assertGreaterEqual(recovery.group(1).count('ghidra_save_failed'),2)
        self.assertIn('ghidra_save_failed',script.group(1))
