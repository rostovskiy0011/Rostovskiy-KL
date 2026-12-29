import sys
from PySide6.QtWidgets import QApplication
from rostovskiy_kl.ui import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Rostovskiy KL")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
