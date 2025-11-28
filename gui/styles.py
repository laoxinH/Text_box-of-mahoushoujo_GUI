#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
样式模块 - 包含所有 QSS 样式定义
"""

# ===================== 可爱二次元风格样式表 =====================

KAWAII_STYLE = """
/* 全局样式 */
QMainWindow {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #FFF0F5, stop:0.5 #FFE4EC, stop:1 #FFF5EE);
}

QWidget {
    font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
    font-size: 13px;
}

/* 标题标签 */
QLabel#titleLabel {
    font-size: 24px;
    font-weight: bold;
    color: #FF69B4;
    padding: 10px;
    background: transparent;
}

QLabel#subtitleLabel {
    font-size: 12px;
    color: #DB7093;
    padding: 2px;
}

/* 分组框 */
QGroupBox {
    font-weight: bold;
    font-size: 14px;
    color: #FF69B4;
    border: 2px solid #FFB6C1;
    border-radius: 12px;
    margin-top: 12px;
    padding-top: 10px;
    background-color: rgba(255, 255, 255, 0.7);
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 15px;
    padding: 0 8px;
    background-color: #FFF0F5;
    border-radius: 6px;
}

/* 下拉框 */
QComboBox {
    border: 2px solid #FFB6C1;
    border-radius: 10px;
    padding: 8px 15px;
    background-color: white;
    color: #333;
    min-height: 20px;
    selection-background-color: #FFB6C1;
}

QComboBox:hover {
    border-color: #FF69B4;
    background-color: #FFF5F8;
}

QComboBox:focus {
    border-color: #FF1493;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox::down-arrow {
    width: 12px;
    height: 12px;
}

QComboBox QAbstractItemView {
    border: 2px solid #FFB6C1;
    border-radius: 8px;
    background-color: white;
    selection-background-color: #FFE4EC;
    selection-color: #FF69B4;
    outline: none;
}

/* 文本编辑框 */
QTextEdit {
    border: 2px solid #FFB6C1;
    border-radius: 12px;
    padding: 10px;
    background-color: white;
    color: #333;
    selection-background-color: #FFB6C1;
}

QTextEdit:focus {
    border-color: #FF69B4;
}

QTextEdit#logOutput {
    background-color: #FFF8FA;
    font-family: "Consolas", "Microsoft YaHei";
    font-size: 11px;
    color: #666;
}

/* 按钮样式 */
QPushButton {
    border: 2px solid #FFB6C1;
    border-radius: 15px;
    padding: 10px 20px;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #FFE4EC, stop:1 #FFB6C1);
    color: #FF1493;
    font-weight: bold;
    min-height: 20px;
}

QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #FFB6C1, stop:1 #FF69B4);
    color: white;
    border-color: #FF69B4;
}

QPushButton:pressed {
    background: #FF69B4;
    color: white;
}

QPushButton:disabled {
    background-color: #E0E0E0;
    border-color: #CCCCCC;
    color: #999999;
}

QPushButton#primaryBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #FF69B4, stop:1 #FF1493);
    color: white;
    border-color: #FF1493;
    font-size: 15px;
    padding: 12px 25px;
}

QPushButton#primaryBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #FF1493, stop:1 #C71585);
}

QPushButton#dangerBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #FFA07A, stop:1 #FA8072);
    border-color: #FA8072;
    color: white;
}

QPushButton#dangerBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #FA8072, stop:1 #CD5C5C);
}

/* 复选框 */
QCheckBox {
    spacing: 8px;
    color: #555;
}

QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border-radius: 6px;
    border: 2px solid #FFB6C1;
    background-color: white;
}

QCheckBox::indicator:checked {
    background-color: #FF69B4;
    border-color: #FF69B4;
}

QCheckBox::indicator:hover {
    border-color: #FF69B4;
}

/* 输入框 */
QLineEdit {
    border: 2px solid #FFB6C1;
    border-radius: 10px;
    padding: 8px 12px;
    background-color: white;
    color: #333;
}

QLineEdit:focus {
    border-color: #FF69B4;
}

/* 数值框 */
QSpinBox {
    border: 2px solid #FFB6C1;
    border-radius: 10px;
    padding: 5px 10px;
    background-color: white;
}

QSpinBox:focus {
    border-color: #FF69B4;
}

/* 标签页 */
QTabWidget::pane {
    border: 2px solid #FFB6C1;
    border-radius: 12px;
    background-color: rgba(255, 255, 255, 0.8);
    padding: 10px;
}

