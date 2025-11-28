#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
魔法少女的魔女裁判 文本框生成器 - GUI 模块包
"""

from .config import (
    Config, CHARACTER_CONFIG, TEXT_CONFIGS, DEFAULT_SETTINGS,
    CHARACTER_LIST, USER_DATA_PATH, config
)
from .resources import (
    get_resource_path, extract_resources, check_resources_extracted,
    get_resource_info, open_resources_folder, USER_RESOURCES_PATH
)
from .utils import (
    generate_and_save_images, delete_cache,
    copy_png_bytes_to_clipboard, get_window_exe_name,
    try_get_image_from_clipboard
)
from .styles import KAWAII_STYLE
from .widgets import LogSignal, ImageSignal
from .main_window import MahouShoujoGUI

__all__ = [
    'Config',
    'config',
    'CHARACTER_CONFIG',
    'TEXT_CONFIGS',
    'DEFAULT_SETTINGS',
    'CHARACTER_LIST',
    'USER_DATA_PATH',
    'USER_RESOURCES_PATH',
    'get_resource_path',
    'extract_resources',
    'check_resources_extracted',
    'get_resource_info',
    'open_resources_folder',
    'generate_and_save_images',
    'delete_cache',
    'copy_png_bytes_to_clipboard',
    'get_window_exe_name',
    'try_get_image_from_clipboard',
    'KAWAII_STYLE',
    'LogSignal',
    'ImageSignal',
    'MahouShoujoGUI',
]
