"""
main_window.py - 主窗口

程序主界面，三栏布局：
- 左侧：分类列表
- 中间：CFG 文件列表
- 右侧：操作面板
"""

import os
import sys
import shutil
import zipfile
from pathlib import Path
from datetime import datetime

from PyQt6.QtCore import Qt, QSize, QPoint
from PyQt6.QtGui import QAction, QClipboard, QColor
from PyQt6.QtWidgets import (
    QApplication, QHBoxLayout, QVBoxLayout, QWidget, QLabel,
    QPushButton, QFrame, QSplitter, QLineEdit, QMessageBox,
    QInputDialog, QFileDialog, QMenu, QMenuBar, QStatusBar,
    QListWidgetItem, QSizePolicy, QMainWindow,
)

from database import Database
from core import CfgManager, FileManager
from .widgets import (
    Colors, CardWidget, CategoryListWidget, FileListWidget,
    CfgEditor, FileInfoPanel, StyledButton,
)


class MainWindow(QMainWindow):
    """CS2 CFG Vault 主窗口。"""

    def __init__(self):
        super().__init__()
        # 初始化属性
        self.current_category_id = None
        self.current_file_id = None
        self._editing_file_id = None

        self._init_paths()
        self._init_db()
        self._init_ui()
        self._load_categories()
        self._setup_status_bar()

    def _init_paths(self):
        """确定数据目录和数据库路径。"""
        if getattr(sys, "frozen", False):
            base = os.path.dirname(sys.executable)
        else:
            base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        self.config_dir = os.path.join(base, "configs")
        self.db_path = os.path.join(self.config_dir, "cfg_vault.db")
        os.makedirs(self.config_dir, exist_ok=True)

    def _init_db(self):
        """初始化数据库并清理孤立数据。"""
        self.db = Database(self.db_path)
        self.manager = CfgManager(self.db, self.config_dir)
        # 启动时清理数据库中的失效文件记录（物理文件已被删除的）
        self.manager.cleanup_stale_records()

    def _init_ui(self):
        """构建用户界面。"""
        self.setWindowTitle("CS2 CFG Vault")
        self.setMinimumSize(1000, 650)
        self.resize(1200, 750)

        # 整体深色主题
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {Colors.BG_PRIMARY};
            }}
            QWidget {{
                font-family: "Segoe UI", "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
            }}
        """)

        # 菜单栏
        self._create_menu_bar()

        # 中央控件
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 顶部栏
        header = self._create_header()
        main_layout.addWidget(header)

        # 搜索栏
        search_bar = self._create_search_bar()
        main_layout.addWidget(search_bar)

        # 主体三栏布局
        content = QWidget()
        content_layout = QHBoxLayout(content)
        content_layout.setContentsMargins(16, 12, 16, 12)
        content_layout.setSpacing(16)

        # 三栏
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(1)
        splitter.setChildrenCollapsible(False)
        splitter.setStyleSheet(f"""
            QSplitter::handle {{
                background-color: {Colors.BORDER};
                width: 1px;
            }}
        """)

        left_panel = self._create_left_panel()
        center_panel = self._create_center_panel()
        right_panel = self._create_right_panel()

        splitter.addWidget(left_panel)
        splitter.addWidget(center_panel)
        splitter.addWidget(right_panel)

        # 设置三栏比例
        splitter.setSizes([280, 440, 360])

        content_layout.addWidget(splitter)
        main_layout.addWidget(content)

    def _create_menu_bar(self):
        """创建菜单栏。"""
        menubar = self.menuBar()
        menubar.setStyleSheet(f"""
            QMenuBar {{
                background-color: {Colors.BG_SECONDARY};
                color: {Colors.TEXT_SECONDARY};
                border-bottom: 1px solid {Colors.BORDER};
                padding: 2px 8px;
                font-size: 13px;
            }}
            QMenuBar::item:selected {{
                background-color: {Colors.BG_TERTIARY};
                border-radius: 4px;
            }}
            QMenu {{
                background-color: {Colors.BG_SECONDARY};
                color: {Colors.TEXT_PRIMARY};
                border: 1px solid {Colors.BORDER};
                border-radius: 6px;
                padding: 4px;
            }}
            QMenu::item {{
                padding: 6px 24px;
                border-radius: 4px;
            }}
            QMenu::item:selected {{
                background-color: {Colors.ACCENT_SOFT};
            }}
            QMenu::separator {{
                height: 1px;
                background-color: {Colors.BORDER};
                margin: 4px 8px;
            }}
        """)

        file_menu = menubar.addMenu("文件")
        import_zip_action = QAction("导入 ZIP...", self)
        import_zip_action.triggered.connect(self._import_zip)
        file_menu.addAction(import_zip_action)
        file_menu.addSeparator()
        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        edit_menu = menubar.addMenu("编辑")
        new_cat_action = QAction("新建分类", self)
        new_cat_action.triggered.connect(self._add_category)
        edit_menu.addAction(new_cat_action)

        help_menu = menubar.addMenu("帮助")
        about_action = QAction("关于 CS2 CFG Vault", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    # ── 顶部 header ────────────────────────────────────────

    def _get_title_widget(self):
        """获取自定义标题栏 widget (用于 mac/linux 兼容)。"""
        header = QWidget()
        header.setFixedHeight(48)
        header.setStyleSheet(f"""
            background-color: {Colors.BG_SECONDARY};
            border-bottom: 1px solid {Colors.BORDER};
        """)
        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 0, 20, 0)

        title = QLabel("⚙  CS2 CFG Vault")
        title.setStyleSheet("font-size: 16px; font-weight: 700; color: %s; letter-spacing: 0.3px;" % Colors.TEXT_PRIMARY)
        layout.addWidget(title)
        layout.addStretch()

        version_label = QLabel("v1.0")
        version_label.setStyleSheet("font-size: 11px; color: %s;" % Colors.TEXT_TERTIARY)
        layout.addWidget(version_label)

        return header

    def _create_header(self) -> QWidget:
        """创建顶部标题栏。"""
        return self._get_title_widget()

    # ── 搜索栏 ──────────────────────────────────────────

    def _create_search_bar(self) -> QWidget:
        """创建搜索栏。"""
        search_bar = QWidget()
        search_bar.setStyleSheet(f"""
            background-color: {Colors.BG_PRIMARY};
            padding: 4px 0;
        """)
        layout = QHBoxLayout(search_bar)
        layout.setContentsMargins(16, 6, 16, 2)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索 CFG 文件名或内容...")
        self.search_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {Colors.BG_TERTIARY};
                color: {Colors.TEXT_PRIMARY};
                border: 1px solid {Colors.BORDER};
                border-radius: 8px;
                padding: 8px 14px;
                font-size: 13px;
            }}
            QLineEdit:focus {{
                border-color: {Colors.ACCENT};
            }}
            QLineEdit::placeholder {{
                color: {Colors.TEXT_TERTIARY};
            }}
        """)
        self.search_input.setMinimumHeight(36)
        self.search_input.textChanged.connect(self._on_search)
        layout.addWidget(self.search_input)

        clear_btn = QPushButton("✕")
        clear_btn.setFixedSize(32, 32)
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {Colors.TEXT_TERTIARY};
                border: none;
                border-radius: 16px;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: {Colors.BG_TERTIARY};
                color: {Colors.TEXT_PRIMARY};
            }}
        """)
        clear_btn.clicked.connect(lambda: self.search_input.clear())
        layout.addWidget(clear_btn)

        return search_bar

    # ── 左侧面板 ──────────────────────────────────────────

    def _create_left_panel(self) -> QWidget:
        """创建左侧分类面板。"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        # 标题行
        header_row = QHBoxLayout()
        header_row.setContentsMargins(4, 0, 4, 0)
        cat_title = QLabel("配置分类")
        cat_title.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {Colors.TEXT_TERTIARY}; letter-spacing: 1px; text-transform: uppercase;")
        header_row.addWidget(cat_title)
        header_row.addStretch()

        self._cat_count_label = QLabel("")
        self._cat_count_label.setStyleSheet(f"font-size: 11px; color: {Colors.TEXT_TERTIARY};")
        header_row.addWidget(self._cat_count_label)
        layout.addLayout(header_row)

        # 分类列表
        self.category_list = CategoryListWidget()
        self.category_list.categorySelected.connect(self._on_category_selected)
        self.category_list.categoryContextMenu.connect(self._on_category_context_menu)
        layout.addWidget(self.category_list)

        # 新建按钮
        add_btn = StyledButton("+ 新建分类", variant="primary")
        add_btn.clicked.connect(self._add_category)
        layout.addWidget(add_btn)

        return panel

    # ── 中间面板 ──────────────────────────────────────────

    def _create_center_panel(self) -> QWidget:
        """创建中间文件面板。"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        # 文件列表头部
        header_row = QHBoxLayout()
        header_row.setContentsMargins(4, 0, 4, 0)

        self.file_list_title = QLabel("CFG 文件")
        self.file_list_title.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {Colors.TEXT_TERTIARY}; letter-spacing: 1px; text-transform: uppercase;")
        header_row.addWidget(self.file_list_title)
        header_row.addStretch()

        self.file_count_label = QLabel("")
        self.file_count_label.setStyleSheet(f"font-size: 11px; color: {Colors.TEXT_TERTIARY};")
        header_row.addWidget(self.file_count_label)
        layout.addLayout(header_row)

        # 文件列表
        self.file_list = FileListWidget()
        self.file_list.fileSelected.connect(self._on_file_selected)
        self.file_list.fileDoubleClicked.connect(self._on_file_double_clicked)
        self.file_list.fileContextMenu.connect(self._on_file_context_menu)
        self.file_list.folderDropped.connect(self._on_folder_dropped)
        layout.addWidget(self.file_list)

        # 操作按钮行
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)

        import_btn = StyledButton("📥 导入 CFG", variant="default")
        import_btn.clicked.connect(self._import_cfg)
        import_btn.setMinimumHeight(34)
        btn_layout.addWidget(import_btn)

        self.import_zip_btn = StyledButton("📦 导入 ZIP", variant="subtle")
        self.import_zip_btn.clicked.connect(self._import_zip)
        self.import_zip_btn.setMinimumHeight(34)
        btn_layout.addWidget(self.import_zip_btn)

        layout.addLayout(btn_layout)

        return panel

    # ── 右侧面板 ──────────────────────────────────────────

    def _create_right_panel(self) -> QWidget:
        """创建右侧操作面板。"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # 文件信息面板
        self.file_info_panel = FileInfoPanel()
        layout.addWidget(self.file_info_panel)

        # 操作按钮
        actions_card = CardWidget("操作")
        self.action_widget = actions_card

        self.copy_btn = StyledButton("📋 复制文件", variant="primary")
        self.copy_btn.clicked.connect(self._copy_file)
        self.copy_btn.setEnabled(False)
        actions_card.add_widget(self.copy_btn)

        self.edit_btn = StyledButton("✏️  编辑文件", variant="default")
        self.edit_btn.clicked.connect(self._edit_file)
        self.edit_btn.setEnabled(False)
        actions_card.add_widget(self.edit_btn)

        # 操作按钮之间的间距
        actions_card._layout.addSpacing(4)

        self.copy_all_btn = StyledButton("📋 复制整个分类", variant="subtle")
        self.copy_all_btn.clicked.connect(self._copy_category)
        self.copy_all_btn.setEnabled(False)
        actions_card.add_widget(self.copy_all_btn)

        self.export_btn = StyledButton("📦 导出 ZIP", variant="subtle")
        self.export_btn.clicked.connect(self._export_zip)
        self.export_btn.setEnabled(False)
        actions_card.add_widget(self.export_btn)

        self.open_folder_btn = StyledButton("📁 打开文件夹", variant="subtle")
        self.open_folder_btn.clicked.connect(self._open_folder)
        self.open_folder_btn.setEnabled(False)
        actions_card.add_widget(self.open_folder_btn)

        self.delete_file_btn = StyledButton("🗑  删除文件", variant="danger")
        self.delete_file_btn.clicked.connect(self._delete_file)
        self.delete_file_btn.setEnabled(False)
        actions_card.add_widget(self.delete_file_btn)

        layout.addWidget(actions_card)

        # ── 编辑器卡片 ──
        self.editor_card = CardWidget("编辑器")
        self.editor = CfgEditor()
        self.editor.setVisible(False)
        self.editor.setMinimumHeight(180)
        self.editor_card.add_widget(self.editor)

        editor_btn_layout = QHBoxLayout()
        editor_btn_layout.setSpacing(8)

        self.save_btn = StyledButton("💾 保存", variant="primary")
        self.save_btn.clicked.connect(self._save_edit)
        self.save_btn.setVisible(False)
        editor_btn_layout.addWidget(self.save_btn)

        self.cancel_btn = StyledButton("取消", variant="subtle")
        self.cancel_btn.clicked.connect(self._cancel_edit)
        self.cancel_btn.setVisible(False)
        editor_btn_layout.addWidget(self.cancel_btn)

        editor_btn_layout.addStretch()
        self.editor_card.add_layout(editor_btn_layout)

        layout.addWidget(self.editor_card)
        layout.addStretch()

        return panel

    def _setup_status_bar(self):
        """创建状态栏。"""
        self.status_bar = QStatusBar()
        self.status_bar.setStyleSheet(f"""
            QStatusBar {{
                background-color: {Colors.BG_SECONDARY};
                color: {Colors.TEXT_TERTIARY};
                border-top: 1px solid {Colors.BORDER};
                font-size: 12px;
                padding: 2px 12px;
            }}
        """)
        self.setStatusBar(self.status_bar)

    def _status(self, message: str, timeout: int = 3000):
        """显示状态信息。"""
        self.status_bar.showMessage(message, timeout)

    # ── 数据加载 ──────────────────────────────────────────

    def _load_categories(self):
        """加载分类列表。"""
        self.category_list.clear()
        categories = self.manager.get_all_categories()

        if not categories:
            defaults = [
                ("主号", "主力账号配置"),
                ("小号1", "小号配置"),
                ("小号2", "备用小号"),
                ("训练", "练习和训练配置"),
                ("测试", "实验性配置"),
            ]
            for name, note in defaults:
                try:
                    self.manager.create_category(name, note)
                except ValueError:
                    pass
            categories = self.manager.get_all_categories()

        for cat in categories:
            files = self.manager.get_files_by_category(cat["id"])
            self.category_list.add_category_item(cat["id"], cat["name"], len(files))

        self._cat_count_label.setText(str(len(categories)))

        if self.category_list.count() > 0:
            self.category_list.setCurrentRow(0)
            first_item = self.category_list.item(0)
            if first_item:
                first_cat_id = first_item.data(Qt.ItemDataRole.UserRole)
                self._on_category_selected(first_cat_id)

    def _load_files(self, category_id: int):
        """加载某个分类下的文件列表。"""
        self.file_list.clear()
        self.current_category_id = category_id
        self.current_file_id = None
        files = self.manager.get_files_by_category(category_id)

        for f in files:
            size_str = FileManager.get_file_size_str(f["file_size"])
            try:
                mtime = datetime.fromisoformat(f["updated_at"])
                modified_str = mtime.strftime("%Y-%m-%d %H:%M")
            except (ValueError, TypeError):
                modified_str = f["updated_at"]
            self.file_list.add_file_item(f["id"], f["name"], size_str, modified_str)

        cat = self.manager.get_category(category_id)
        if cat:
            self.file_list_title.setText(f"CFG 文件 · {cat['name']}")

        self.file_count_label.setText(str(len(files)) if files else "空")
        self._update_right_panel(None)
        self._update_category_count(category_id)

    def _update_category_count(self, category_id: int):
        """更新分类列表中的文件计数。"""
        files = self.manager.get_files_by_category(category_id)
        cat = self.manager.get_category(category_id)
        if cat:
            self.category_list.update_category_item(category_id, cat["name"], len(files))

    def _update_right_panel(self, file_info: dict | None):
        """更新右侧面板状态。"""
        if file_info:
            size_str = FileManager.get_file_size_str(file_info["file_size"])
            try:
                mtime = datetime.fromisoformat(file_info["updated_at"])
                modified_str = mtime.strftime("%Y-%m-%d %H:%M:%S")
            except (ValueError, TypeError):
                modified_str = file_info["updated_at"]
            self.file_info_panel.show_file_info(
                file_info["name"], size_str, modified_str, file_info["file_path"]
            )
            self.copy_btn.setEnabled(True)
            self.edit_btn.setEnabled(True)
            self.delete_file_btn.setEnabled(True)
            self.open_folder_btn.setEnabled(True)
            self.copy_all_btn.setEnabled(True)
            self.export_btn.setEnabled(True)
        else:
            self.file_info_panel.clear_info()
            self.copy_btn.setEnabled(False)
            self.edit_btn.setEnabled(False)
            self.delete_file_btn.setEnabled(False)
            self.open_folder_btn.setEnabled(False)
            if self.current_category_id:
                self.copy_all_btn.setEnabled(True)
                self.export_btn.setEnabled(True)
            else:
                self.copy_all_btn.setEnabled(False)
                self.export_btn.setEnabled(False)

    # ── 分类操作 ──────────────────────────────────────────

    def _on_category_selected(self, category_id: int):
        """分类选择事件。"""
        self._cancel_edit()
        self._load_files(category_id)
        self.copy_all_btn.setEnabled(True)
        self.export_btn.setEnabled(True)

    def _on_category_context_menu(self, category_id: int, global_pos: QPoint):
        """分类右键菜单。"""
        from PyQt6.QtGui import QAction as QAct

        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background-color: {Colors.BG_SECONDARY};
                color: {Colors.TEXT_PRIMARY};
                border: 1px solid {Colors.BORDER};
                border-radius: 6px;
                padding: 4px;
            }}
            QMenu::item {{
                padding: 6px 24px;
                border-radius: 4px;
            }}
            QMenu::item:selected {{
                background-color: {Colors.ACCENT_SOFT};
            }}
        """)

        rename_act = QAct("重命名", self)
        rename_act.triggered.connect(lambda: self._rename_category(category_id))

        note_act = QAct("编辑备注", self)
        note_act.triggered.connect(lambda: self._edit_category_note(category_id))

        export_act = QAct("导出 ZIP", self)
        export_act.triggered.connect(lambda: self._export_category(category_id))

        menu.addAction(rename_act)
        menu.addAction(note_act)
        menu.addAction(export_act)
        menu.addSeparator()

        delete_act = QAct("删除分类", self)
        delete_act.triggered.connect(lambda: self._delete_category(category_id))
        menu.addAction(delete_act)

        menu.exec(global_pos)

    def _add_category(self):
        """添加新分类。"""
        name, ok = QInputDialog.getText(self, "新建分类", "分类名称：")
        if ok and name.strip():
            name = name.strip()
            try:
                self.manager.create_category(name)
                self._load_categories()
                self._status(f"已创建分类: {name}")
            except ValueError as e:
                QMessageBox.warning(self, "提示", str(e))

    def _rename_category(self, category_id: int):
        """重命名分类。"""
        cat = self.manager.get_category(category_id)
        if not cat:
            return
        name, ok = QInputDialog.getText(self, "重命名分类", "新名称：", text=cat["name"])
        if ok and name.strip():
            name = name.strip()
            try:
                self.manager.rename_category(category_id, name)
                self._load_categories()
                self._status(f"已重命名为: {name}")
            except (OSError, ValueError) as e:
                QMessageBox.warning(self, "错误", str(e))

    def _edit_category_note(self, category_id: int):
        """编辑分类备注。"""
        cat = self.manager.get_category(category_id)
        if not cat:
            return
        note, ok = QInputDialog.getText(
            self, "编辑备注", "备注：", text=cat.get("note", "")
        )
        if ok:
            self.manager.update_category_note(category_id, note)
            self._status("备注已更新")

    def _delete_category(self, category_id: int):
        """删除分类。"""
        cat = self.manager.get_category(category_id)
        if not cat:
            return
        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除分类「{cat['name']}」吗？\n该分类下的所有 CFG 文件将被永久删除。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.manager.delete_category(category_id)
            self._load_categories()
            self._status(f"已删除分类: {cat['name']}")

    # ── 文件操作 ──────────────────────────────────────────

    def _on_file_selected(self, file_id: int):
        """文件选中事件。"""
        self.current_file_id = file_id
        file_info = self.manager.get_cfg_file(file_id)
        self._update_right_panel(file_info)

    def _on_file_double_clicked(self, file_id: int):
        """文件双击事件。"""
        self.current_file_id = file_id
        file_info = self.manager.get_cfg_file(file_id)
        self._update_right_panel(file_info)
        self._edit_file()

    def _on_file_context_menu(self, file_id: int, global_pos: QPoint):
        """文件右键菜单。"""
        from PyQt6.QtGui import QAction as QAct

        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background-color: {Colors.BG_SECONDARY};
                color: {Colors.TEXT_PRIMARY};
                border: 1px solid {Colors.BORDER};
                border-radius: 6px;
                padding: 4px;
            }}
            QMenu::item {{
                padding: 6px 24px;
                border-radius: 4px;
            }}
            QMenu::item:selected {{
                background-color: {Colors.ACCENT_SOFT};
            }}
        """)

        copy_act = QAct("复制文件内容", self)
        copy_act.triggered.connect(lambda: self._copy_file_by_id(file_id))
        edit_act = QAct("编辑", self)
        edit_act.triggered.connect(lambda: self._edit_file_by_id(file_id))
        rename_act = QAct("重命名", self)
        rename_act.triggered.connect(lambda: self._rename_file(file_id))
        open_act = QAct("打开所在文件夹", self)
        open_act.triggered.connect(lambda: self._open_folder_by_id(file_id))

        menu.addAction(copy_act)
        menu.addAction(edit_act)
        menu.addAction(rename_act)
        menu.addAction(open_act)
        menu.addSeparator()

        delete_act = QAct("删除", self)
        delete_act.triggered.connect(lambda: self._delete_file_by_id(file_id))
        menu.addAction(delete_act)

        menu.exec(global_pos)

    def _on_folder_dropped(self, folders: list):
        """拖拽文件夹导入：打包成 ZIP 存入仓库分类，并注册到数据库。"""
        if not self.current_category_id:
            QMessageBox.information(self, "提示", "请先选择一个目标分类。")
            return

        total = 0
        for folder in folders:
            try:
                file_info = self.manager.import_folder_as_zip(self.current_category_id, folder)
                total += 1
                self._status(f"已导入: {file_info['name']}  ({FileManager.get_file_size_str(file_info['file_size'])})")
            except (ValueError, FileNotFoundError) as e:
                QMessageBox.warning(self, "导入失败", str(e))

        self._load_files(self.current_category_id)

    def _import_cfg(self):
        """导入 CFG 文件。"""
        if not self.current_category_id:
            QMessageBox.information(self, "提示", "请先选择一个配置分类。")
            return

        files, _ = QFileDialog.getOpenFileNames(
            self, "选择 CFG 文件", "", "CFG 文件 (*.cfg);;所有文件 (*)"
        )
        if not files:
            return

        try:
            imported = self.manager.import_cfg_files(self.current_category_id, files)
            self._load_files(self.current_category_id)
            self._status(f"成功导入 {len(imported)} 个文件")
        except Exception as e:
            QMessageBox.critical(self, "导入失败", str(e))

    def _delete_file(self):
        """删除选中的文件。"""
        if self.current_file_id:
            self._delete_file_by_id(self.current_file_id)

    def _delete_file_by_id(self, file_id: int):
        """按 ID 删除文件。"""
        file_info = self.manager.get_cfg_file(file_id)
        if not file_info:
            return

        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除「{file_info['name']}」吗？\n此操作不可恢复。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.manager.delete_cfg_file(file_id)
            if self.current_category_id:
                self._load_files(self.current_category_id)
            self._status(f"已删除: {file_info['name']}")

    def _rename_file(self, file_id: int):
        """重命名文件。"""
        file_info = self.manager.get_cfg_file(file_id)
        if not file_info:
            return
        name, ok = QInputDialog.getText(self, "重命名文件", "新名称：", text=file_info["name"])
        if ok and name.strip():
            name = name.strip()
            try:
                self.manager.rename_cfg_file(file_id, name)
                if self.current_category_id:
                    self._load_files(self.current_category_id)
                self._status(f"已重命名为: {name}")
            except OSError as e:
                QMessageBox.warning(self, "错误", str(e))

    def _copy_file(self):
        """复制选中的文件内容到剪贴板。"""
        if self.current_file_id:
            self._copy_file_by_id(self.current_file_id)

    def _copy_file_by_id(self, file_id: int):
        """复制文件内容到剪贴板。"""
        content = self.manager.copy_cfg_to_clipboard(file_id)
        if content is not None:
            QApplication.clipboard().setText(content)
            file_info = self.manager.get_cfg_file(file_id)
            name = file_info["name"] if file_info else "文件"
            self._status(f"已复制「{name}」内容到剪贴板")
        else:
            QMessageBox.warning(self, "错误", "无法读取文件内容。")

    def _copy_category(self):
        """复制整个分类的所有文件内容。"""
        if not self.current_category_id:
            return

        files = self.manager.get_files_by_category(self.current_category_id)
        if not files:
            QMessageBox.information(self, "提示", "该分类下没有文件。")
            return

        lines = []
        for f in files:
            content = self.manager.read_cfg_content(f["id"])
            if content:
                lines.append(f"// === {f['name']} ===\n")
                lines.append(content)
                lines.append("\n\n")

        if lines:
            QApplication.clipboard().setText("".join(lines))
            self._status(f"已复制整个分类 ({len(files)} 个文件) 到剪贴板")

    def _edit_file(self):
        """打开编辑器编辑当前选中的文件。"""
        if not self.current_file_id:
            return
        self._edit_file_by_id(self.current_file_id)

    def _edit_file_by_id(self, file_id: int):
        """打开编辑器编辑指定文件。"""
        content = self.manager.read_cfg_content(file_id)
        if content is None:
            QMessageBox.warning(self, "错误", "无法读取文件内容。")
            return

        self.editor.setPlainText(content)
        self.editor.setVisible(True)
        self.save_btn.setVisible(True)
        self.cancel_btn.setVisible(True)
        self._editing_file_id = file_id

        file_info = self.manager.get_cfg_file(file_id)
        if file_info:
            self._status(f"正在编辑: {file_info['name']}")

    def _save_edit(self):
        """保存编辑器内容。"""
        if not self._editing_file_id:
            return

        content = self.editor.toPlainText()
        success = self.manager.save_cfg_content(self._editing_file_id, content)
        if success:
            file_info = self.manager.get_cfg_file(self._editing_file_id)
            self._status(f"文件已保存: {file_info['name'] if file_info else ''}")
            self._cancel_edit()
            if self.current_category_id:
                self._load_files(self.current_category_id)
        else:
            QMessageBox.warning(self, "错误", "保存文件失败。")

    def _cancel_edit(self):
        """取消编辑。"""
        self.editor.clear()
        self.editor.setVisible(False)
        self.save_btn.setVisible(False)
        self.cancel_btn.setVisible(False)
        self._editing_file_id = None

    def _open_folder(self):
        """打开选中文件所在文件夹。"""
        if self.current_file_id:
            self._open_folder_by_id(self.current_file_id)

    def _open_folder_by_id(self, file_id: int):
        """打开文件所在文件夹。"""
        file_info = self.manager.get_cfg_file(file_id)
        if file_info:
            FileManager.open_in_explorer(file_info["file_path"])

    def _export_zip(self):
        """导出当前分类为 ZIP。"""
        if self.current_category_id:
            self._export_category(self.current_category_id)

    def _export_category(self, category_id: int):
        """导出指定分类为 ZIP。"""
        cat = self.manager.get_category(category_id)
        if not cat:
            return

        default_name = f"{cat['name']}.zip"
        zip_path, _ = QFileDialog.getSaveFileName(
            self, "导出分类", default_name, "ZIP 文件 (*.zip)"
        )
        if not zip_path:
            return

        success = self.manager.export_category_to_zip(category_id, zip_path)
        if success:
            self._status(f"已导出到: {zip_path}")
        else:
            QMessageBox.warning(self, "错误", "导出失败。")

    def _import_zip(self):
        """从 ZIP 导入分类。"""
        zip_path, _ = QFileDialog.getOpenFileName(
            self, "导入分类 ZIP", "", "ZIP 文件 (*.zip)"
        )
        if not zip_path:
            return

        try:
            cat = self.manager.import_category_from_zip(zip_path)
            self._load_categories()
            self._status(f"已导入分类: {cat['name']}")
        except (FileNotFoundError, ValueError) as e:
            QMessageBox.warning(self, "导入失败", str(e))

    # ── 搜索 ──────────────────────────────────────────────

    def _on_search(self, text: str):
        """搜索输入事件。"""
        if not text.strip():
            if self.current_category_id:
                self._load_files(self.current_category_id)
            return

        results = self.manager.search(text.strip())
        self._display_search_results(results)

    def _display_search_results(self, results: list):
        """显示搜索结果。"""
        self.file_list.clear()
        self.file_list_title.setText("搜索结果")

        if not results:
            empty_item = QListWidgetItem("未找到匹配的文件")
            empty_item.setFlags(Qt.ItemFlag.NoItemFlags)
            empty_item.setForeground(QColor(Colors.TEXT_TERTIARY))
            self.file_list.addItem(empty_item)
            self.file_count_label.setText("0")
            return

        self.file_count_label.setText(str(len(results)))

        for r in results:
            matched_tag = "📄" if r["matched_in"] == "filename" else "🔍"
            label = f"{r['name']}  ({r['category_name']})  ·  {matched_tag} {'文件名' if r['matched_in'] == 'filename' else '内容'}"

            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, r["id"])
            item.setForeground(QColor(Colors.TEXT_PRIMARY))
            self.file_list.addItem(item)

    # ── 其他 ──────────────────────────────────────────────

    def _show_about(self):
        """显示关于对话框。"""
        QMessageBox.about(
            self,
            "关于 CS2 CFG Vault",
            "CS2 CFG Vault v1.0\n\n"
            "一个用于管理多个 CS2 账号 CFG 配置文件的桌面工具。\n\n"
            "技术栈: Python 3 + PyQt6 + SQLite",
        )

    def closeEvent(self, event):
        """关闭事件。"""
        self._cancel_edit()
        self.db.close()
        event.accept()
