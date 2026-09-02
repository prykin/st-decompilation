"""Fail-fast checks with deliberately disabled shell errexit, like run_logged."""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest


class TrialRunnerTests(unittest.TestCase):
    def function(self, name):
        text = (Path(__file__).resolve().parents[1] / "docker/st-command.sh").read_text()
        start = text.index(name + "() {")
        return text[start:text.index("\n}\n", start) + 3]

    def test_failed_proof_stops_before_headless_even_without_errexit(self):
        for name, args in (("library_return_trial", "LIBRARY_TEST"),
                           ("library_return_apply_trial", "LIBRARY_TEST .st-local/old")):
            with self.subTest(command=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory).resolve()
                (root / ".st-local/old").mkdir(parents=True)
                script = self.function(name) + r'''
set +e
python3() { return 17; }
mktemp() { printf '%s\n' "$repo/.st-local/stage"; }
project_tree_sha256() { echo SHOULD_NOT_REACH_PROJECT; }
fail() { echo SHOULD_NOT_REACH_FAILURE_WRAPPER; return 99; }
''' + "\n" + name + " " + args
                result = subprocess.run(["bash", "-c", script], env=dict(os.environ, repo=str(root)),
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 17, result.stdout + result.stderr)
                self.assertNotIn("SHOULD_NOT_REACH", result.stdout)

    def test_logging_wrapper_preserves_fail_fast_inside_shell_functions(self):
        with tempfile.TemporaryDirectory() as directory:
            script = self.function("run_logged") + r'''
set +e
fail() { exit 99; }
task() { printf 'begin\n'; false; printf 'SHOULD_NOT_REACH_NEXT_STEP\n'; }
run_logged negative-test task
'''
            result = subprocess.run(["bash", "-c", script],
                env=dict(os.environ, log_root=directory, ST_HEARTBEAT_INTERVAL_SECONDS="1"),
                capture_output=True, text=True, timeout=10)
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("SHOULD_NOT_REACH", result.stdout)
            self.assertNotIn("SHOULD_NOT_REACH", (Path(directory) / "negative-test.latest.log").read_text())


if __name__ == "__main__":
    unittest.main()