QTabBar::tab {
    background: #FFE4EC;
    border: 2px solid #FFB6C1;
    border-bottom: none;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    padding: 8px 20px;
    margin-right: 3px;
    color: #FF69B4;
    font-weight: bold;
}

QTabBar::tab:selected {
    background: white;
    border-bottom: 2px solid white;
    color: #FF1493;
}

QTabBar::tab:hover:!selected {
    background: #FFB6C1;
    color: white;
}

/* 滚动条 */
QScrollBar:vertical {
    border: none;
    background: #FFE4EC;
    width: 12px;
    border-radius: 6px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #FFB6C1;
    border-radius: 6px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #FF69B4;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    border: none;
    background: #FFE4EC;
    height: 12px;
    border-radius: 6px;
}

QScrollBar::handle:horizontal {
    background: #FFB6C1;
    border-radius: 6px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background: #FF69B4;
}

/* 列表组件 */
QListWidget {
    border: 2px solid #FFB6C1;
    border-radius: 10px;
    background-color: white;
    outline: none;
}

QListWidget::item {
    padding: 8px;
    border-radius: 6px;
    margin: 2px;
}

QListWidget::item:selected {
    background-color: #FFE4EC;
    color: #FF1493;
}

QListWidget::item:hover:!selected {
    background-color: #FFF5F8;
}

/* 进度条 */
QProgressBar {
    border: 2px solid #FFB6C1;
    border-radius: 10px;
    background-color: white;
    text-align: center;
    color: #FF1493;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #FF69B4, stop:1 #FFB6C1);
    border-radius: 8px;
}

/* 状态栏 */
QStatusBar {
    background-color: #FFE4EC;
    color: #FF69B4;
    border-top: 1px solid #FFB6C1;
}

/* 滑块 */
QSlider::groove:horizontal {
    height: 8px;
    background: #FFE4EC;
    border-radius: 4px;
}

QSlider::handle:horizontal {
    background: #FF69B4;
    width: 20px;
    height: 20px;
    margin: -6px 0;
    border-radius: 10px;
}

QSlider::handle:horizontal:hover {
    background: #FF1493;
}

/* 预览区域 */
QLabel#previewLabel {
    background-color: white;
    border: 3px dashed #FFB6C1;
    border-radius: 15px;
    padding: 10px;
}

/* 角色信息卡片 */
QFrame#characterCard {
    background-color: rgba(255, 255, 255, 0.9);
    border: 2px solid #FFB6C1;
    border-radius: 15px;
    padding: 15px;
}

/* 工具提示 */
QToolTip {
    background-color: #FFF0F5;
    color: #FF1493;
    border: 2px solid #FFB6C1;
    border-radius: 8px;
    padding: 5px 10px;
    font-size: 12px;
}

/* 滚动区域 */
QScrollArea {
    border: none;
    background: transparent;
}

QScrollArea > QWidget > QWidget {
    background: transparent;
}

/* 对话框 */
QDialog {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #FFF0F5, stop:0.5 #FFE4EC, stop:1 #FFF5EE);
}

/* 名称编辑器预览区域 */
QFrame#namePreviewFrame {
    background-color: #333;
    border: 2px solid #FFB6C1;
    border-radius: 10px;
    padding: 5px;
}

/* 颜色按钮 */
QPushButton#colorBtn {
    border-radius: 8px;
    min-width: 30px;
    min-height: 30px;
    max-width: 30px;
    max-height: 30px;
}
"""


# ===================== 角色主题色 =====================

CHARACTER_COLORS = {
    "ema": "#FD91AF",
    "hiro": "#EF4F54",
    "sherri": "#89B1FB",
    "hanna": "#A9C71E",
    "anan": "#9F91FB",
    "yuki": "#C3D1E7",
    "meruru": "#E3B9AF",
    "noa": "#68DFE7",
    "reia": "#FDB158",
    "miria": "#EBCF8B",
    "nanoka": "#838F93",
    "mago": "#B97CEB",
    "alisa": "#EB4B3C",
    "coco": "#FB724E",
}


def get_character_color(character_id: str) -> str:
    """获取角色的主题色"""
    return CHARACTER_COLORS.get(character_id, "#FF69B4")


def rgb_to_hex(rgb: tuple) -> str:
    """将 RGB 元组转换为十六进制颜色字符串"""
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def hex_to_rgb(hex_color: str) -> tuple:
    """将十六进制颜色字符串转换为 RGB 元组"""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
