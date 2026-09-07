"""Fail-fast checks with deliberately disabled shell errexit, like run_logged."""
from pathlib import Path
import os
import subprocess
import signal
import tempfile
import unittest


class TrialRunnerTests(unittest.TestCase):
    def function(self, name):
        text = (Path(__file__).resolve().parents[1] / "docker/st-command.sh").read_text()
        start = text.index(name + "() {")
        return text[start:text.index("\n}\n", start) + 3]

    def test_failed_proof_stops_before_headless_even_without_errexit(self):
        for name, args in (("library_return_trial", "LIBRARY_TEST"),
                           ("library_return_trial", "LIBRARY_TEST private-parameter .st-local/control"),
                           ("library_return_trial", "LIBRARY_TEST private-source .st-local/control"),
                           ("library_trial_frontier", "LIBRARY_TEST .st-local/rejected"),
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

    def test_clone_failure_report_uses_portable_tail_syntax(self):
        body = self.function("library_return_apply_trial")
        self.assertIn('tail -n 60 -- "$staging/"*.log', body)
        self.assertNotIn('tail -60 ', body)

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

    def test_log_writer_failure_is_not_success(self):
        for producer, expected in ((0, 23), (17, 17)):
            with self.subTest(producer=producer), tempfile.TemporaryDirectory() as directory:
                script = self.function("run_logged") + r'''
fail() { exit 99; }
tee() { command cat >/dev/null; return 23; }
task() { printf 'diagnostic\n'; return "$PRODUCER_STATUS"; }
run_logged log-failure task
'''
                result = subprocess.run(["bash", "-c", script],
                    env=dict(os.environ, log_root=directory, ST_HEARTBEAT_INTERVAL_SECONDS="30",
                             PRODUCER_STATUS=str(producer)), capture_output=True, text=True, timeout=5)
                self.assertEqual(result.returncode, expected, result.stderr)
                self.assertIn("Log writer failed", result.stderr)

    def test_long_heartbeat_does_not_keep_completed_command_pipe_open(self):
        with tempfile.TemporaryDirectory() as directory:
            script = self.function("run_logged") + "\nfail() { exit 99; }\nrun_logged done true\n"
            result = subprocess.run(["bash", "-c", script],
                env=dict(os.environ, log_root=directory, ST_HEARTBEAT_INTERVAL_SECONDS="60"),
                capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_termination_stops_owned_task_and_does_not_promote_log(self):
        with tempfile.TemporaryDirectory() as directory:
            script = self.function("run_logged") + r'''
fail() { exit 99; }
task() { printf 'READY\n'; sleep 60; printf 'SHOULD_NOT_REACH\n'; }
run_logged interrupted task
'''
            process = subprocess.Popen(["bash", "-c", script], start_new_session=True,
                env=dict(os.environ, log_root=directory, ST_HEARTBEAT_INTERVAL_SECONDS="60"),
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            try:
                self.assertEqual(process.stdout.readline().strip(), "READY")
                os.killpg(process.pid, signal.SIGTERM)
                stdout, stderr = process.communicate(timeout=5)
                self.assertNotEqual(process.returncode, 0)
                self.assertNotIn("SHOULD_NOT_REACH", stdout)
                self.assertFalse((Path(directory) / "interrupted.latest.log").exists())
            finally:
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.communicate()


if __name__ == "__main__":
    unittest.main()
