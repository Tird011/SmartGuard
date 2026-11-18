"""SmartGuard-Vision entry point: python main.py"""
import logging
import os
import sys

import torch

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QApplication

from core import config
from ui.main_window import MainWindow
from ui.styles import QSS


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    if sys.platform == "win32":                 # own taskbar button + icon instead of python.exe's
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("SmartGuard.Vision.1")
        except Exception:
            pass
    app = QApplication(sys.argv)
    app.setApplicationName("SmartGuard-Vision")
    icon = os.path.join(config.ASSETS_DIR, "logo.ico" if sys.platform == "win32" else "logo.png")
    if os.path.isfile(icon):
        app.setWindowIcon(QIcon(icon))
    app.setStyleSheet(QSS)
    window = MainWindow()
    window.showMaximized()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
