import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def shell_scripts(root: Path) -> list[Path]:
    return sorted(
        script
        for directory in ("scripts", "deploy")
        for script in (root / directory).rglob("*.sh")
        if script.is_file()
    )


class ScriptTests(unittest.TestCase):
    def test_shell_scripts_parse(self):
        for script in shell_scripts(ROOT):
            with self.subTest(script=script.relative_to(ROOT)):
                subprocess.run(["bash", "-n", str(script)], check=True)

    def test_shell_script_discovery_includes_nested_deploy_scripts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for relative in (
                "scripts/lab_start.sh",
                "deploy/oracle/bootstrap-alpha.sh",
                "deploy/knottest/knotsatoshi-devnet.service",
            ):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()

            self.assertEqual(
                [script.relative_to(root).as_posix() for script in shell_scripts(root)],
                ["deploy/oracle/bootstrap-alpha.sh", "scripts/lab_start.sh"],
            )


if __name__ == "__main__":
    unittest.main()
