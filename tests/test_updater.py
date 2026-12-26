import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

UPDATER = Path(__file__).resolve().parents[1] / "Resources/scripts/updater.sh"


@unittest.skipUnless(shutil.which("bash"), "requires bash")
class UpdaterTests(unittest.TestCase):
    def assert_blocked(self, env, *args):
        # 実際の環境変数は一切渡さず、外部ツールも呼べない状態で確認する。
        with tempfile.TemporaryDirectory() as directory:
            run = subprocess.run(
                [shutil.which("bash"), str(UPDATER), *args],
                env={"PATH": directory, **env},
                cwd=directory,
                capture_output=True,
                text=True,
                timeout=5,
            )
            self.assertEqual(run.returncode, 1)
            self.assertIn("restricted to approved upstream CircleCI", run.stderr)
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_local_and_fork(self):
        self.assert_blocked({})
        self.assert_blocked(
            {
                "CIRCLECI": "true",
                "CIRCLE_PROJECT_USERNAME": "toukanno",
                "CIRCLE_PROJECT_REPONAME": "pokeapi",
                "CIRCLE_BRANCH": "master",
            },
            "--approved",
        )

    def test_unapproved_or_untrusted_branch(self):
        env = {
            "CIRCLECI": "true",
            "CIRCLE_PROJECT_USERNAME": "PokeAPI",
            "CIRCLE_PROJECT_REPONAME": "pokeapi",
            "CIRCLE_BRANCH": "master",
        }
        self.assert_blocked(env)
        self.assert_blocked({**env, "CIRCLE_BRANCH": "feature"}, "--approved")
