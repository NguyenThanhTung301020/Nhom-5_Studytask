"""Python tự nạp tệp này ở MỌI tiến trình con khi do_phu.py đưa thư mục này vào PYTHONPATH: bật đo độ phủ cho API
mà kiểm thử khởi động bằng subprocess. Chạy kiểm thử bình thường thì tệp này không được nạp."""
import os

if os.environ.get('COVERAGE_PROCESS_START'):
    import coverage
    _cov = coverage.process_startup()

    if os.name == 'nt' and _cov:
        # Windows không có SIGTERM: Popen.terminate() giết ngay, số liệu chưa kịp ghi. Đổi thành báo cho tiến trình con
        # (qua một event có tên) tự ghi số liệu rồi thoát; quá 10 giây mới giết như cũ.
        import ctypes, subprocess, threading
        _k = ctypes.WinDLL('kernel32', use_last_error=True)
        _k.CreateEventW.restype = _k.OpenEventW.restype = ctypes.c_void_p
        _k.CreateEventW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_wchar_p]
        _k.OpenEventW.argtypes = [ctypes.c_uint32, ctypes.c_int, ctypes.c_wchar_p]
        _k.SetEvent.argtypes = _k.CloseHandle.argtypes = [ctypes.c_void_p]
        _k.WaitForMultipleObjects.argtypes = [ctypes.c_uint32, ctypes.c_void_p, ctypes.c_int, ctypes.c_uint32]
        _name = 'studytask-do-phu-%d'
        # python.exe trong venv chỉ là trình khởi chạy: tiến trình thật là con của nó, nên nghe cả mã tiến trình cha
        _events = (ctypes.c_void_p * 2)(*[_k.CreateEventW(None, 1, 0, _name % p) for p in (os.getpid(), os.getppid())])

        def _wait_stop():
            _k.WaitForMultipleObjects(2, _events, 0, 0xFFFFFFFF)
            _cov.stop(); _cov.save()
            os._exit(1)

        threading.Thread(target=_wait_stop, daemon=True).start()
        _kill = subprocess.Popen.terminate

        def _terminate(self):
            h = _k.OpenEventW(2, 0, _name % self.pid) if self.poll() is None else None
            if h:
                _k.SetEvent(h); _k.CloseHandle(h)
                try:
                    self.wait(10); return
                except subprocess.TimeoutExpired:
                    pass
            _kill(self)

        subprocess.Popen.terminate = _terminate
