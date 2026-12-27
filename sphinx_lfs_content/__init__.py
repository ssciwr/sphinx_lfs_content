import hashlib
import os
import requests
import shutil
import subprocess
import tarfile
import tempfile


GIT_LFS_FILE = "https://github.com/git-lfs/git-lfs/releases/download/v3.8.0/git-lfs-linux-amd64-v3.8.0.tar.gz"
GIT_LFS_CHECKSUM = "e455e00f15d9b95661b8d53498ffb0c3367962cf1ec73c31ab7369516cd6ab8d"


def _download_git_lfs(tmp_dir):
    git_lfs_content = requests.get(GIT_LFS_FILE).content
    checksum = hashlib.sha256(git_lfs_content).hexdigest()
    if checksum != GIT_LFS_CHECKSUM:
        raise ValueError("CheckSum of git-lfs tarball was incorrect!")

    archive = os.path.join(tmp_dir, "git-lfs.tar.gz")
    with open(archive, "wb") as tar:
        tar.write(git_lfs_content)
    with tarfile.open(archive, "r:gz") as tar:
        tar.extractall(path=tmp_dir)
    return os.path.join(tmp_dir, "git-lfs-3.8.0")


def _pull(env=None):
    # LFS skips checkout without its filters. Scope them to this pull so
    # Git won't depend on a temporary binary after the build.
    subprocess.check_call(
        [
            "git",
            "-c",
            "filter.lfs.clean=git-lfs clean -- %f",
            "-c",
            "filter.lfs.smudge=git-lfs smudge -- %f",
            "-c",
            "filter.lfs.process=git-lfs filter-process",
            "-c",
            "filter.lfs.required=true",
            "lfs",
            "pull",
        ],
        env=env,
    )


def checkout_lfs(*, skip_if_installed=False):
    if shutil.which("git-lfs") is not None:
        if not skip_if_installed:
            _pull()
        return

    with tempfile.TemporaryDirectory() as tmp_dir:
        # Recursive calls to git-lfs also need to find the temporary binary.
        env = os.environ.copy()
        env["PATH"] = _download_git_lfs(tmp_dir) + os.pathsep + env["PATH"]
        _pull(env)


def lfs_setup(_, config):
    checkout_lfs(skip_if_installed=True)

    # Execute all of the given post commands
    for cmd in config.lfs_content_post_commands:
        subprocess.check_call(cmd, shell=True)


def setup(app):
    app.add_config_value("lfs_content_post_commands", [], rebuild="")
    app.connect("config-inited", lfs_setup)

    return {"version": "1.1.12", "parallel_read_safe": True}
