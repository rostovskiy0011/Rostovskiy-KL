import threading
import time
from pynput.mouse import Button, Controller

BUTTONS = {"ЛКМ": Button.left, "ПКМ": Button.right, "СКМ": Button.middle}

class ClickEngine:
    """Runs mouse actions on a daemon thread; stop() always releases held buttons."""
    def __init__(self):
        self.mouse = Controller()
        self._stop = threading.Event()
        self._thread = None
        self._held = None
        self._lock = threading.Lock()

    @property
    def running(self):
        return self._thread is not None and self._thread.is_alive()

    def start(self, mode, button_name, interval_ms=100, fixed_position=False, x=0, y=0):
        self.stop()
        self._stop.clear()
        button = BUTTONS[button_name]

        def worker():
            try:
                if mode == "hold":
                    if fixed_position:
                        self.mouse.position = (x, y)
                    self.mouse.press(button)
                    self._held = button
                    while not self._stop.wait(0.05):
                        if fixed_position:
                            self.mouse.position = (x, y)
                else:
                    delay = max(1, interval_ms) / 1000.0
                    while not self._stop.is_set():
                        if fixed_position:
                            self.mouse.position = (x, y)
                        self.mouse.press(button)
                        self.mouse.release(button)
                        self._stop.wait(delay)
            finally:
                if self._held is not None:
                    try:
                        self.mouse.release(self._held)
                    finally:
                        self._held = None

        self._thread = threading.Thread(target=worker, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        thread = self._thread
        if thread and thread.is_alive() and thread is not threading.current_thread():
            thread.join(timeout=0.5)
        if self._held is not None:
            try:
                self.mouse.release(self._held)
            except Exception:
                pass
            self._held = None
        self._thread = None
