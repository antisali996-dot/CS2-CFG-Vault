"""
main.py - CS2 CFG Vault 入口

运行本文件启动 CS2 CFG 文件管理器。
"""

import sys
import os

# 确保项目根目录在 sys.path 中（源码模式）
# exe 模式下由 PyInstaller 自动处理路径
if not getattr(sys, "frozen", False):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPalette, QColor, QIcon
from PyQt6.QtWidgets import QApplication

from ui import MainWindow


def apply_dark_theme(app: QApplication):
    """应用全局深色主题配色。"""
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor("#1a1a1e"))
    palette.setColor(QPalette.ColorRole.WindowText, QColor("#e8e8ed"))
    palette.setColor(QPalette.ColorRole.Base, QColor("#202026"))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor("#282830"))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor("#282830"))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor("#e8e8ed"))
    palette.setColor(QPalette.ColorRole.Text, QColor("#e8e8ed"))
    palette.setColor(QPalette.ColorRole.Button, QColor("#282830"))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor("#e8e8ed"))
    palette.setColor(QPalette.ColorRole.BrightText, QColor("#ffffff"))
    palette.setColor(QPalette.ColorRole.Link, QColor("#6c5ce7"))
    palette.setColor(QPalette.ColorRole.Highlight, QColor("#6c5ce7"))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#ffffff"))
    app.setPalette(palette)


def main():
    """程序入口。"""
    # 启用 High DPI 支持
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("CS2 CFG Vault")
    app.setOrganizationName("CS2Tools")

    apply_dark_theme(app)

    window = MainWindow()
    window.show()

    # 设置窗口图标（Windows 标题栏需 show() 之后才生效）
    # 获取图标文件所在目录（frozen 模式用 exe 所在目录）
    if getattr(sys, "frozen", False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    icon_path = os.path.join(base_dir, "app_icon.ico")
    png_path = os.path.join(base_dir, "icon256.png")

    if os.path.exists(icon_path):
        icon = QIcon(icon_path)
        if not icon.isNull():
            app.setWindowIcon(icon)
            window.setWindowIcon(icon)
    elif os.path.exists(png_path):
        icon = QIcon(png_path)
        if not icon.isNull():
            app.setWindowIcon(icon)
            window.setWindowIcon(icon)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
