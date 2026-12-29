"""How long a process has really worked, not how long it waited for its turn on a busy computer."""
import ctypes, os
_l = ctypes.CDLL("/usr/lib/libSystem.B.dylib")
class _T(ctypes.Structure): _fields_ = [("n", ctypes.c_uint32), ("d", ctypes.c_uint32)]
_t = _T(); _l.mach_timebase_info(ctypes.byref(_t))


def worked(pid):
    """seconds of computing time of this process so far, None when it is gone"""
    b = (ctypes.c_uint64 * 64)(); return (b[2] + b[3]) * _t.n / _t.d / 1e9 if _l.proc_pid_rusage(pid, 0, ctypes.byref(b)) == 0 else None      # 16 bytes of name, then user time, system time


class State:
    """of a process: work = seconds of computing, awake = seconds in which it computed or waited for a free core (the rest it slept), memory in bytes"""
    def __init__(self, work, awake, memory): self.work, self.awake, self.memory = work, awake, memory


def state(pid):
    b = (ctypes.c_uint64 * 64)()
    if _l.proc_pid_rusage(pid, 4, ctypes.byref(b)) != 0: return None
    k = _t.n / _t.d / 1e9; return State((b[2] + b[3]) * k, b[36] * k, b[9])      # rusage_info_v4: user time, system time, runnable time, footprint
