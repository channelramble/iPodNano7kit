"""Opens and repairs raw iOS disk images on a Mac, without an administrator password."""
import contextlib
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(*command, check=True):
    done = subprocess.run([str(c) for c in command], capture_output=True, text=True)
    if check and done.returncode:
        raise SystemExit(f"This didn't work: {' '.join(str(c) for c in command)}\n{done.stdout}{done.stderr}")
    return done.stdout


@contextlib.contextmanager
def attached(image):
    """The image as a disk of its own, not opened yet."""
    output = run("hdiutil", "attach", image, "-nomount", "-nobrowse", "-imagekey", "diskimage-class=CRawDiskImage")
    device = output.split()[0]
    try:
        yield device
    finally:
        for _ in range(5):
            if subprocess.run(["hdiutil", "detach", device], capture_output=True).returncode == 0:
                break
            time.sleep(1)


@contextlib.contextmanager
def opened(image, write=False):
    """The files of the image as a folder."""
    folder = Path(tempfile.mkdtemp(prefix="ipodnano7kit."))
    try:
        with attached(image) as device:
            run("diskutil", "mount", *([] if write else ["readOnly"]), "-mountPoint", folder, device)
            try:
                yield folder
                if write:
                    run("xattr", "-cr", folder, check=False)
                    for name in (".fseventsd", ".Spotlight-V100", ".Trashes"):
                        shutil.rmtree(folder / name, ignore_errors=True)
            finally:
                if subprocess.run(["diskutil", "unmount", folder], capture_output=True).returncode:
                    run("diskutil", "unmount", "force", folder, check=False)
    finally:
        with contextlib.suppress(OSError):
            folder.rmdir()


def finish(image):
    """Files written on a Mac belong to the wrong user for iOS. Sets the owners right, then checks the disk."""
    run(sys.executable, "-I", HERE / "hfs_fix_owners.py", image)
    with attached(image) as device:
        run("fsck_hfs", "-fy", device, check=False)
        if "appears to be OK" not in run("fsck_hfs", "-fn", device, check=False):
            raise SystemExit(f"The disk check found an error in {image}.")
