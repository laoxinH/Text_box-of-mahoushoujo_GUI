#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
资源管理模块 - 负责资源释放和路径管理

功能：
1. 首次运行时自动释放内置资源到用户目录
2. 优先使用用户目录中的资源（允许用户自定义）
3. 如果用户目录资源不存在，则使用内置资源
"""

import os
import sys
import shutil
import getpass
from typing import Optional, List, Callable

from .config import CHARACTER_LIST


def get_bundled_path() -> str:
    """获取打包后的内置资源路径"""
    try:
        # PyInstaller 创建临时文件夹
        return sys._MEIPASS
    except AttributeError:
        # 开发环境中使用当前文件所在目录的上级目录
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_user_resources_path() -> str:
    """获取用户资源目录"""
    username = getpass.getuser()
    if os.name == 'nt':
        user_documents = os.path.join('C:\\', 'Users', username, 'Documents')
    else:
        user_documents = os.path.expanduser('~/Documents')
    
    magic_folder = os.path.join(user_documents, '魔裁')
    os.makedirs(magic_folder, exist_ok=True)
    return magic_folder


# 需要释放的资源目录
RESOURCE_FOLDERS = [
    "background",
    "emoji_png",
] + CHARACTER_LIST  # 所有角色文件夹

# 需要释放的资源文件
RESOURCE_FILES = [
    "font1.ttf",
    "font2.ttf", 
    "font3.ttf",
    "icon.png",
]

# 全局路径
BUNDLED_PATH = get_bundled_path()
USER_RESOURCES_PATH = get_user_resources_path()


def is_bundled() -> bool:
    """检查是否是打包后的运行环境"""
    return hasattr(sys, '_MEIPASS')


def get_resource_path(relative_path: str) -> str:
    """获取资源文件的绝对路径
    
    优先级：
    1. 用户资源目录（允许自定义）
    2. 内置资源目录（打包资源或开发目录）
    
    Args:
        relative_path: 相对路径，如 "background/c1.png" 或 "font3.ttf"
    
    Returns:
        str: 资源文件的绝对路径
    """
    # 首先检查用户资源目录
    user_path = os.path.join(USER_RESOURCES_PATH, "resources", relative_path)
    if os.path.exists(user_path):
        return user_path
    
    # 回退到内置资源
    bundled_path = os.path.join(BUNDLED_PATH, relative_path)
    return bundled_path


def get_user_resource_path(relative_path: str) -> str:
    """获取用户资源目录中的路径（不检查是否存在）"""
    return os.path.join(USER_RESOURCES_PATH, "resources", relative_path)


def check_resources_extracted() -> bool:
    """检查资源是否已释放到用户目录"""
    resources_dir = os.path.join(USER_RESOURCES_PATH, "resources")
    marker_file = os.path.join(resources_dir, ".extracted")
    return os.path.exists(marker_file)


def extract_resources(
    progress_callback: Optional[Callable[[str, int], None]] = None,
    force: bool = False
) -> bool:
    """释放资源到用户目录
    
    Args:
        progress_callback: 进度回调函数，参数为 (当前文件名, 进度百分比)
        force: 是否强制重新释放（覆盖现有文件）
    
    Returns:
        bool: 是否成功
    """
    resources_dir = os.path.join(USER_RESOURCES_PATH, "resources")
    marker_file = os.path.join(resources_dir, ".extracted")
    
    # 如果已释放且不强制，则跳过
    if not force and os.path.exists(marker_file):
        return True
    
    os.makedirs(resources_dir, exist_ok=True)
    
    # 统计总文件数
    total_files = 0
    file_list: List[str] = []
    
    # 收集所有需要复制的文件
    for folder in RESOURCE_FOLDERS:
        src_folder = os.path.join(BUNDLED_PATH, folder)
        if os.path.exists(src_folder) and os.path.isdir(src_folder):
            for root, dirs, files in os.walk(src_folder):
                for file in files:
                    rel_path = os.path.relpath(os.path.join(root, file), BUNDLED_PATH)
                    file_list.append(rel_path)
    
    for file in RESOURCE_FILES:
        src_file = os.path.join(BUNDLED_PATH, file)
        if os.path.exists(src_file):
            file_list.append(file)
    
    total_files = len(file_list)
    if total_files == 0:
        return False
    
    # 复制文件
    copied = 0
    for rel_path in file_list:
        src_path = os.path.join(BUNDLED_PATH, rel_path)
        dst_path = os.path.join(resources_dir, rel_path)
        
        # 创建目标目录
        dst_dir = os.path.dirname(dst_path)
        os.makedirs(dst_dir, exist_ok=True)
        
        # 如果目标文件已存在且不强制覆盖，则跳过
        if not force and os.path.exists(dst_path):
            copied += 1
            if progress_callback:
                progress_callback(rel_path, int(copied / total_files * 100))
            continue
        
        try:
            shutil.copy2(src_path, dst_path)
        except Exception as e:
            print(f"复制文件失败: {rel_path} - {e}")
        
        copied += 1
        if progress_callback:
            progress_callback(rel_path, int(copied / total_files * 100))
    
    # 创建标记文件
    try:
        with open(marker_file, 'w', encoding='utf-8') as f:
            f.write("Resources extracted successfully.\n")
            f.write(f"Total files: {total_files}\n")
    except:
        pass
    
    return True


def get_resource_info() -> dict:
    """获取资源信息"""
    resources_dir = os.path.join(USER_RESOURCES_PATH, "resources")
    
    info = {
        "user_resources_path": resources_dir,
        "bundled_path": BUNDLED_PATH,
        "is_bundled": is_bundled(),
        "is_extracted": check_resources_extracted(),
        "folders": {},
        "files": {}
    }
    
    # 检查各文件夹状态
    for folder in RESOURCE_FOLDERS:
        user_folder = os.path.join(resources_dir, folder)
        bundled_folder = os.path.join(BUNDLED_PATH, folder)
        
        user_exists = os.path.exists(user_folder)
        bundled_exists = os.path.exists(bundled_folder)
        
        # 计算文件数量
        user_count = 0
        bundled_count = 0
        
        if user_exists:
            user_count = sum(1 for _, _, files in os.walk(user_folder) for f in files)
        if bundled_exists:
            bundled_count = sum(1 for _, _, files in os.walk(bundled_folder) for f in files)
        
        info["folders"][folder] = {
            "user_exists": user_exists,
            "user_file_count": user_count,
            "bundled_exists": bundled_exists,
            "bundled_file_count": bundled_count,
            "using": "user" if user_exists else ("bundled" if bundled_exists else "none")
        }
    
    # 检查文件状态
    for file in RESOURCE_FILES:
        user_file = os.path.join(resources_dir, file)
        bundled_file = os.path.join(BUNDLED_PATH, file)
        
        info["files"][file] = {
            "user_exists": os.path.exists(user_file),
            "bundled_exists": os.path.exists(bundled_file),
            "using": "user" if os.path.exists(user_file) else ("bundled" if os.path.exists(bundled_file) else "none")
        }
    
    return info


def open_resources_folder():
    """打开用户资源文件夹"""
    resources_dir = os.path.join(USER_RESOURCES_PATH, "resources")
    os.makedirs(resources_dir, exist_ok=True)
    
    if os.name == 'nt':
        os.startfile(resources_dir)
    elif sys.platform == 'darwin':
        os.system(f'open "{resources_dir}"')
    else:
        os.system(f'xdg-open "{resources_dir}"')
