"""Publish generated templates together, keeping recoverable copies on failure."""

import os
import shutil
from pathlib import Path
from tempfile import mkdtemp


def check_destinations(output, names, force):
    if output.exists() and not output.is_dir():
        raise NotADirectoryError(f"not a directory: {output}")
    for name in names:
        target = output / name
        if target.is_symlink() or (target.exists() and not target.is_file()):
            raise OSError(f"expected a regular file destination: {target}")
        if target.exists() and not force:
            raise FileExistsError(f"{target} already exists; choose another --output-dir or use --force")


def publish(staged, output, names, force):
    import fcntl

    # The kernel releases this lock even if the generator is killed.
    directory = os.open(output, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(directory, fcntl.LOCK_EX)
        check_destinations(output, names, force)
        _replace_files(staged, output, names, force)
    finally:
        os.close(directory)


def _version(path):
    # Renaming a file changes ctime. Identity, size and mtime survive publication.
    stat = path.lstat()
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns


def _replace_files(staged, output, names, force):
    # This directory must outlive the temporary build directory if recovery fails.
    backup = Path(mkdtemp(prefix=".filing-recovery-", dir=output))
    originals = {}
    attempted = {}
    try:
        for name in names:
            if force and (output / name).exists():
                originals[name] = _version(output / name)
                shutil.copy2(output / name, backup / name)
        for name in names:
            target = output / name
            attempted[name] = _version(staged / name)
            if name in originals:
                if _version(target) != originals[name]:
                    raise OSError(f"{target} changed during generation")
                (staged / name).replace(target)
            else:
                # An editor may have saved a new file since preflight.
                target.hardlink_to(staged / name)
    except BaseException as failure:
        errors = []
        for name in reversed(attempted):
            target = output / name
            try:
                if name in originals:
                    # A failed rename leaves its source in place and needs no undo.
                    if (staged / name).exists():
                        continue
                    if _version(target) != attempted[name]:
                        raise OSError("newer edit retained")
                    (backup / name).replace(target)
                elif target.exists() and target.samefile(staged / name):
                    if _version(target) == attempted[name]:
                        target.unlink()
            except OSError as exc:
                errors.append(f"{name}: {exc}")
        if errors:
            raise OSError(f"rollback incomplete; recover files from {backup}: "
                          + "; ".join(errors)) from failure
        shutil.rmtree(backup)
        raise
    shutil.rmtree(backup)
