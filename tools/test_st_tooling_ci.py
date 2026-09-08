from pathlib import Path
import unittest


class ToolingCIContractTests(unittest.TestCase):
    def setUp(self):
        self.repo = Path(__file__).resolve().parents[1]

    def test_ci_builds_the_shared_environment_before_its_container_entry(self):
        workflow = (self.repo / ".github/workflows/tooling.yml").read_text()
        build = "docker compose build ghidra"
        run = "docker compose run --rm ghidra shell /workspace/docker/st-command.sh tooling-check"
        self.assertIn(build, workflow)
        self.assertIn(run, workflow)
        self.assertLess(workflow.index(build), workflow.index(run))
        self.assertNotIn("run: docker/test-java-contracts.sh", workflow)
        self.assertNotIn("actions/setup-java", workflow)
        self.assertIn("persist-credentials: false", workflow)
        self.assertIn("lfs: false", workflow)

    def test_shared_entry_keeps_java_checks_and_real_ghidra_dependencies(self):
        runner = (self.repo / "docker/st-command.sh").read_text()
        entry = runner.split("    tooling-check)\n", 1)[1].split("        ;;", 1)[0]
        self.assertIn('"$repo/tools/st_tooling.py" check', entry)
        self.assertIn('"$repo/docker/test-java-contracts.sh"', entry)
        image = (self.repo / "docker/Dockerfile").read_text()
        self.assertIn("GHIDRA_SHA256", image)
        self.assertIn("sha256sum --check --strict", image)
        self.assertIn("ENV GHIDRA_HOME=/opt/ghidra", image)
        compose = (self.repo / "compose.yaml").read_text()
        self.assertIn("dockerfile: docker/Dockerfile", compose)
        self.assertIn("network_mode: none", compose)
        self.assertIn("target: /workspace/.git\n        read_only: true", compose)


if __name__ == "__main__":
    unittest.main()
