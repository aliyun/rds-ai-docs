import sys
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import deploy


class DeployTests(unittest.TestCase):
    def test_frozen_version_rejected_before_build(self):
        with patch.object(deploy.archive, "manifest", return_value={"1.0.0": "tree"}):
            with self.assertRaisesRegex(ValueError, "拒绝覆盖"):
                deploy.deploy("1.0.0", "gh-pages")

    def test_single_build_and_validation_before_commit(self):
        events = []

        @contextmanager
        def transaction(*args, **kwargs):
            events.append("start")
            yield
            events.append("commit")

        def run(command, **kwargs):
            events.append(command[0:2])
            if command[0] == "./scripts/build.sh":
                self.assertEqual(kwargs["env"]["MIKE_DOCS_VERSION"], "1.0.0")

        with (
            patch.object(deploy.archive, "manifest", return_value={}),
            patch.object(deploy.archive, "exists", return_value=False),
            patch.object(deploy.archive, "verify"),
            patch.object(deploy.utils, "load_config", return_value={"site_dir": "site"}),
            patch.object(deploy.commands, "deploy", transaction),
            patch.object(deploy.subprocess, "run", run),
        ):
            deploy.deploy("1.0.0", "gh-pages")
        self.assertEqual(events, ["start", ["./scripts/build.sh", "--strict"],
                                 ["python3", "scripts/verify.py"],
                                 ["python3", "scripts/check-policy.py"], "commit"])


if __name__ == "__main__":
    unittest.main()
