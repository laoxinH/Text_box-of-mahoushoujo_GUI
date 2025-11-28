#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自定义控件模块 - 包含信号类和可复用的自定义控件
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFrame, QSpinBox, QScrollArea, QGroupBox,
    QColorDialog, QSizePolicy, QDialog, QDialogButtonBox,
    QGridLayout, QComboBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QObject, QSize
from PyQt6.QtGui import QPixmap, QImage, QFont, QColor, QPainter, QPen, QBrush

from typing import List, Dict, Optional, Tuple
from PIL import Image, ImageDraw, ImageFont
import io
import os
import sys

from .config import CHARACTER_CONFIG, TEXT_CONFIGS, config
from .resources import get_resource_path
from .styles import rgb_to_hex, hex_to_rgb


# ===================== 信号类 =====================

class LogSignal(QObject):
    """日志信号，用于跨线程日志输出"""
    message = pyqtSignal(str, str)  # message, level


class ImageSignal(QObject):
    """图片信号，用于跨线程更新预览"""
    image_ready = pyqtSignal(bytes)
    progress = pyqtSignal(int)


class HotkeySignal(QObject):
    """热键信号，用于跨线程通知"""
    triggered = pyqtSignal(str)


# ===================== 名称文字配置编辑器 =====================

class NameTextConfigItem(QFrame):
    """单个文字配置项控件"""
    
    changed = pyqtSignal()  # 配置改变信号
    
    def __init__(self, index: int, config_data: Optional[Dict] = None, parent=None):
        super().__init__(parent)
        self.index = index
        self._setup_ui()
        
        if config_data:
            self.set_config(config_data)
    
    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(8)
        
        # 索引标签
        index_label = QLabel(f"#{self.index + 1}")
        index_label.setFixedWidth(25)
        index_label.setStyleSheet("color: #FF69B4; font-weight: bold;")
        layout.addWidget(index_label)
        
        # 文字输入
        self.text_edit = QLineEdit()
        self.text_edit.setPlaceholderText("文字")
        self.text_edit.setMaxLength(4)
        self.text_edit.setFixedWidth(60)
        self.text_edit.textChanged.connect(self._on_changed)
        layout.addWidget(self.text_edit)
        
        # X 坐标
        layout.addWidget(QLabel("X:"))
        self.x_spin = QSpinBox()
        self.x_spin.setRange(0, 2500)
        self.x_spin.setValue(759)
        self.x_spin.setFixedWidth(70)
        self.x_spin.valueChanged.connect(self._on_changed)
        layout.addWidget(self.x_spin)
        
        # Y 坐标
        layout.addWidget(QLabel("Y:"))
        self.y_spin = QSpinBox()
        self.y_spin.setRange(0, 500)
        self.y_spin.setValue(73)
        self.y_spin.setFixedWidth(70)
        self.y_spin.valueChanged.connect(self._on_changed)
        layout.addWidget(self.y_spin)
        
        # 字号
        layout.addWidget(QLabel("大小:"))
        self.size_spin = QSpinBox()
        self.size_spin.setRange(1, 300)
        self.size_spin.setValue(150)
        self.size_spin.setFixedWidth(60)
        self.size_spin.valueChanged.connect(self._on_changed)
        layout.addWidget(self.size_spin)
        
        # 颜色按钮
        self.color_btn = QPushButton()
        self.color_btn.setObjectName("colorBtn")
        self.color_btn.setFixedSize(30, 30)
        self.color_btn.clicked.connect(self._pick_color)
        self._color = (255, 255, 255)
        self._update_color_btn()
        layout.addWidget(self.color_btn)
        
        layout.addStretch()
    
    def _on_changed(self):
        self.changed.emit()
    
    def _pick_color(self):
        color = QColorDialog.getColor(
            QColor(*self._color),
            self,
            "选择文字颜色"
        )
        if color.isValid():
            self._color = (color.red(), color.green(), color.blue())
            self._update_color_btn()
            self.changed.emit()
    
    def _update_color_btn(self):
        self.color_btn.setStyleSheet(
            f"background-color: {rgb_to_hex(self._color)}; "
            f"border: 2px solid #FFB6C1; border-radius: 8px;"
        )
    
    def get_config(self) -> Dict:
        """获取当前配置"""
        return {
            "text": self.text_edit.text(),
            "position": (self.x_spin.value(), self.y_spin.value()),
            "font_color": self._color,
            "font_size": self.size_spin.value()
        }
    
    def set_config(self, config_data: Dict):
        """设置配置"""
        self.text_edit.setText(config_data.get("text", ""))
        pos = config_data.get("position", (759, 73))
        self.x_spin.setValue(pos[0])
        self.y_spin.setValue(pos[1])
        self._color = config_data.get("font_color", (255, 255, 255))
        self._update_color_btn()
        self.size_spin.setValue(config_data.get("font_size", 150))


