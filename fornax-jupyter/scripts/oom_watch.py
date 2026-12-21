#!/opt/jupyter/bin/python
# Copyright 2026, University of Maryland, All Rights Reserved

import time
import os
import sys
import signal
from pathlib import Path

# Processes that must NEVER be killed (Jupyter UI, init system, shells, etc.)
PROTECTED = [
    'jupyter', 'jupyterhub-singleuser', 'start-singleuser.py', 'oom_watch',
    'node'
]
# Do not kill processes using less than this amount of memory
MIN_KILL_MB = 1024


def read_int(paths, default=None):
    """Helper to read the first valid integer from a list of
    paths (handles cgroup v2 & v1)"""
    for p in paths:
        try:
            txt = Path(p).read_text().strip()
            return default if txt == 'max' else int(txt)
        except Exception:
            continue
    return default


def read_reclaimable(default=None):
    """Return safely reclaimable file cache in bytes (handles cgroup v2 & v1).
    cgroup memory usage includes Linux page cache that the kernel will
    automatically drop under memory pressure before triggering OOM."""
    p_v2 = Path('/sys/fs/cgroup/memory.stat')
    if p_v2.exists():
        try:
            # inactive_file is unused page cache (excludes anon and tmpfs/shmem).
            # Subtract dirty/writeback pages since unflushed writes cannot be
            # reclaimed until written to disk.
            stats = {k: int(v) for line in p_v2.read_text().splitlines()
                     if len(line.split()) == 2 for k, v in [line.split()]}
            reclaimable = (stats.get('inactive_file', 0)
                           - stats.get('file_dirty', 0)
                           - stats.get('file_writeback', 0))
            return max(0, reclaimable)
        except Exception:
            return 0

    p_v1 = Path('/sys/fs/cgroup/memory/memory.stat')
    if p_v1.exists():
        try:
            # total_inactive_file is the hierarchical cgroup v1 equivalent
            for line in p_v1.read_text().splitlines():
                if line.startswith('total_inactive_file '):
                    return int(line.split()[1])
        except Exception:
            return 0

    return 0


def watchdog():
    limit = read_int(['/sys/fs/cgroup/memory.max',
                      '/sys/fs/cgroup/memory/memory.limit_in_bytes'])
    if not limit:
        return print("[OOM_WATCH] No memory limit found. Exiting.")

    # Tiered buffer: 1GB for <16GB limits, 2.5GB for larger
    buffer_bytes = int((1.0 if (limit / 1024**3) < 16 else 2.5) * 1024**3)
    print((f"[OOM_WATCH] Started. Limit: {limit//1024**2}MB, "
           f"Buffer: {buffer_bytes//1024**2}MB"))

    while True:
        time.sleep(0.5)
        used = read_int(['/sys/fs/cgroup/memory.current',
                         '/sys/fs/cgroup/memory/memory.usage_in_bytes'])
        if not used:
            continue

        # Exclude reclaimable file cache so cached reads don't cause false kills
        reclaimable = read_reclaimable()
        effective_used = max(0, used - reclaimable)

        # If memory is safe, do nothing
        if (limit - effective_used) > buffer_bytes:
            continue

        print(("[OOM_WATCH] Low memory! "
               f"({effective_used//1024**2}MB effective / "
               f"{used//1024**2}MB raw / {reclaimable//1024**2}MB cache / "
               f"{limit//1024**2}MB limit). Scanning..."))
        processes = []

        # Scan all numeric directories in /proc
        for p in Path('/proc').glob('[0-9]*'):
            try:
                cmd = p.joinpath(
                    'cmdline').read_text().replace('\0', ' ').strip()
                pid = int(p.name)

                # Skip empty commands, protected system processes,
                # and the watchdog itself
                if (
                    not cmd or
                    any(x in cmd for x in PROTECTED) or
                    pid == os.getpid()
                ) and 'runtime/kernel' not in cmd:
                    print(f"[OOM_WATCH] skipping: {cmd}")
                    continue

                # statm 2nd column is RSS in 4KB pages
                mem_bytes = int(
                    p.joinpath('statm').read_text().split()[1]) * 4096

                # Only add to our list if it's actually large enough to matter
                if mem_bytes >= (MIN_KILL_MB * 1024 * 1024):
                    processes.append((pid, mem_bytes, cmd))

            except Exception:
                pass  # Process exited while reading

        if processes:
            # Find the largest non-protected process
            pid, mem, cmd = max(processes, key=lambda x: x[1])
            mem_mb = mem // 1024**2
            print(f"[OOM_WATCH] Killing PID {pid} ({mem_mb}MB): {cmd[:200]}")

            # Notify user and kill
            msg = ("SYSTEM ALERT: Process terminated to prevent server "
                   f"crash.\nTime: {time.ctime()}\nProcess: "
                   f"{cmd}\nMemory: ~{mem_mb} MB\n")
            try:
                # write to a notification file
                user = os.environ.get('JUPYTERHUB_USER', 'jovyan')
                notification_file = Path(f'/home/{user}/_MEMORY_WATCH.txt')
                notification_file.write_text(msg)
                notification_file.chmod(0o666)
            except Exception:
                pass

            try:
                os.kill(pid, signal.SIGTERM)
            except Exception:
                pass

            # Wait for OS to reclaim memory before checking again
            time.sleep(10)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        # if --delay is passed, wait for 3min before starting
        if sys.argv[1] == '--delay':
            time.sleep(5 * 60)

    # start the watcher
    watchdog()