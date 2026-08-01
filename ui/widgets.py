"""
widgets.py - 自定义 UI 组件

包含 CFG 代码编辑器（行号 + 语法高亮）、卡片组件等。
"""

import os
import re
from datetime import datetime

from PyQt6.QtCore import Qt, QPoint, QRect, QSize, pyqtSignal, QUrl
from PyQt6.QtGui import (
    QColor, QFont, QFontDatabase, QPainter, QPalette, QSyntaxHighlighter,
    QTextCharFormat, QTextOption, QIcon, QAction,
)
from PyQt6.QtWidgets import (
    QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QPlainTextEdit,
    QPushButton, QVBoxLayout, QWidget, QFrame, QSizePolicy,
    QApplication, QMenu, QAbstractItemView,
)


# ── 颜色定义 ────────────────────────────────────────────

class Colors:
    """深色主题颜色常量。"""
    BG_PRIMARY = "#1a1a1e"
    BG_SECONDARY = "#202026"
    BG_TERTIARY = "#282830"
    BG_CARD = "#24242c"
    TEXT_PRIMARY = "#e8e8ed"
    TEXT_SECONDARY = "#9e9ea8"
    TEXT_TERTIARY = "#6b6b78"
    ACCENT = "#6c5ce7"
    ACCENT_HOVER = "#7c6ff0"
    ACCENT_SOFT = "#2d2a4a"
    BORDER = "#2e2e38"
    SUCCESS = "#4ecca3"
    WARNING = "#f9ca24"
    DANGER = "#ff6b6b"
    LINE_NUMBER_BG = "#1e1e24"
    LINE_NUMBER_FG = "#5a5a66"


# ── 语法高亮 ────────────────────────────────────────────

