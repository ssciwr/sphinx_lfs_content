import os
import subprocess
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from sphinx_lfs_content import lfs_setup
from sphinx_lfs_content.__main__ import main


class TestCheckout(unittest.TestCase):
    @patch("sphinx_lfs_content.shutil.which", return_value="/usr/bin/git-lfs")
    @patch("sphinx_lfs_content.subprocess.check_call")
    def test_existing_lfs(self, run, which):
        main([])
        run.assert_called_once()
        self.assertEqual(run.call_args[0][0][-2:], ["lfs", "pull"])

        # The extension still skips checkout and runs the configured commands.
        run.reset_mock()
        lfs_setup(None, SimpleNamespace(lfs_content_post_commands=["post-command"]))
        run.assert_called_once_with("post-command", shell=True)

    @patch("sphinx_lfs_content.shutil.which", return_value=None)
    @patch("sphinx_lfs_content._download_git_lfs", return_value="/tmp/lfs")
    @patch("sphinx_lfs_content.subprocess.check_call")
    def test_temporary_lfs(self, run, download, which):
        original_path = os.environ["PATH"]
        run.side_effect = subprocess.CalledProcessError(1, "git")
        with self.assertRaises(subprocess.CalledProcessError):
            main([])
        download.assert_called_once()
        path = run.call_args[1]["env"]["PATH"]
        self.assertEqual(path, "/tmp/lfs" + os.pathsep + original_path)
        self.assertEqual(os.environ["PATH"], original_path)
