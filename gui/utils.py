#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工具函数模块 - 包含图片生成、剪贴板操作、窗口检测等工具函数
"""

import os
import sys
import io
import time
import random
import threading
from typing import Optional, Callable, Tuple, List

import pyperclip
import win32clipboard
import win32gui
import win32process
import psutil
import keyboard
from PIL import Image

from .config import (
    USER_DATA_PATH, CHARACTER_CONFIG, CHARACTER_LIST,
    TEXT_BOX_POSITION, config
)
from .resources import get_resource_path


def generate_and_save_images(
    character_name: str,
    progress_callback: Optional[Callable[[int], None]] = None
) -> bool:
    """生成并保存角色图片到缓存目录
    
    Args:
        character_name: 角色ID
        progress_callback: 进度回调函数，接收 0-100 的整数
    
    Returns:
        bool: 是否成功生成
    """
    if character_name not in CHARACTER_CONFIG:
        return False
    
    emotion_count = CHARACTER_CONFIG[character_name]["emotion_count"]
    
    # 检查是否已存在
    for filename in os.listdir(USER_DATA_PATH):
        if filename.startswith(character_name):
            return True  # 已存在
    
    total = 16 * emotion_count
    count = 0
    
    for i in range(16):
        for j in range(emotion_count):
            background_path = get_resource_path(os.path.join("background", f"c{i+1}.png"))
            overlay_path = get_resource_path(os.path.join(character_name, f"{character_name} ({j+1}).png"))
            
            if not os.path.exists(background_path) or not os.path.exists(overlay_path):
                continue
            
            background = Image.open(background_path).convert("RGBA")
            overlay = Image.open(overlay_path).convert("RGBA")
            
            img_num = j * 16 + i + 1
            result = background.copy()
            result.paste(overlay, (0, 134), overlay)
            
            save_path = os.path.join(USER_DATA_PATH, f"{character_name} ({img_num}).jpg")
            result.convert("RGB").save(save_path)
            
            count += 1
            if progress_callback:
                progress_callback(int(count / total * 100))
    
    return True


def delete_cache(folder_path: Optional[str] = None):
    """删除缓存图片"""
    if folder_path is None:
        folder_path = USER_DATA_PATH
    
    for filename in os.listdir(folder_path):
        if filename.lower().endswith('.jpg'):
            try:
                os.remove(os.path.join(folder_path, filename))
            except:
                pass


def copy_png_bytes_to_clipboard(png_bytes: bytes):
    """将PNG图片复制到剪贴板"""
    image = Image.open(io.BytesIO(png_bytes))
    with io.BytesIO() as output:
        image.convert("RGB").save(output, "BMP")
        bmp_data = output.getvalue()[14:]
    
    win32clipboard.OpenClipboard()
    win32clipboard.EmptyClipboard()
    win32clipboard.SetClipboardData(win32clipboard.CF_DIB, bmp_data)
    win32clipboard.CloseClipboard()


def get_window_exe_name() -> Optional[str]:
    """获取当前前台窗口的可执行文件名"""
    try:
        hwnd = win32gui.GetForegroundWindow()
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        process = psutil.Process(pid)
        exe_path = process.exe()
        return os.path.basename(exe_path)
    except Exception:
        return None


def try_get_image_from_clipboard() -> Optional[Image.Image]:
    """尝试从剪贴板获取图像"""
    try:
        win32clipboard.OpenClipboard()
        if win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_DIB):
            data = win32clipboard.GetClipboardData(win32clipboard.CF_DIB)
            if data:
                header = b'BM' + (len(data) + 14).to_bytes(4, 'little') + b'\x00\x00\x00\x00\x36\x00\x00\x00'
                image = Image.open(io.BytesIO(header + data))
                return image
    except Exception:
        pass
    finally:
        try:
            win32clipboard.CloseClipboard()
        except:
            pass
    return None


def has_non_text_in_clipboard() -> bool:
    """检查剪贴板是否有非文本内容（图片或文件）"""
    try:
        win32clipboard.OpenClipboard()
        # 检查是否有文件
        CF_HDROP = 15  # 文件拖放格式
        has_file = win32clipboard.IsClipboardFormatAvailable(CF_HDROP)
        # 检查是否有图片
        has_image = win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_DIB)
        return has_file or has_image
    except Exception:
        return False
    finally:
        try:
            win32clipboard.CloseClipboard()
        except:
            pass


def cut_all_and_get_text(delay: float = 0.1) -> str:
    """模拟 Ctrl+A / Ctrl+X 剪切全部文本，并返回剪切得到的内容
    
    Returns:
        str: 剪切到的文本，如果输入框为空或包含非文本内容则返回空字符串
             返回 None 表示应该跳过处理（让原始 Enter 键生效）
    """
    # 保存原始剪贴板内容（用于恢复）
    original_text = ""
    try:
        original_text = pyperclip.paste()
    except:
        pass
    
    # 清空剪贴板
    pyperclip.copy("")
    
    # 发送 Ctrl+A 和 Ctrl+X
    keyboard.send('ctrl+a')
    keyboard.send('ctrl+x')
    time.sleep(delay)
    
    # 检查是否剪切到了文件或图片（非文本内容）
    if has_non_text_in_clipboard():
        # 恢复内容（Ctrl+V 粘贴回去）
        keyboard.send('ctrl+v')
        time.sleep(0.05)
        return None  # 返回 None 表示跳过
    
    # 获取剪切后的内容
    text = pyperclip.paste()
    
    # 如果没有剪切到任何文本，恢复原始内容
    if not text.strip():
        try:
            pyperclip.copy(original_text)
        except:
            pass
    
    return text


def get_random_image_index(
    character_name: str,
    expression: Optional[int] = None,
    last_emotion: int = -1
) -> Tuple[int, int]:
    """获取随机图片索引
    
    Args:
        character_name: 角色ID
        expression: 指定表情（1-based），None表示随机
        last_emotion: 上一次的表情类型，用于避免连续重复
    
    Returns:
        Tuple[int, int]: (图片索引, 当前表情类型)
    """
    emotion_count = CHARACTER_CONFIG.get(character_name, {}).get("emotion_count", 1)
    total_images = 16 * emotion_count
    
    if expression:
        i = random.randint((expression - 1) * 16 + 1, expression * 16)
        return i, (i - 1) // 16
    
    # 随机选择，避免与上次相同表情
    max_attempts = 100
    for _ in range(max_attempts):
        i = random.randint(1, total_images)
        current_emotion = (i - 1) // 16
        
        if last_emotion == -1 or current_emotion != last_emotion:
            return i, current_emotion
    
    return i, (i - 1) // 16


def get_cache_info() -> dict:
    """获取缓存信息"""
    try:
        if os.path.exists(USER_DATA_PATH):
            files = os.listdir(USER_DATA_PATH)
            jpg_files = [f for f in files if f.lower().endswith('.jpg')]
            total_size = sum(
                os.path.getsize(os.path.join(USER_DATA_PATH, f))
                for f in jpg_files
                if os.path.isfile(os.path.join(USER_DATA_PATH, f))
            )
            return {
                "path": USER_DATA_PATH,
                "file_count": len(jpg_files),
                "size_mb": total_size / 1024 / 1024
            }
    except:
        pass
    
    return {
        "path": USER_DATA_PATH,
        "file_count": 0,
        "size_mb": 0
    }


# ===================== 键盘操作辅助函数 =====================

def send_key(key_name: str):
    """使用ctypes发送单个按键，更好地兼容中文输入法"""
    import ctypes
    user32 = ctypes.windll.user32
    
    VK_MAP = {
        'enter': 0x0D,
        'return': 0x0D,
        'tab': 0x09,
        'space': 0x20,
        'backspace': 0x08,
        'delete': 0x2E,
        'escape': 0x1B,
        'esc': 0x1B,
        'up': 0x26,
        'down': 0x28,
        'left': 0x25,
        'right': 0x27,
    }
    
    vk_code = VK_MAP.get(key_name.lower())
    if vk_code is None:
        keyboard.send(key_name)
        return
    
    user32.keybd_event(vk_code, 0, 0, 0)
    time.sleep(0.02)
    user32.keybd_event(vk_code, 0, 0x0002, 0)


def send_key_combo(combo: str):
    """使用ctypes发送组合键，更好地兼容中文输入法"""
    import ctypes
    user32 = ctypes.windll.user32
    
    VK_CONTROL = 0x11
    VK_SHIFT = 0x10
    VK_ALT = 0x12
    KEYEVENTF_KEYUP = 0x0002
    
    VK_MAP = {
        'ctrl': VK_CONTROL,
        'control': VK_CONTROL,
        'shift': VK_SHIFT,
        'alt': VK_ALT,
        'enter': 0x0D,
        'return': 0x0D,
        'tab': 0x09,
        'space': 0x20,
        'a': 0x41, 'b': 0x42, 'c': 0x43, 'd': 0x44, 'e': 0x45,
        'f': 0x46, 'g': 0x47, 'h': 0x48, 'i': 0x49, 'j': 0x4A,
        'k': 0x4B, 'l': 0x4C, 'm': 0x4D, 'n': 0x4E, 'o': 0x4F,
        'p': 0x50, 'q': 0x51, 'r': 0x52, 's': 0x53, 't': 0x54,
        'u': 0x55, 'v': 0x56, 'w': 0x57, 'x': 0x58, 'y': 0x59, 'z': 0x5A,
        '0': 0x30, '1': 0x31, '2': 0x32, '3': 0x33, '4': 0x34,
        '5': 0x35, '6': 0x36, '7': 0x37, '8': 0x38, '9': 0x39,
    }
    
    parts = combo.lower().split('+')
    vk_codes = []
    
    for part in parts:
        part = part.strip()
        if part in VK_MAP:
            vk_codes.append(VK_MAP[part])
        else:
            keyboard.send(combo)
            return
    
    for vk in vk_codes:
        user32.keybd_event(vk, 0, 0, 0)
        time.sleep(0.02)
    
    for vk in reversed(vk_codes):
        user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
        time.sleep(0.02)