class CfgHighlighter(QSyntaxHighlighter):
    """CS2 CFG 文件语法高亮。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        # _rules: list of (pattern, fmt, group_index)
        # group_index=0 means entire match; >0 means only that capture group
        self._rules = []

        # 注释（// 开头）
        fmt_comment = QTextCharFormat()
        fmt_comment.setForeground(QColor("#6a6a7a"))
        self._rules.append((re.compile(r"//[^\n]*"), fmt_comment, 0))

        # 字符串值（引号内容）
        fmt_string = QTextCharFormat()
        fmt_string.setForeground(QColor("#7ec699"))
        self._rules.append((re.compile(r'"[^"]*"'), fmt_string, 0))

        # 数字
        fmt_number = QTextCharFormat()
        fmt_number.setForeground(QColor("#f8c555"))
        self._rules.append((re.compile(r"\b\d+(\.\d+)?\b"), fmt_number, 0))

        # 常用命令关键词
        fmt_command = QTextCharFormat()
        fmt_command.setForeground(QColor("#c678dd"))
        keywords = [
            "bind", "unbind", "alias", "exec", "echo", "toggle",
            "incrementvar", "multiplayer", "cl_", "sv_", "r_", "net_",
            "hud_", "viewmodel_", "sensitivity", "volume", "crosshair",
            "host_writeconfig", "quit", "disconnect", "connect",
            "say", "voice_", "mute", "unmute",
        ]
        pattern = r"\b(" + "|".join(re.escape(k) for k in keywords) + r")\w*"
        self._rules.append((re.compile(pattern, re.IGNORECASE), fmt_command, 0))

        # 变量引用 ${...}
        fmt_var = QTextCharFormat()
        fmt_var.setForeground(QColor("#e5c07b"))
        self._rules.append((re.compile(r"\$\{[^}]+\}"), fmt_var, 0))

        # bind/unbind 后面的键名高亮 — 只染引号内的键名
        # 匹配 bind "key" 整体，但只给 group 2（键名，不带引号）着色
        fmt_key = QTextCharFormat()
        fmt_key.setForeground(QColor("#56b6c2"))
        self._rules.append((re.compile(r'\b(bind|unbind)\s+"([^"]+)"', re.IGNORECASE), fmt_key, 2))

    def highlightBlock(self, text: str):
        for pattern, fmt, group in self._rules:
            for match in pattern.finditer(text):
                if group > 0 and group <= match.lastindex:
                    start = match.start(group)
                    length = match.end(group) - start
                else:
                    start = match.start()
                    length = match.end() - start
                self.setFormat(start, length, fmt)


# ── 行号区域 ────────────────────────────────────────────

class LineNumberArea(QWidget):
    """代码编辑器行号区域。"""

    def __init__(self, editor):
        super().__init__(editor)
        self._editor = editor

    def sizeHint(self):
        return QSize(self._editor.line_number_width(), 0)

    def paintEvent(self, event):
        self._editor._paint_line_numbers(event)


# ── 代码编辑器 ──────────────────────────────────────────

class CfgEditor(QPlainTextEdit):
    """带行号和语法高亮的 CFG 编辑器。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._line_number_area = LineNumberArea(self)

        # 等宽字体
        font = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
        font.setPointSize(11)
        self.setFont(font)
        self.setTabStopDistance(20)

        # 配色
        self.setStyleSheet(f"""
            QPlainTextEdit {{
                background-color: {Colors.BG_PRIMARY};
                color: {Colors.TEXT_PRIMARY};
                border: 1px solid {Colors.BORDER};
                border-radius: 6px;
                padding: 8px 4px 8px 0;
            }}
        """)

        # 不自动换行
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)

        # 语法高亮
        self._highlighter = CfgHighlighter(self.document())

        # 信号
        self.blockCountChanged.connect(self._update_line_number_width)
        self.updateRequest.connect(self._update_line_number_area)
        self._update_line_number_width()

    def line_number_width(self) -> int:
        """计算行号区域宽度。"""
        digits = len(str(max(1, self.blockCount())))
        return 10 + 8 * digits

    def _update_line_number_width(self):
        self.setViewportMargins(self.line_number_width(), 0, 0, 0)

    def _update_line_number_area(self, rect, dy):
        if dy:
            self._line_number_area.scroll(0, dy)
        else:
            area_rect = QRect(
                rect.x(), rect.y(), self.line_number_width(), rect.height()
            )
            self._line_number_area.update(area_rect)
        if rect.contains(self.viewport().rect()):
            self._update_line_number_width()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self._line_number_area.setGeometry(
            QRect(cr.left(), cr.top(), self.line_number_width(), cr.height())
        )

    def _paint_line_numbers(self, event):
        painter = QPainter(self._line_number_area)
        painter.fillRect(event.rect(), QColor(Colors.LINE_NUMBER_BG))

        block = self.firstVisibleBlock()
        block_num = block.blockNumber()
        top = round(
            self.blockBoundingGeometry(block).translated(self.contentOffset()).top()
        )
        bottom = top + round(self.blockBoundingRect(block).height())

        painter.setPen(QColor(Colors.LINE_NUMBER_FG))
        font = painter.font()
        font.setPointSize(9)
        painter.setFont(font)

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(block_num + 1)
                painter.drawText(
                    0, top, self._line_number_area.width() - 6,
                    font.pixelSize() + 4,
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                    number,
                )
            block = block.next()
            top = bottom
            bottom = top + round(self.blockBoundingRect(block).height())
            block_num += 1

        painter.end()


# ── 带标题的卡片容器 ──────────────────────────────────

