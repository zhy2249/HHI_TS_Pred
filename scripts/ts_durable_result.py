"""Publish immutable experiment outputs after the bytes and their directory entries reach storage."""
import errno
import os
import tempfile
from pathlib import Path


def sync_directory(path):
    if os.name != 'posix':
        return
    fd = os.open(path, os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0))
    try:
        try:
            os.fsync(fd)
        except OSError as exc:
            if exc.errno not in (errno.EINVAL, getattr(errno, 'ENOTSUP', errno.EINVAL)):
                raise
    finally:
        os.close(fd)


def sync_files(paths):
    parents = set()
    for value in paths:
        path = Path(value)
        with path.open('rb') as data:
            os.fsync(data.fileno())
        parents.add(path.parent)
    for directory in parents:
        sync_directory(directory)


def publish_text(path, content):
    path = Path(path)

    def compare_existing():
        if path.read_text() != content:
            raise ValueError(f'use a new result directory for changed data: {path}')

    if path.exists():
        compare_existing()
        return
    with tempfile.TemporaryDirectory(prefix='.publishing-', dir=path.parent) as staging:
        pending = Path(staging) / 'payload'
        with pending.open('x', newline='') as dst:
            dst.write(content)
            dst.flush()
            os.fsync(dst.fileno())
        try:
            os.link(pending, path)
        except FileExistsError:
            compare_existing()
        sync_directory(path.parent)
    sync_directory(path.parent)
