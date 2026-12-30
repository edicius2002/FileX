"""Cumulative CPU and peak memory for one dedicated benchmark worker and its children."""
import os
from pathlib import Path


def contador():
    if os.name == "nt":
        return _job()
    # The study runs one worker as PID 1 in its own Docker cgroup v2.
    if os.getpid() != 1 or Path("/proc/self/cgroup").read_text().strip() != "0::/":
        raise RuntimeError("A dedicated cgroup v2 container is required")
    root = Path("/sys/fs/cgroup")

    def read():
        stats = dict(line.split() for line in (root / "cpu.stat").read_text().splitlines())
        return int(stats["usage_usec"]) / 1000, int((root / "memory.peak").read_text())

    return "cgroup_v2", read


def _job():
    import ctypes as c
    from ctypes.wintypes import DWORD, HANDLE, BOOL

    class Accounting(c.Structure):
        _fields_ = [("user", c.c_int64), ("kernel", c.c_int64),
                    ("period", c.c_int64 * 2), ("counts", DWORD * 4)]

    class BasicLimits(c.Structure):
        _fields_ = [("times", c.c_int64 * 2), ("flags", DWORD),
                    ("working_set", c.c_size_t * 2), ("active", DWORD),
                    ("affinity", c.c_size_t), ("priority", DWORD), ("scheduling", DWORD)]

    class ExtendedLimits(c.Structure):
        _fields_ = [("limits", BasicLimits), ("io", c.c_uint64 * 6),
                    ("memory_limits", c.c_size_t * 2),
                    ("process_peak", c.c_size_t), ("job_peak", c.c_size_t)]

    kernel = c.WinDLL("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.argtypes = [c.c_void_p, c.c_wchar_p]
    kernel.CreateJobObjectW.restype = HANDLE
    kernel.AssignProcessToJobObject.argtypes = [HANDLE, HANDLE]
    kernel.AssignProcessToJobObject.restype = BOOL
    kernel.QueryInformationJobObject.argtypes = [HANDLE, c.c_int, c.c_void_p, DWORD, c.c_void_p]
    kernel.QueryInformationJobObject.restype = BOOL
    # One anonymous job for the lifetime of this dedicated worker. No limits.
    handle = kernel.CreateJobObjectW(None, None)
    if not handle or not kernel.AssignProcessToJobObject(handle, HANDLE(-1)):
        raise c.WinError(c.get_last_error())

    def read():
        cpu, memory = Accounting(), ExtendedLimits()
        for kind, buf in ((1, cpu), (9, memory)):
            if not kernel.QueryInformationJobObject(handle, kind, c.byref(buf), c.sizeof(buf), None):
                raise c.WinError(c.get_last_error())
        return (cpu.user + cpu.kernel) / 10000, memory.job_peak

    return "job", read