class CardWidget(QFrame):
    """圆角卡片容器，带可选标题。"""

    def __init__(self, title: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("CardWidget")
        self.setStyleSheet(f"""
            #CardWidget {{
                background-color: {Colors.BG_CARD};
                border: 1px solid {Colors.BORDER};
                border-radius: 10px;
            }}
        """)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(16, 16, 16, 16)
        self._layout.setSpacing(12)

        if title:
            title_label = QLabel(title)
            title_label.setStyleSheet(f"""
                font-size: 13px;
                font-weight: 600;
                color: {Colors.TEXT_SECONDARY};
                text-transform: uppercase;
                letter-spacing: 0.5px;
                padding: 0;
                margin: 0;
            """)
            self._layout.addWidget(title_label)

    def add_widget(self, widget):
        self._layout.addWidget(widget)

    def add_layout(self, layout):
        self._layout.addLayout(layout)


# ── 分类列表 ────────────────────────────────────────────

class CategoryListWidget(QListWidget):
    """左侧分类列表。"""

    categorySelected = pyqtSignal(int)
    categoryContextMenu = pyqtSignal(int, QPoint)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QListWidget {{
                background-color: transparent;
                border: none;
                outline: none;
                padding: 4px;
            }}
            QListWidget::item {{
                padding: 10px 14px;
                border-radius: 8px;
                color: {Colors.TEXT_PRIMARY};
                font-size: 13px;
                margin: 2px 0;
            }}
            QListWidget::item:selected {{
                background-color: {Colors.ACCENT_SOFT};
                color: {Colors.TEXT_PRIMARY};
            }}
            QListWidget::item:hover:!selected {{
                background-color: {Colors.BG_TERTIARY};
            }}
        """)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._on_context_menu)
        self.itemClicked.connect(self._on_item_clicked)

    def _on_context_menu(self, pos):
        item = self.itemAt(pos)
        if item:
            self.categoryContextMenu.emit(item.data(Qt.ItemDataRole.UserRole), self.mapToGlobal(pos))

    def _on_item_clicked(self, item):
        self.categorySelected.emit(item.data(Qt.ItemDataRole.UserRole))

    def add_category_item(self, cat_id: int, name: str, count: int = 0):
        """添加分类项。"""
        text = f"{name}"
        if count > 0:
            text += f"  ({count})"
        item = QListWidgetItem(text)
        item.setData(Qt.ItemDataRole.UserRole, cat_id)
        self.addItem(item)
        return item

    def update_category_item(self, cat_id: int, name: str, count: int = 0):
        """更新指定分类的文本。"""
        for i in range(self.count()):
            item = self.item(i)
            if item.data(Qt.ItemDataRole.UserRole) == cat_id:
                text = name
                if count > 0:
                    text += f"  ({count})"
                item.setText(text)
                break


# ── 文件列表 ────────────────────────────────────────────

class FileListWidget(QListWidget):
    """中间 CFG 文件列表，支持拖拽文件夹导入。"""

    fileSelected = pyqtSignal(int)
    fileDoubleClicked = pyqtSignal(int)
    fileContextMenu = pyqtSignal(int, QPoint)
    folderDropped = pyqtSignal(list)  # list of folder paths

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QListWidget {{
                background-color: transparent;
                border: none;
                outline: none;
                padding: 4px;
            }}
            QListWidget::item {{
                padding: 8px 14px;
                border-radius: 8px;
                color: {Colors.TEXT_PRIMARY};
                font-size: 13px;
                margin: 1px 0;
                border-bottom: 1px solid {Colors.BORDER};
            }}
            QListWidget::item:last {{
                border-bottom: none;
            }}
            QListWidget::item:selected {{
                background-color: {Colors.ACCENT_SOFT};
                color: {Colors.TEXT_PRIMARY};
            }}
            QListWidget::item:hover:!selected {{
                background-color: {Colors.BG_TERTIARY};
            }}
        """)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._on_context_menu)
        self.itemClicked.connect(self._on_item_clicked)
        self.itemDoubleClicked.connect(self._on_item_double_clicked)

        # 拖拽支持
        self.setDragEnabled(False)
        self.setAcceptDrops(True)
        self.setDropIndicatorShown(True)

    def dragEnterEvent(self, event):
        """拖拽进入事件：检查是否包含文件夹。"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dragMoveEvent(self, event):
        """拖拽移动事件。"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        """放下事件：提取文件夹路径。"""
        folders = []
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if os.path.isdir(path):
                folders.append(path)
        if folders:
            self.folderDropped.emit(folders)
            event.acceptProposedAction()

    def _on_context_menu(self, pos):
        item = self.itemAt(pos)
        if item:
            self.fileContextMenu.emit(item.data(Qt.ItemDataRole.UserRole), self.mapToGlobal(pos))

    def _on_item_clicked(self, item):
        self.fileSelected.emit(item.data(Qt.ItemDataRole.UserRole))

    def _on_item_double_clicked(self, item):
        self.fileDoubleClicked.emit(item.data(Qt.ItemDataRole.UserRole))

    def add_file_item(self, file_id: int, name: str, size_str: str, modified_str: str):
        """添加文件项。"""
        text = f"{name}  |  {size_str}  |  {modified_str}"
        item = QListWidgetItem(text)
        item.setData(Qt.ItemDataRole.UserRole, file_id)
        self.addItem(item)
        return item


# ── 搜索结果显示 ──────────────────────────────────────

class SearchResultItem(QWidget):
    """搜索结果中的单个条目。"""

    clicked = pyqtSignal(int)

    def __init__(self, file_id: int, name: str, category: str, matched_in: str, parent=None):
        super().__init__(parent)
        self.file_id = file_id
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(2)

        name_label = QLabel(name)
        name_label.setStyleSheet(f"font-size: 13px; font-weight: 600; color: {Colors.TEXT_PRIMARY};")
        layout.addWidget(name_label)

        meta_label = QLabel(f"{category}  ·  {'文件名匹配' if matched_in == 'filename' else '内容匹配'}")
        meta_label.setStyleSheet(f"font-size: 11px; color: {Colors.TEXT_TERTIARY};")
        layout.addWidget(meta_label)


# ── 文件信息面板 ──────────────────────────────────────

class FileInfoPanel(QFrame):
    """显示选中文件的信息。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            background-color: {Colors.BG_SECONDARY};
            border: 1px solid {Colors.BORDER};
            border-radius: 8px;
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(6)

        title = QLabel("文件信息")
        title.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {Colors.TEXT_TERTIARY}; letter-spacing: 0.5px;")
        layout.addWidget(title)

        self.name_label = QLabel("未选中")
        self.name_label.setStyleSheet(f"font-size: 13px; color: {Colors.TEXT_PRIMARY};")
        self.name_label.setWordWrap(True)
        layout.addWidget(self.name_label)

        self.size_label = QLabel("")
        self.size_label.setStyleSheet(f"font-size: 12px; color: {Colors.TEXT_SECONDARY};")
        layout.addWidget(self.size_label)

        self.modified_label = QLabel("")
        self.modified_label.setStyleSheet(f"font-size: 12px; color: {Colors.TEXT_SECONDARY};")
        layout.addWidget(self.modified_label)

        self.path_label = QLabel("")
        self.path_label.setStyleSheet(f"font-size: 11px; color: {Colors.TEXT_TERTIARY};")
        self.path_label.setWordWrap(True)
        layout.addWidget(self.path_label)

        layout.addStretch()

    def show_file_info(self, name: str, size_str: str, modified_str: str, file_path: str):
        self.name_label.setText(name)
        self.size_label.setText(f"大小: {size_str}")
        self.modified_label.setText(f"修改: {modified_str}")
        self.path_label.setText(f"路径: {file_path}")

    def clear_info(self):
        self.name_label.setText("未选中文件")
        self.size_label.setText("")
        self.modified_label.setText("")
        self.path_label.setText("")


