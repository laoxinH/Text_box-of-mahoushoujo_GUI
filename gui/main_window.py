#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主窗口模块 - GUI 主界面类
"""

import os
import sys
import random
import threading
import time
from datetime import datetime
from io import BytesIO

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QTextEdit, QPushButton, QFrame, QScrollArea,
    QSplitter, QGroupBox, QCheckBox, QSlider, QProgressBar, QMessageBox,
    QFileDialog, QTabWidget, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QObject
from PyQt6.QtGui import QPixmap, QFont, QIcon

from PIL import Image
import keyboard
import pyperclip

# 导入本地模块
from .config import (
    Config, CHARACTER_CONFIG, TEXT_CONFIGS, CHARACTER_LIST,
    TEXT_BOX_POSITION, USER_DATA_PATH, DEFAULT_WHITELIST, config
)
from .resources import (
    get_resource_path, extract_resources, check_resources_extracted,
    get_resource_info, open_resources_folder, USER_RESOURCES_PATH
)
from .utils import (
    generate_and_save_images, delete_cache,
    copy_png_bytes_to_clipboard, get_window_exe_name,
    try_get_image_from_clipboard, get_cache_info, cut_all_and_get_text
)
from .styles import KAWAII_STYLE, CHARACTER_COLORS, get_character_color
from .widgets import LogSignal, ImageSignal, CharacterNameWidget

# 导入绘制模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from text_fit_draw import draw_text_auto
from image_fit_paste import paste_image_auto


class MahouShoujoGUI(QMainWindow):
    """魔法少女文本框生成器主窗口"""
    
    def __init__(self):
        super().__init__()
        self.current_character = config.default_character
        self.current_expression = None
        self.last_image_bytes = None
        self.is_generating = False
        
        # 自动监听相关
        self.auto_listen_enabled = False
        self.hotkey_registered = False
        self.registered_hotkeys = []
        
        # 信号
        self.log_signal = LogSignal()
        self.log_signal.message.connect(self._append_log)
        self.image_signal = ImageSignal()
        self.image_signal.image_ready.connect(self._update_preview)
        self.image_signal.progress.connect(self._update_progress)
        
        # 设置窗口
        self.setWindowTitle("🎀 魔法少女的魔女裁判 - 文本框生成器 🎀")
        self.setMinimumSize(900, 600)
        self.resize(config.get("window_width", 1200), config.get("window_height", 750))
        
        # 设置窗口图标
        icon_path = get_resource_path("icon.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # 应用样式
        self.setStyleSheet(KAWAII_STYLE)
        
        # 初始化UI
        self._setup_ui()
        
        # 初始化角色
        self._init_character()
        
        # 加载设置
        self._load_settings()
        
        self.log("✨ 欢迎使用魔法少女文本框生成器！", "info")
        self.log(f"📁 图片保存目录: {USER_DATA_PATH}", "info")
    
    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        # 左侧面板
        left_panel = self._create_left_panel()
        
        # 右侧面板
        right_panel = self._create_right_panel()
        
        # 使用分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([450, 750])
        splitter.setHandleWidth(8)
        
        main_layout.addWidget(splitter)
        
        # 状态栏
        self.statusBar().showMessage("准备就绪 ✨")
    
    def _create_left_panel(self) -> QWidget:
        """创建左侧控制面板"""
        panel = QFrame()
        panel.setMinimumWidth(400)
        layout = QVBoxLayout(panel)
        layout.setSpacing(8)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # 标题
        title_label = QLabel("🎀 魔法少女的魔女裁判 🎀")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        subtitle_label = QLabel("✨ 文本框生成器 - 让对话更可爱 ✨")
        subtitle_label.setObjectName("subtitleLabel")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle_label)
        
        # 标签页
        tab_widget = QTabWidget()
        
        # 生成标签页
        generate_tab = self._create_generate_tab()
        generate_scroll = QScrollArea()
        generate_scroll.setWidget(generate_tab)
        generate_scroll.setWidgetResizable(True)
        generate_scroll.setFrameShape(QFrame.Shape.NoFrame)
        tab_widget.addTab(generate_scroll, "🖼️ 生成")
        
        # 设置标签页
        settings_tab = self._create_settings_tab()
        settings_scroll = QScrollArea()
        settings_scroll.setWidget(settings_tab)
        settings_scroll.setWidgetResizable(True)
        settings_scroll.setFrameShape(QFrame.Shape.NoFrame)
        tab_widget.addTab(settings_scroll, "⚙️ 设置")
        
        # 自定义名称标签页
        custom_name_tab = self._create_custom_name_tab()
        custom_name_scroll = QScrollArea()
        custom_name_scroll.setWidget(custom_name_tab)
        custom_name_scroll.setWidgetResizable(True)
        custom_name_scroll.setFrameShape(QFrame.Shape.NoFrame)
        tab_widget.addTab(custom_name_scroll, "✏️ 自定义名称")
        
        layout.addWidget(tab_widget, 1)
        
        # 日志面板
        log_group = QGroupBox("📋 运行日志")
        log_layout = QVBoxLayout(log_group)
        log_layout.setContentsMargins(8, 15, 8, 8)
        
        self.log_output = QTextEdit()
        self.log_output.setObjectName("logOutput")
        self.log_output.setReadOnly(True)
        self.log_output.setMinimumHeight(80)
        self.log_output.setMaximumHeight(120)
        log_layout.addWidget(self.log_output)
        
        clear_log_btn = QPushButton("🗑️ 清除日志")
        clear_log_btn.clicked.connect(self.log_output.clear)
        log_layout.addWidget(clear_log_btn)
        
        layout.addWidget(log_group)
        
        return panel
    
    def _create_generate_tab(self) -> QWidget:
        """创建生成标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # 角色选择
        character_group = QGroupBox("🎭 角色选择")
        character_layout = QVBoxLayout(character_group)
        character_layout.setContentsMargins(10, 20, 10, 10)
        character_layout.setSpacing(8)
        
        self.character_combo = QComboBox()
        for key in CHARACTER_LIST:
            info = CHARACTER_CONFIG.get(key, {})
            name = info.get("name", key)
            emotion_count = info.get("emotion_count", 1)
            self.character_combo.addItem(f"{name} ({emotion_count}个表情)", key)
        self.character_combo.currentIndexChanged.connect(self._on_character_changed)
        character_layout.addWidget(self.character_combo)
        
        # 表情选择
        expression_layout = QHBoxLayout()
        expression_layout.addWidget(QLabel("表情:"))
        
        self.expression_combo = QComboBox()
        self.expression_combo.addItem("🎲 随机", None)
        self.expression_combo.currentIndexChanged.connect(self._on_expression_changed)
        expression_layout.addWidget(self.expression_combo, 1)
        
        character_layout.addLayout(expression_layout)
        layout.addWidget(character_group)
        
        # 文本输入
        text_group = QGroupBox("💬 文本输入")
        text_layout = QVBoxLayout(text_group)
        text_layout.setContentsMargins(10, 20, 10, 10)
        
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText(
            "在这里输入要显示在文本框中的文字...\n"
            "支持 Emoji 😊  中括号文字特殊颜色 [像这样]"
        )
        self.text_input.setMinimumHeight(80)
        self.text_input.textChanged.connect(self._on_text_changed)
        text_layout.addWidget(self.text_input)
        
        self.char_count_label = QLabel("字符数: 0")
        self.char_count_label.setStyleSheet("color: #888; font-size: 11px;")
        text_layout.addWidget(self.char_count_label)
        
        layout.addWidget(text_group)
        
        # 操作按钮
        button_group = QGroupBox("🚀 操作")
        button_layout = QVBoxLayout(button_group)
        button_layout.setContentsMargins(10, 20, 10, 10)
        button_layout.setSpacing(8)
        
        self.generate_btn = QPushButton("✨ 生成预览")
        self.generate_btn.setObjectName("primaryBtn")
        self.generate_btn.clicked.connect(self._on_generate_clicked)
        button_layout.addWidget(self.generate_btn)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setMaximumHeight(15)
        button_layout.addWidget(self.progress_bar)
        
        bottom_btn_layout = QHBoxLayout()
        bottom_btn_layout.setSpacing(8)
        
        self.copy_btn = QPushButton("📋 复制")
        self.copy_btn.clicked.connect(self._on_copy_clicked)
        self.copy_btn.setEnabled(False)
        bottom_btn_layout.addWidget(self.copy_btn)
        
        self.save_btn = QPushButton("💾 保存")
        self.save_btn.clicked.connect(self._on_save_clicked)
        self.save_btn.setEnabled(False)
        bottom_btn_layout.addWidget(self.save_btn)
        
        button_layout.addLayout(bottom_btn_layout)
        layout.addWidget(button_group)
        layout.addStretch()
        
        return tab
    
    def _create_settings_tab(self) -> QWidget:
        """创建设置标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # 自动监听设置
        auto_listen_group = QGroupBox("🎯 自动监听聊天窗口")
        auto_listen_layout = QVBoxLayout(auto_listen_group)
        auto_listen_layout.setContentsMargins(10, 20, 10, 10)
        auto_listen_layout.setSpacing(8)
        
        self.auto_listen_checkbox = QCheckBox("启用自动监听 (Enter键触发)")
        self.auto_listen_checkbox.setToolTip(
            "启用后，在聊天窗口按Enter键会自动:\n"
            "1. 提取输入框文字\n"
            "2. 生成表情包图片\n"
            "3. 粘贴并发送"
        )
        self.auto_listen_checkbox.stateChanged.connect(self._on_auto_listen_changed)
        auto_listen_layout.addWidget(self.auto_listen_checkbox)
        
        self.listen_status_label = QLabel("● 监听状态: 已停止")
        self.listen_status_label.setStyleSheet("color: #999; font-size: 12px;")
        auto_listen_layout.addWidget(self.listen_status_label)
        
        auto_options_layout = QHBoxLayout()
        self.auto_paste_checkbox = QCheckBox("自动粘贴")
        self.auto_paste_checkbox.setChecked(True)
        self.auto_paste_checkbox.stateChanged.connect(self._on_setting_changed)
        auto_options_layout.addWidget(self.auto_paste_checkbox)
        
        self.auto_send_checkbox = QCheckBox("自动发送")
        self.auto_send_checkbox.setChecked(True)
        self.auto_send_checkbox.stateChanged.connect(self._on_setting_changed)
        auto_options_layout.addWidget(self.auto_send_checkbox)
        auto_options_layout.addStretch()
        auto_listen_layout.addLayout(auto_options_layout)
        
        layout.addWidget(auto_listen_group)
        
        # 窗口白名单
        whitelist_group = QGroupBox("🪟 窗口白名单")
        whitelist_layout = QVBoxLayout(whitelist_group)
        whitelist_layout.setContentsMargins(10, 20, 10, 10)
        whitelist_layout.setSpacing(5)
        
        self.whitelist_checkbox = QCheckBox("启用窗口白名单")
        self.whitelist_checkbox.setChecked(True)
        self.whitelist_checkbox.stateChanged.connect(self._on_setting_changed)
        whitelist_layout.addWidget(self.whitelist_checkbox)
        
        whitelist_layout.addWidget(QLabel("白名单程序 (每行一个):"))
        
        self.whitelist_edit = QTextEdit()
        self.whitelist_edit.setPlaceholderText("WeChat.exe\nQQ.exe\nTIM.exe")
        self.whitelist_edit.setPlainText("\n".join(DEFAULT_WHITELIST))
        self.whitelist_edit.setMinimumHeight(50)
        self.whitelist_edit.setMaximumHeight(70)
        self.whitelist_edit.textChanged.connect(self._on_setting_changed)
        whitelist_layout.addWidget(self.whitelist_edit)
        
        layout.addWidget(whitelist_group)
        
        # 快捷键说明
        hotkey_group = QGroupBox("⌨️ 快捷键说明")
        hotkey_layout = QVBoxLayout(hotkey_group)
        hotkey_layout.setContentsMargins(10, 20, 10, 10)
        
        hotkey_info = QLabel(
            "• Ctrl+1~9: 切换角色1-9\n"
            "• Ctrl+Q/E/R/T/Y: 切换角色10-14"
        )
        hotkey_info.setStyleSheet("color: #666; font-size: 11px;")
        hotkey_layout.addWidget(hotkey_info)
        
        layout.addWidget(hotkey_group)
        
        # 资源管理
        resource_group = QGroupBox("📦 资源管理")
        resource_layout = QVBoxLayout(resource_group)
        resource_layout.setContentsMargins(10, 20, 10, 10)
        resource_layout.setSpacing(5)
        
        self.resource_info_label = QLabel()
        self.resource_info_label.setStyleSheet("font-size: 11px; color: #666;")
        self._update_resource_info()
        resource_layout.addWidget(self.resource_info_label)
        
        resource_btn_layout = QHBoxLayout()
        
        open_folder_btn = QPushButton("📂 打开资源目录")
        open_folder_btn.setToolTip("打开用户资源目录，可自定义图片和字体")
        open_folder_btn.clicked.connect(self._on_open_resources_folder)
        resource_btn_layout.addWidget(open_folder_btn)
        
        extract_btn = QPushButton("📥 释放资源")
        extract_btn.setToolTip("将内置资源释放到用户目录")
        extract_btn.clicked.connect(self._on_extract_resources)
        resource_btn_layout.addWidget(extract_btn)
        
        resource_layout.addLayout(resource_btn_layout)
        layout.addWidget(resource_group)
        
        # 缓存管理
        cache_group = QGroupBox("🗂️ 缓存管理")
        cache_layout = QVBoxLayout(cache_group)
        cache_layout.setContentsMargins(10, 20, 10, 10)
        cache_layout.setSpacing(5)
        
        self.cache_info_label = QLabel()
        self.cache_info_label.setStyleSheet("font-size: 11px; color: #666;")
        self._update_cache_info()
        cache_layout.addWidget(self.cache_info_label)
        
        cache_btn_layout = QHBoxLayout()
        
        refresh_cache_btn = QPushButton("🔄 刷新")
        refresh_cache_btn.clicked.connect(self._update_cache_info)
        cache_btn_layout.addWidget(refresh_cache_btn)
        
        clear_cache_btn = QPushButton("🗑️ 清除")
        clear_cache_btn.setObjectName("dangerBtn")
        clear_cache_btn.clicked.connect(self._on_clear_cache)
        cache_btn_layout.addWidget(clear_cache_btn)
        
        cache_layout.addLayout(cache_btn_layout)
        layout.addWidget(cache_group)
        
        # 设置自动保存提示
        auto_save_label = QLabel("💡 设置会自动保存")
        auto_save_label.setStyleSheet("color: #999; font-size: 11px; font-style: italic;")
        auto_save_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(auto_save_label)
        
        layout.addStretch()
        
        return tab
    
    def _create_custom_name_tab(self) -> QWidget:
        """创建自定义名称标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(8)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # 说明
        info_label = QLabel(
            "✨ 在这里可以自定义每个角色的显示名称\n"
            "自定义后的名称会在生成图片时使用"
        )
        info_label.setWordWrap(True)
        info_label.setStyleSheet("color: #666; padding: 10px;")
        layout.addWidget(info_label)
        
        # 角色列表
        for char_id in CHARACTER_LIST:
            widget = CharacterNameWidget(char_id)
            widget.name_changed.connect(self._on_custom_name_changed)
            layout.addWidget(widget)
        
        layout.addStretch()
        
        return tab
    
    def _create_right_panel(self) -> QWidget:
        """创建右侧预览面板"""
        panel = QFrame()
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        preview_title = QLabel("👁️ 预览区域")
        preview_title.setStyleSheet(
            "font-size: 16px; font-weight: bold; color: #FF69B4; padding: 5px;"
        )
        layout.addWidget(preview_title)
        
        self.preview_scroll = QScrollArea()
        self.preview_scroll.setWidgetResizable(True)
        self.preview_scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.preview_label = QLabel(
            "等待生成...\n\n选择角色并输入文本后\n点击「生成预览」按钮"
        )
        self.preview_label.setObjectName("previewLabel")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setMinimumSize(600, 400)
        self.preview_label.setStyleSheet(
            self.preview_label.styleSheet() + "color: #999; font-size: 14px;"
        )
        
        self.preview_scroll.setWidget(self.preview_label)
        layout.addWidget(self.preview_scroll, 1)
        
        self.image_info_label = QLabel("")
        self.image_info_label.setStyleSheet("color: #888; font-size: 11px;")
        self.image_info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.image_info_label)
        
        return panel
    
    # ===================== 初始化和设置 =====================
    
    def _init_character(self):
        """初始化角色信息"""
        try:
            idx = CHARACTER_LIST.index(self.current_character)
        except ValueError:
            idx = 0
        self.character_combo.setCurrentIndex(idx)
        self._update_expression_combo()
    
    def _load_settings(self):
        """加载设置"""
        # 阻止信号触发自动保存
        self._loading_settings = True
        
        self.auto_paste_checkbox.setChecked(config.auto_paste)
        self.auto_send_checkbox.setChecked(config.auto_send)
        self.whitelist_checkbox.setChecked(config.whitelist_enabled)
        self.whitelist_edit.setPlainText("\n".join(config.whitelist))
        
        # 加载自动监听状态（如果上次启用了，则自动开启）
        if config.auto_listen_enabled:
            self.auto_listen_checkbox.setChecked(True)
        
        self._loading_settings = False
    
    def _on_setting_changed(self):
        """设置改变时自动保存（带防抖）"""
        # 如果正在加载设置，不触发保存
        if getattr(self, '_loading_settings', False):
            return
        
        # 使用防抖定时器，避免频繁保存
        if not hasattr(self, '_save_timer'):
            from PyQt6.QtCore import QTimer
            self._save_timer = QTimer()
            self._save_timer.setSingleShot(True)
            self._save_timer.timeout.connect(self._do_auto_save)
        
        # 重置定时器，500ms后保存
        self._save_timer.start(500)
    
    def _do_auto_save(self):
        """执行自动保存"""
        config.auto_paste = self.auto_paste_checkbox.isChecked()
        config.auto_send = self.auto_send_checkbox.isChecked()
        config.whitelist_enabled = self.whitelist_checkbox.isChecked()
        config.whitelist = [
            line.strip() for line in self.whitelist_edit.toPlainText().split('\n')
            if line.strip()
        ]
        config.auto_listen_enabled = self.auto_listen_checkbox.isChecked()
        config.save()
        
        self.statusBar().showMessage("✨ 设置已自动保存", 2000)
    
    def _save_settings(self):
        """保存设置（手动调用或关闭时）"""
        config.auto_paste = self.auto_paste_checkbox.isChecked()
        config.auto_send = self.auto_send_checkbox.isChecked()
        config.whitelist_enabled = self.whitelist_checkbox.isChecked()
        config.whitelist = [
            line.strip() for line in self.whitelist_edit.toPlainText().split('\n')
            if line.strip()
        ]
        config.auto_listen_enabled = self.auto_listen_checkbox.isChecked()
        config.default_character = self.current_character
        config.set("window_width", self.width())
        config.set("window_height", self.height())
        config.save()
    
    def _on_custom_name_changed(self, character_id: str):
        """自定义名称改变时"""
        self.log(f"✏️ {CHARACTER_CONFIG[character_id]['name']} 的名称已更新", "info")
    
    # ===================== 角色和表情 =====================
    
    def _on_character_changed(self, index: int):
        """角色选择改变"""
        key = self.character_combo.itemData(index)
        if key:
            self.current_character = key
            self._update_expression_combo()
            self.log(f"🎭 切换角色: {CHARACTER_CONFIG.get(key, {}).get('name', key)}", "info")
            self._preload_character_images(key)
    
    def _update_expression_combo(self):
        """更新表情下拉框"""
        self.expression_combo.clear()
        self.expression_combo.addItem("🎲 随机", None)
        
        info = CHARACTER_CONFIG.get(self.current_character, {})
        emotion_count = info.get("emotion_count", 1)
        
        for i in range(1, emotion_count + 1):
            self.expression_combo.addItem(f"表情 {i}", i)
    
    def _on_expression_changed(self, index: int):
        """表情选择改变"""
        self.current_expression = self.expression_combo.itemData(index)
    
    def _on_text_changed(self):
        """文本输入改变"""
        text = self.text_input.toPlainText()
        self.char_count_label.setText(f"字符数: {len(text)}")
    
    def _preload_character_images(self, character_name: str):
        """预加载角色图片"""
        def _load():
            try:
                for filename in os.listdir(USER_DATA_PATH):
                    if filename.startswith(character_name):
                        self.log(f"✅ {CHARACTER_CONFIG.get(character_name, {}).get('name', character_name)} 图片已缓存", "info")
                        return
                
                self.log(f"⏳ 正在加载 {CHARACTER_CONFIG.get(character_name, {}).get('name', character_name)} ...", "info")
                self.image_signal.progress.emit(0)
                
                generate_and_save_images(character_name, lambda p: self.image_signal.progress.emit(p))
                
                self.image_signal.progress.emit(100)
                self.log(f"✅ {CHARACTER_CONFIG.get(character_name, {}).get('name', character_name)} 加载完成!", "success")
            except Exception as e:
                self.log(f"❌ 加载失败: {e}", "error")
        
        threading.Thread(target=_load, daemon=True).start()
    
    # ===================== 生成图片 =====================
    
    def _on_generate_clicked(self):
        """生成按钮点击"""
        text = self.text_input.toPlainText().strip()
        
        if not text:
            self.log("⚠️ 请输入文本内容", "warning")
            return
        
        if self.is_generating:
            return
        
        self.is_generating = True
        self.generate_btn.setEnabled(False)
        self.generate_btn.setText("⏳ 生成中...")
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        def _generate():
            try:
                self.image_signal.progress.emit(20)
                
                generate_and_save_images(self.current_character)
                self.image_signal.progress.emit(40)
                
                # 获取随机图片
                emotion_count = CHARACTER_CONFIG[self.current_character]["emotion_count"]
                total_images = 16 * emotion_count
                
                if self.current_expression:
                    img_idx = random.randint(
                        (self.current_expression - 1) * 16 + 1,
                        self.current_expression * 16
                    )
                else:
                    img_idx = random.randint(1, total_images)
                
                filename = f"{self.current_character} ({img_idx}).jpg"
                base_path = os.path.join(USER_DATA_PATH, filename)
                
                self.image_signal.progress.emit(60)
                
                # 获取字体路径
                font_path = get_resource_path(CHARACTER_CONFIG[self.current_character]["font"])
                
                # 获取文字配置（优先使用自定义配置）
                text_config = config.get_text_config(self.current_character)
                
                # 高亮设置
                highlight_args = {}
                if self.current_character == "anan":
                    highlight_args["bracket_color"] = (159, 145, 251)
                
                # emoji 路径
                emoji_dir = get_resource_path("emoji_png")
                
                # 生成图片
                png_bytes = draw_text_auto(
                    image_source=base_path,
                    image_overlay=None,
                    top_left=TEXT_BOX_POSITION["top_left"],
                    bottom_right=TEXT_BOX_POSITION["bottom_right"],
                    text=text,
                    align="left",
                    valign="top",
                    color=(255, 255, 255),
                    max_font_height=145,
                    font_path=font_path,
                    role_name=self.current_character,
                    text_configs_dict={self.current_character: text_config},
                    emoji_image_dir=emoji_dir,
                    **highlight_args
                )
                
                self.image_signal.progress.emit(80)
                
                # 复制到剪贴板
                copy_png_bytes_to_clipboard(png_bytes)
                self.last_image_bytes = png_bytes
                
                self.image_signal.progress.emit(100)
                self.image_signal.image_ready.emit(png_bytes)
                
                self.log("✨ 图片生成成功并已复制到剪贴板!", "success")
                
            except Exception as e:
                self.log(f"❌ 生成失败: {e}", "error")
            finally:
                self.is_generating = False
        
        threading.Thread(target=_generate, daemon=True).start()
    
    def _update_preview(self, png_bytes: bytes):
        """更新预览图片"""
        try:
            image = Image.open(BytesIO(png_bytes))
            
            # 计算缩放
            max_width = self.preview_scroll.width() - 50
            max_height = self.preview_scroll.height() - 50
            
            scale = min(max_width / image.width, max_height / image.height, 1.0)
            new_width = int(image.width * scale)
            new_height = int(image.height * scale)
            
            if scale < 1.0:
                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # 转换为 QPixmap
            buffer = BytesIO()
            image.save(buffer, format='PNG')
            buffer.seek(0)
            
            pixmap = QPixmap()
            pixmap.loadFromData(buffer.getvalue())
            
            self.preview_label.setPixmap(pixmap)
            self.preview_label.setMinimumSize(new_width, new_height)
            
            # 更新图片信息
            orig_image = Image.open(BytesIO(png_bytes))
            self.image_info_label.setText(
                f"尺寸: {orig_image.width}x{orig_image.height}px | "
                f"大小: {len(png_bytes) / 1024:.1f}KB"
            )
            
            self.copy_btn.setEnabled(True)
            self.save_btn.setEnabled(True)
            
        except Exception as e:
            self.log(f"❌ 更新预览失败: {e}", "error")
        finally:
            self.generate_btn.setEnabled(True)
            self.generate_btn.setText("✨ 生成预览")
            self.progress_bar.setVisible(False)
    
    def _update_progress(self, value: int):
        """更新进度条"""
        self.progress_bar.setValue(value)
    
    # ===================== 复制和保存 =====================
    
    def _on_copy_clicked(self):
        """复制按钮点击"""
        if self.last_image_bytes:
            try:
                copy_png_bytes_to_clipboard(self.last_image_bytes)
                self.log("📋 图片已复制到剪贴板", "success")
                self.statusBar().showMessage("✨ 已复制到剪贴板", 3000)
            except Exception as e:
                self.log(f"❌ 复制失败: {e}", "error")
    
    def _on_save_clicked(self):
        """保存按钮点击"""
        if not self.last_image_bytes:
            return
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_name = f"mahou_{self.current_character}_{timestamp}.png"
            
            file_path, _ = QFileDialog.getSaveFileName(
                self, "保存图片", default_name,
                "PNG图片 (*.png);;JPEG图片 (*.jpg)"
            )
            
            if file_path:
                with open(file_path, 'wb') as f:
                    f.write(self.last_image_bytes)
                self.log(f"💾 图片已保存: {file_path}", "success")
                self.statusBar().showMessage(f"✨ 图片已保存到 {file_path}", 3000)
        except Exception as e:
            self.log(f"❌ 保存失败: {e}", "error")
    
    # ===================== 资源管理 =====================
    
    def _update_resource_info(self):
        """更新资源信息"""
        info = get_resource_info()
        resources_path = os.path.join(USER_RESOURCES_PATH, "resources")
        status = "✅ 已释放" if info["is_extracted"] else "⚠️ 未释放"
        
        # 统计用户自定义资源
        custom_count = 0
        for folder_info in info["folders"].values():
            if folder_info["using"] == "user":
                custom_count += 1
        
        self.resource_info_label.setText(
            f"资源目录: {resources_path}\n"
            f"释放状态: {status}\n"
            f"自定义资源: {custom_count} 个文件夹"
            f"修改资源后请清除缓存并重启程序以应用"
        )
    
    def _on_open_resources_folder(self):
        """打开资源文件夹"""
        open_resources_folder()
        self.log("📂 已打开资源目录", "info")
    
    def _on_extract_resources(self):
        """释放资源到用户目录"""
        reply = QMessageBox.question(
            self, "释放资源",
            "将内置资源释放到用户目录后，您可以自由修改图片和字体。\n\n"
            "已存在的文件不会被覆盖。\n"
            "确定要释放资源吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.log("📥 开始释放资源...", "info")
            self.statusBar().showMessage("正在释放资源...", 0)
            
            def do_extract():
                def progress(filename, percent):
                    pass  # 可以后续添加进度显示
                
                success = extract_resources(progress_callback=progress, force=False)
                return success
            
            def on_finished(success):
                if success:
                    self.log("✅ 资源释放完成！", "success")
                    self.statusBar().showMessage("✨ 资源释放完成", 3000)
                else:
                    self.log("❌ 资源释放失败", "error")
                self._update_resource_info()
            
            # 在后台线程执行
            def run():
                success = do_extract()
                # 使用 QTimer 回到主线程
                from PyQt6.QtCore import QTimer
                QTimer.singleShot(0, lambda: on_finished(success))
            
            threading.Thread(target=run, daemon=True).start()
    
    # ===================== 缓存管理 =====================
    
    def _update_cache_info(self):
        """更新缓存信息"""
        info = get_cache_info()
        self.cache_info_label.setText(
            f"缓存位置: {info['path']}\n"
            f"文件数量: {info['file_count']} 个\n"
            f"占用空间: {info['size_mb']:.2f} MB"
        )
    
    def _on_clear_cache(self):
        """清除缓存"""
        reply = QMessageBox.question(
            self, "确认清除",
            "确定要清除所有缓存图片吗？\n清除后下次使用需要重新加载。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                delete_cache()
                self.log("🗑️ 缓存已清除", "success")
                self._update_cache_info()
            except Exception as e:
                self.log(f"❌ 清除失败: {e}", "error")
    
    # ===================== 日志 =====================
    
    def log(self, message: str, level: str = "info"):
        """添加日志"""
        self.log_signal.message.emit(message, level)
    
    def _append_log(self, message: str, level: str):
        """追加日志到输出框"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        colors = {
            "info": "#666",
            "success": "#2E7D32",
            "warning": "#F57C00",
            "error": "#C62828",
        }
        color = colors.get(level, "#666")
        
        html = f'<span style="color: #999;">[{timestamp}]</span> <span style="color: {color};">{message}</span>'
        self.log_output.append(html)
        
        scrollbar = self.log_output.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    # ===================== 自动监听功能 =====================
    
    def _on_auto_listen_changed(self, state):
        """自动监听开关变化"""
        if state == Qt.CheckState.Checked.value:
            self._start_auto_listen()
        else:
            self._stop_auto_listen()
        
        # 触发自动保存
        self._on_setting_changed()
    
    def _start_auto_listen(self):
        """启动自动监听"""
        if self.hotkey_registered:
            return
        
        try:
            keyboard.add_hotkey('enter', self._run_start_in_thread, suppress=True)
            self.registered_hotkeys.append('enter')
            
            for i in range(1, 10):
                hotkey = f'ctrl+{i}'
                keyboard.add_hotkey(hotkey, lambda idx=i: self._switch_character_hotkey(idx))
                self.registered_hotkeys.append(hotkey)
            
            extra_hotkeys = [('ctrl+q', 10), ('ctrl+e', 11), ('ctrl+r', 12), ('ctrl+t', 13), ('ctrl+y', 14)]
            for hotkey, idx in extra_hotkeys:
                keyboard.add_hotkey(hotkey, lambda i=idx: self._switch_character_hotkey(i))
                self.registered_hotkeys.append(hotkey)
            
            self.hotkey_registered = True
            self.auto_listen_enabled = True
            self.listen_status_label.setText("● 监听状态: 运行中")
            self.listen_status_label.setStyleSheet("color: #2E7D32; font-size: 12px; font-weight: bold;")
            self.log("🎯 自动监听已启动 - 在聊天窗口按Enter生成图片", "success")
            self.statusBar().showMessage("🎯 自动监听已启动", 3000)
        except Exception as e:
            self.log(f"❌ 启动监听失败: {e}", "error")
    
    def _run_start_in_thread(self):
        """Enter键处理入口"""
        if not self.auto_listen_enabled:
            keyboard.send('enter')
            return
        
        if self.whitelist_checkbox.isChecked():
            whitelist = [line.strip() for line in self.whitelist_edit.toPlainText().split('\n') if line.strip()]
            current_window = get_window_exe_name()
            if current_window not in whitelist:
                keyboard.send('enter')
                return
        
        text = cut_all_and_get_text()
        
        # 如果返回 None，说明是非文本内容（图片/文件），直接发送 Enter
        if text is None:
            keyboard.send('enter')
            return
        
        threading.Thread(target=lambda: self._do_generate(text), daemon=True).start()
    
    def _do_generate(self, text: str):
        """在后台线程中执行图片生成"""
        try:
            if not text.strip():
                keyboard.call_later(lambda: keyboard.send('enter'))
                return
            
            self.log(f"📝 检测到文本: {text[:30]}{'...' if len(text) > 30 else ''}", "info")
            
            generate_and_save_images(self.current_character)
            
            emotion_count = CHARACTER_CONFIG[self.current_character]["emotion_count"]
            total_images = 16 * emotion_count
            
            if self.current_expression:
                img_idx = random.randint(
                    (self.current_expression - 1) * 16 + 1,
                    self.current_expression * 16
                )
            else:
                img_idx = random.randint(1, total_images)
            
            filename = f"{self.current_character} ({img_idx}).jpg"
            base_path = os.path.join(USER_DATA_PATH, filename)
            
            if not os.path.exists(base_path):
                self.log(f"❌ 图片不存在: {filename}", "error")
                keyboard.call_later(lambda: keyboard.send('enter'))
                return
            
            font_path = get_resource_path(CHARACTER_CONFIG[self.current_character]["font"])
            text_config = config.get_text_config(self.current_character)
            
            highlight_args = {}
            if self.current_character == "anan":
                highlight_args["bracket_color"] = (159, 145, 251)
            
            # emoji 路径
            emoji_dir = get_resource_path("emoji_png")
            
            png_bytes = draw_text_auto(
                image_source=base_path,
                image_overlay=None,
                top_left=TEXT_BOX_POSITION["top_left"],
                bottom_right=TEXT_BOX_POSITION["bottom_right"],
                text=text,
                align="left",
                valign="top",
                color=(255, 255, 255),
                max_font_height=145,
                font_path=font_path,
                role_name=self.current_character,
                text_configs_dict={self.current_character: text_config},
                emoji_image_dir=emoji_dir,
                **highlight_args
            )
            
            self.last_image_bytes = png_bytes
            self.image_signal.image_ready.emit(png_bytes)
            self.log("✨ 图片生成成功!", "success")
            
            self._perform_keyboard_actions(png_bytes)
            
        except Exception as e:
            self.log(f"❌ 自动生成失败: {e}", "error")
            keyboard.call_later(lambda: keyboard.send('enter'))
    
    def _perform_keyboard_actions(self, png_bytes):
        """执行键盘操作"""
        if png_bytes is None:
            return
        
        copy_png_bytes_to_clipboard(png_bytes)
        
        if self.auto_paste_checkbox.isChecked():
            keyboard.call_later(lambda: keyboard.send('ctrl+v'), delay=0.1)
            
            if self.auto_send_checkbox.isChecked():
                keyboard.call_later(lambda: keyboard.send('enter'), delay=0.4)
    
    def _stop_auto_listen(self):
        """停止自动监听"""
        if not self.hotkey_registered:
            return
        
        try:
            for hotkey in self.registered_hotkeys:
                try:
                    keyboard.remove_hotkey(hotkey)
                except:
                    pass
            self.registered_hotkeys.clear()
            
            self.hotkey_registered = False
            self.auto_listen_enabled = False
            self.listen_status_label.setText("● 监听状态: 已停止")
            self.listen_status_label.setStyleSheet("color: #999; font-size: 12px;")
            self.log("⏹️ 自动监听已停止", "info")
            self.statusBar().showMessage("⏹️ 自动监听已停止", 3000)
        except Exception as e:
            self.log(f"❌ 停止监听失败: {e}", "error")
    
    def _switch_character_hotkey(self, index: int):
        """通过热键切换角色"""
        if index < 1 or index > len(CHARACTER_LIST):
            return
        self.character_combo.setCurrentIndex(index - 1)
    
    def closeEvent(self, event):
        """窗口关闭时清理"""
        self._stop_auto_listen()
        self._save_settings()
        event.accept()
