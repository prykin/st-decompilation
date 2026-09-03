import os
import subprocess
import sys
import signal
from pathlib import Path
import unittest
from unittest.mock import patch
from sttool.process import run, budget


class ProcessTests(unittest.TestCase):
    def test_success_and_failed_child(self):
        self.assertEqual(run([sys.executable, '-c', 'print(42)'], capture_output=True, text=True).stdout, '42\n')
        with self.assertRaises(subprocess.CalledProcessError):
            run([sys.executable, '-c', 'raise SystemExit(7)'], check=True)

    def test_timeout_is_failure_and_closes_descendant_pipes(self):
        # The grandchild owns the pipe too: killing only its parent would hang.
        code = 'import subprocess,time; subprocess.Popen(["sleep","60"]); time.sleep(60)'
        with self.assertRaises(subprocess.TimeoutExpired):
            run([sys.executable, '-c', code], timeout=0.1, capture_output=True)

    def test_invalid_budget(self):
        for value in ('0', '-1', 'nan', 'inf', '86401'):
            with patch.dict(os.environ, ST_TOOL_TIMEOUT_SECONDS=value), self.assertRaises(ValueError):
                budget()

    def test_sigterm_stops_compiler_worker_group(self):
        code = '''
from sttool.process import run, supervised
import sys
@supervised
def work():
    run([sys.executable, '-c', 'import time; print("READY",flush=True); time.sleep(60)'])
work()
'''
        env=dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parent))
        child=subprocess.Popen([sys.executable,'-c',code],env=env,
            stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
        try:
            self.assertEqual(child.stdout.readline().strip(),'READY')
            child.send_signal(signal.SIGTERM)
            child.communicate(timeout=5)
            self.assertEqual(child.returncode,143)
        finally:
            if child.poll() is None:
                os.killpg(child.pid,signal.SIGKILL);child.communicate()