# ── 现代风格按钮 ──────────────────────────────────────

class StyledButton(QPushButton):
    """统一风格按钮。"""

    def __init__(self, text: str, icon_name: str = "", variant: str = "default", parent=None):
        """
        Args:
            text: 按钮文字
            icon_name: 图标字符（Emoji 或文本）
            variant: default / primary / danger / subtle
        """
        super().__init__(text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        if variant == "primary":
            bg = Colors.ACCENT
            bg_hover = Colors.ACCENT_HOVER
            text_color = "#ffffff"
            border = "none"
        elif variant == "danger":
            bg = "transparent"
            bg_hover = "#3a2020"
            text_color = Colors.DANGER
            border = f"1px solid #3a2020"
        elif variant == "subtle":
            bg = "transparent"
            bg_hover = Colors.BG_TERTIARY
            text_color = Colors.TEXT_SECONDARY
            border = "none"
        else:  # default
            bg = Colors.BG_TERTIARY
            bg_hover = "#32323c"
            text_color = Colors.TEXT_PRIMARY
            border = f"1px solid {Colors.BORDER}"

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg};
                color: {text_color};
                border: {border};
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: {bg_hover};
            }}
            QPushButton:pressed {{
                background-color: {bg};
            }}
            QPushButton:disabled {{
                opacity: 0.4;
                background-color: {Colors.BG_TERTIARY};
                color: {Colors.TEXT_TERTIARY};
            }}
        """)
        self.setMinimumHeight(34)
