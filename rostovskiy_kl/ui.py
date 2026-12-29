from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QSpinBox, QCheckBox, QGroupBox, QFormLayout, QMessageBox
)
from pynput.mouse import Controller
from .engine import ClickEngine

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Rostovskiy KL")
        self.setMinimumSize(520, 510)
        self.engine = ClickEngine()
        self.active = False
        self.mouse = Controller()
        self._build_ui()
        self._apply_style()
        from .hotkeys import GlobalHotkey
        self.hotkey = GlobalHotkey(self.toggle)
        self.hotkey.start()
        self.status_timer = QTimer(self)
        self.status_timer.timeout.connect(self.refresh_status)
        self.status_timer.start(250)

    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(14)

        header = QVBoxLayout()
        title = QLabel("ROSTOVSKIY KL")
        title.setObjectName("title")
        subtitle = QLabel("Управление нажатием и удержанием кнопок мыши")
        subtitle.setObjectName("muted")
        header.addWidget(title)
        header.addWidget(subtitle)
        layout.addLayout(header)

        mode_box = QGroupBox("Режим работы")
        mode_form = QFormLayout(mode_box)
        self.mode = QComboBox()
        self.mode.addItems(["Автоматические клики", "Удержание кнопки"])
        mode_form.addRow("Режим:", self.mode)
        self.button = QComboBox()
        self.button.addItems(["ЛКМ", "ПКМ", "СКМ"])
        mode_form.addRow("Кнопка мыши:", self.button)
        self.interval = QSpinBox()
        self.interval.setRange(1, 60000)
        self.interval.setValue(100)
        self.interval.setSuffix(" мс")
        mode_form.addRow("Пауза между кликами:", self.interval)
        layout.addWidget(mode_box)

        pos_box = QGroupBox("Положение указателя мыши")
        pos_form = QFormLayout(pos_box)
        self.fixed = QCheckBox("Нажимать в выбранной точке")
        pos_form.addRow(self.fixed)
        coords = QHBoxLayout()
        self.x = QSpinBox(); self.x.setRange(0, 10000); self.x.setValue(500)
        self.y = QSpinBox(); self.y.setRange(0, 10000); self.y.setValue(500)
        coords.addWidget(QLabel("X")); coords.addWidget(self.x)
        coords.addSpacing(10)
        coords.addWidget(QLabel("Y")); coords.addWidget(self.y)
        pos_form.addRow("Координаты:", coords)
        self.capture = QPushButton("Запомнить положение указателя")
        self.capture.clicked.connect(self.capture_position)
        pos_form.addRow(self.capture)
        layout.addWidget(pos_box)

        controls = QHBoxLayout()
        self.start_button = QPushButton("▶  Запустить  (F6)")
        self.start_button.setObjectName("start")
        self.start_button.clicked.connect(self.toggle)
        self.stop_button = QPushButton("■  Стоп")
        self.stop_button.clicked.connect(self.stop)
        controls.addWidget(self.start_button)
        controls.addWidget(self.stop_button)
        layout.addLayout(controls)

        self.status = QLabel("●  Остановлено")
        self.status.setObjectName("status")
        self.status.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status)
        note = QLabel("F6 — начать или остановить работу. В режиме «Удержание кнопки» выбранная кнопка будет оставаться нажатой до остановки.")
        note.setObjectName("muted")
        note.setWordWrap(True)
        layout.addWidget(note)
        layout.addStretch()

    def _apply_style(self):
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #101413; color: #e8f0ec; }
            QLabel#title { color: #8cff4f; font-size: 25px; font-weight: 800; letter-spacing: 2px; }
            QLabel#muted { color: #91a29a; font-size: 12px; }
            QGroupBox { border: 1px solid #34463b; border-radius: 10px; margin-top: 10px; padding: 14px; font-weight: 700; color: #b6ff8c; }
            QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 5px; }
            QComboBox, QSpinBox { background: #1b2420; border: 1px solid #405449; border-radius: 6px; padding: 7px; min-height: 22px; }
            QPushButton { background: #26332c; border: 1px solid #4a6252; border-radius: 8px; padding: 11px; font-weight: 700; }
            QPushButton:hover { border: 1px solid #8cff4f; }
            QPushButton#start { background: #83e83f; color: #10170d; border: none; }
            QPushButton#start:hover { background: #a0ff62; }
            QLabel#status { background: #1b2420; border-radius: 8px; padding: 12px; color: #91a29a; font-weight: 700; }
            QCheckBox { spacing: 8px; }
        """)

    def capture_position(self):
        px, py = self.mouse.position
        self.x.setValue(int(px)); self.y.setValue(int(py))

    def toggle(self):
        if self.active:
            self.stop()
            return
        try:
            mode = "hold" if self.mode.currentText() == "Удержание кнопки" else "click"
            self.engine.start(mode, self.button.currentText(), self.interval.value(),
                              self.fixed.isChecked(), self.x.value(), self.y.value())
            self.active = True
            self.status.setText("●  Работает")
            self.status.setStyleSheet("color: #8cff4f;")
            self.start_button.setText("Ⅱ  Остановить  (F6)")
        except Exception as exc:
            QMessageBox.critical(self, "Не удалось запустить", str(exc))

    def stop(self):
        self.engine.stop()
        self.active = False
        self.status.setText("●  Остановлено")
        self.status.setStyleSheet("color: #91a29a;")
        self.start_button.setText("▶  Запустить  (F6)")

    def refresh_status(self):
        if self.active and not self.engine.running:
            self.stop()

    def closeEvent(self, event):
        self.stop()
        self.hotkey.stop()
        event.accept()
