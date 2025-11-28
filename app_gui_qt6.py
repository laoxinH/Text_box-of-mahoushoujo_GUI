#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
魔法少女的魔女裁判 文本框生成器 - PyQt6 现代化 GUI 版本
一个可爱的二次元风格界面

入口文件 - 启动 GUI 应用程序
"""

import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from gui import MahouShoujoGUI


def main():
    """主函数"""
    # 高DPI支持
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # 使用Fusion风格作为基础
    
    # 设置应用字体
    font = QFont("Microsoft YaHei", 10)
    app.setFont(font)
    
    # 创建并显示主窗口
    window = MahouShoujoGUI()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
