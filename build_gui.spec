# -*- mode: python ; coding: utf-8 -*-
# PyInstaller 配置文件 - 魔法少女文本框生成器 GUI 版
# 使用方法: pyinstaller build_gui.spec

import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# 收集所有资源文件
datas = [
    # 字体文件
    ('font1.ttf', '.'),
    ('font2.ttf', '.'),
    ('font3.ttf', '.'),
    # 图标文件
    ('icon.png', '.'),
    ('icon.ico', '.'),
    # 核心模块
    ('text_fit_draw.py', '.'),
    ('image_fit_paste.py', '.'),
    # GUI 模块
    ('gui', 'gui'),
]

# 添加背景文件夹中的所有文件
if os.path.exists('background'):
    for file in os.listdir('background'):
        if file.endswith('.png'):
            datas.append((os.path.join('background', file), 'background'))

# 添加 emoji 图片文件夹
if os.path.exists('emoji_png'):
    for file in os.listdir('emoji_png'):
        if file.endswith('.png'):
            datas.append((os.path.join('emoji_png', file), 'emoji_png'))

# 添加所有角色文件夹
character_folders = [
    'ema', 'hiro', 'sherri', 'hanna', 'anan', 'yuki',
    'meruru', 'noa', 'reia', 'miria', 'nanoka', 'mago', 'alisa', 'coco'
]

for folder in character_folders:
    if os.path.exists(folder):
        for file in os.listdir(folder):
            if file.endswith('.png'):
                datas.append((os.path.join(folder, file), folder))

# 收集 certifi 证书（用于 emoji 下载功能）
try:
    datas += collect_data_files('certifi')
except:
    pass

# 隐藏导入的模块
hiddenimports = [
    # PIL 相关
    'PIL._tkinter_finder',
    'PIL._imaging',
    'PIL.Image',
    # PyQt6 相关
    'PyQt6',
    'PyQt6.QtCore',
    'PyQt6.QtGui',
    'PyQt6.QtWidgets',
    'PyQt6.sip',
    # 网络相关（emoji 下载）
    'requests',
    'certifi',
    'charset_normalizer',
    'idna',
    'urllib3',
    # Windows API
    'win32clipboard',
    'win32gui',
    'win32process',
    'win32api',
    'win32con',
    'pywintypes',
    # 其他
    'keyboard',
    'pyperclip',
    'psutil',
    'pilmoji',
    'emoji',
    # GUI 模块
    'gui',
    'gui.config',
    'gui.resources',
    'gui.utils',
    'gui.styles',
    'gui.widgets',
    'gui.main_window',
]

# 排除不需要的大型库以减小体积
excludes = [
    'matplotlib',
    'numpy',
    'pandas',
    'scipy',
    'tkinter',
    '_tkinter',
    'test',
    'unittest',
    'pydoc',
    'doctest',
    'PyQt5',  # 排除旧版 PyQt5
]

a = Analysis(
    ['app_gui_qt6.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='魔法少女文本框生成器',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 隐藏控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico',  # 程序图标
    uac_admin=False,  # 不需要管理员权限
)
