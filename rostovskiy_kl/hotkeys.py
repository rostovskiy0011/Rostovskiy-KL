from pynput import keyboard

class GlobalHotkey:
    def __init__(self, callback, key="f6"):
        self.callback = callback
        self.key = key.lower()
        self.listener = None

    def start(self):
        mapping = {f"<{self.key}>": self.callback}
        self.listener = keyboard.GlobalHotKeys(mapping)
        self.listener.start()

    def stop(self):
        if self.listener:
            self.listener.stop()
            self.listener = None