class NamePreviewWidget(QLabel):
    """名称预览控件 - 显示角色名称的预览效果"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(120)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("""
            background-color: #2a2a2a;
            border: 2px solid #FFB6C1;
            border-radius: 10px;
        """)
        self._configs: List[Dict] = []
        self._font_path: Optional[str] = None
    
    def set_font_path(self, font_path: str):
        """设置字体路径"""
        self._font_path = font_path
    
    def update_preview(self, configs: List[Dict]):
        """更新预览"""
        self._configs = configs
        self._render()
    
    def _render(self):
        """渲染预览图"""
        # 创建预览图 (缩小比例)
        scale = 0.15
        width = int(700 * scale)
        height = int(280 * scale)
        
        img = Image.new('RGBA', (int(700), int(280)), (42, 42, 42, 255))
        draw = ImageDraw.Draw(img)
        
        # 获取字体
        font_path = self._font_path or get_resource_path("font3.ttf")
        
        for cfg in self._configs:
            text = cfg.get("text", "")
            if not text:
                continue
            
            pos = cfg.get("position", (0, 0))
            color = cfg.get("font_color", (255, 255, 255))
            # 确保颜色是元组
            if isinstance(color, list):
                color = tuple(color)
            size = cfg.get("font_size", 100)
            
            # 调整位置 (相对于预览区域)
            x = pos[0] - 700
            y = pos[1] - 50
            
            try:
                font = ImageFont.truetype(font_path, size)
            except:
                font = ImageFont.load_default()
            
            draw.text((x, y), text, fill=color, font=font)
        
        # 缩放并转换为 QPixmap
        img = img.resize((width, height), Image.Resampling.LANCZOS)
        
        # 转换为 QPixmap
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        pixmap = QPixmap()
        pixmap.loadFromData(buffer.getvalue())
        self.setPixmap(pixmap)


class CustomNameEditor(QDialog):
    """自定义角色名称编辑器对话框"""
    
    def __init__(self, character_id: str, parent=None):
        super().__init__(parent)
        self.character_id = character_id
        self.character_name = CHARACTER_CONFIG.get(character_id, {}).get("name", character_id)
        
        self.setWindowTitle(f"自定义名称 - {self.character_name}")
        self.setMinimumSize(700, 500)
        self.setModal(True)
        
        self._setup_ui()
        self._load_config()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # 说明
        info_label = QLabel(
            f"✨ 自定义 <b>{self.character_name}</b> 的显示名称\n"
            "每个角色最多可设置4个文字块，用于组成名称显示效果"
        )
        info_label.setWordWrap(True)
        info_label.setStyleSheet("color: #666; padding: 10px;")
        layout.addWidget(info_label)
        
        # 预览区域
        preview_group = QGroupBox("预览效果")
        preview_layout = QVBoxLayout(preview_group)
        self.preview_widget = NamePreviewWidget()
        font_path = get_resource_path(CHARACTER_CONFIG.get(self.character_id, {}).get("font", "font3.ttf"))
        self.preview_widget.set_font_path(font_path)
        preview_layout.addWidget(self.preview_widget)
        layout.addWidget(preview_group)
        
        # 配置编辑区域
        config_group = QGroupBox("文字配置")
        config_layout = QVBoxLayout(config_group)
        
        # 4个文字配置项
        self.config_items: List[NameTextConfigItem] = []
        for i in range(4):
            item = NameTextConfigItem(i)
            item.changed.connect(self._on_config_changed)
            self.config_items.append(item)
            config_layout.addWidget(item)
        
        layout.addWidget(config_group)
        
        # 按钮区域
        btn_layout = QHBoxLayout()
        
        # 重置为默认
        reset_btn = QPushButton("重置为默认")
        reset_btn.clicked.connect(self._reset_to_default)
        btn_layout.addWidget(reset_btn)
        
        btn_layout.addStretch()
        
        # 确定取消按钮
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        btn_layout.addWidget(button_box)
        
        layout.addLayout(btn_layout)
    
    def _load_config(self):
        """加载当前配置"""
        # 优先加载自定义配置，否则加载默认配置
        custom_config = config.get_custom_name(self.character_id)
        if custom_config:
            configs = custom_config
        else:
            configs = TEXT_CONFIGS.get(self.character_id, [])
        
        for i, item in enumerate(self.config_items):
            if i < len(configs):
                item.set_config(configs[i])
        
        self._update_preview()
    
    def _reset_to_default(self):
        """重置为默认配置"""
        default_configs = TEXT_CONFIGS.get(self.character_id, [])
        for i, item in enumerate(self.config_items):
            if i < len(default_configs):
                item.set_config(default_configs[i])
            else:
                item.set_config({"text": "", "position": (0, 0), "font_color": (255, 255, 255), "font_size": 1})
        self._update_preview()
    
    def _on_config_changed(self):
        """配置改变时更新预览"""
        self._update_preview()
    
    def _update_preview(self):
        """更新预览"""
        configs = self.get_configs()
        self.preview_widget.update_preview(configs)
    
    def get_configs(self) -> List[Dict]:
        """获取所有配置"""
        return [item.get_config() for item in self.config_items]


class CharacterNameWidget(QFrame):
    """角色名称配置控件（用于设置页面）"""
    
    name_changed = pyqtSignal(str)  # 角色ID
    
    def __init__(self, character_id: str, parent=None):
        super().__init__(parent)
        self.character_id = character_id
        self.character_info = CHARACTER_CONFIG.get(character_id, {})
        
        self._setup_ui()
        self._update_status()
    
    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        
        # 角色名称
        name_label = QLabel(self.character_info.get("name", self.character_id))
        name_label.setFixedWidth(100)
        name_label.setStyleSheet("font-weight: bold; color: #333;")
        layout.addWidget(name_label)
        
        # 状态标签
        self.status_label = QLabel()
        self.status_label.setStyleSheet("color: #888; font-size: 11px;")
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        
        # 编辑按钮
        edit_btn = QPushButton("编辑")
        edit_btn.setMinimumWidth(70)
        edit_btn.clicked.connect(self._edit_name)
        layout.addWidget(edit_btn)
        
        # 重置按钮
        self.reset_btn = QPushButton("重置")
        self.reset_btn.setMinimumWidth(70)
        self.reset_btn.setObjectName("dangerBtn")
        self.reset_btn.clicked.connect(self._reset_name)
        layout.addWidget(self.reset_btn)
    
    def _update_status(self):
        """更新状态显示"""
        has_custom = config.get_custom_name(self.character_id) is not None
        if has_custom:
            self.status_label.setText("✨ 已自定义")
            self.status_label.setStyleSheet("color: #FF69B4; font-size: 11px;")
            self.reset_btn.setEnabled(True)
        else:
            self.status_label.setText("使用默认")
            self.status_label.setStyleSheet("color: #888; font-size: 11px;")
            self.reset_btn.setEnabled(False)
    
    def _edit_name(self):
        """编辑名称"""
        dialog = CustomNameEditor(self.character_id, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            configs = dialog.get_configs()
            config.set_custom_name(self.character_id, configs)
            config.save()
            self._update_status()
            self.name_changed.emit(self.character_id)
    
    def _reset_name(self):
        """重置为默认名称"""
        config.remove_custom_name(self.character_id)
        config.save()
        self._update_status()
        self.name_changed.emit(self.character_id)
