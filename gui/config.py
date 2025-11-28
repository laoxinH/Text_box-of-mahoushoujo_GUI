#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置模块 - 包含所有角色配置、默认设置和用户配置管理
"""

import os
import sys
import json
import getpass
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field, asdict


# ===================== 路径配置 =====================

def get_base_path() -> str:
    """获取程序基础路径"""
    try:
        # PyInstaller 创建临时文件夹
        return sys._MEIPASS
    except AttributeError:
        # 开发环境中使用当前文件所在目录的上级目录
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_user_data_path() -> str:
    """获取用户数据目录"""
    username = getpass.getuser()
    if os.name == 'nt':
        user_documents = os.path.join('C:\\', 'Users', username, 'Documents')
    else:
        user_documents = os.path.expanduser('~/Documents')
    
    magic_folder = os.path.join(user_documents, '魔裁')
    os.makedirs(magic_folder, exist_ok=True)
    return magic_folder


# 全局路径
BASE_PATH = get_base_path()
USER_DATA_PATH = get_user_data_path()
CONFIG_FILE_PATH = os.path.join(USER_DATA_PATH, 'settings.json')


# ===================== 文本范围位置 =====================

TEXT_BOX_POSITION = {
    "top_left": (728, 355),
    "bottom_right": (2339, 800)
}


# ===================== 窗口白名单 =====================

DEFAULT_WHITELIST = [
    "TIM.exe",
    "WeChat.exe",
    "Weixin.exe",
    "WeChatApp.exe",
    "QQ.exe"
]


# ===================== 角色配置 =====================

# 角色基础配置
CHARACTER_CONFIG: Dict[str, Dict[str, Any]] = {
    "ema": {
        "name": "樱羽艾玛",
        "emotion_count": 8,
        "font": "font3.ttf",
        "theme_color": (253, 145, 175)
    },
    "hiro": {
        "name": "二阶堂希罗",
        "emotion_count": 6,
        "font": "font3.ttf",
        "theme_color": (239, 79, 84)
    },
    "sherri": {
        "name": "橘雪莉",
        "emotion_count": 7,
        "font": "font3.ttf",
        "theme_color": (137, 177, 251)
    },
    "hanna": {
        "name": "远野汉娜",
        "emotion_count": 5,
        "font": "font3.ttf",
        "theme_color": (169, 199, 30)
    },
    "anan": {
        "name": "夏目安安",
        "emotion_count": 9,
        "font": "font3.ttf",
        "theme_color": (159, 145, 251),
        "bracket_color": (159, 145, 251)  # 特殊：方括号高亮颜色
    },
    "yuki": {
        "name": "月代雪",
        "emotion_count": 18,
        "font": "font3.ttf",
        "theme_color": (195, 209, 231)
    },
    "meruru": {
        "name": "冰上梅露露",
        "emotion_count": 6,
        "font": "font3.ttf",
        "theme_color": (227, 185, 175)
    },
    "noa": {
        "name": "城崎诺亚",
        "emotion_count": 6,
        "font": "font3.ttf",
        "theme_color": (104, 223, 231)
    },
    "reia": {
        "name": "莲见蕾雅",
        "emotion_count": 7,
        "font": "font3.ttf",
        "theme_color": (253, 177, 88)
    },
    "miria": {
        "name": "佐伯米莉亚",
        "emotion_count": 4,
        "font": "font3.ttf",
        "theme_color": (235, 207, 139)
    },
    "nanoka": {
        "name": "黑部奈叶香",
        "emotion_count": 5,
        "font": "font3.ttf",
        "theme_color": (131, 143, 147)
    },
    "mago": {
        "name": "宝生玛格",
        "emotion_count": 5,
        "font": "font3.ttf",
        "theme_color": (185, 124, 235)
    },
    "alisa": {
        "name": "紫藤亚里沙",
        "emotion_count": 6,
        "font": "font3.ttf",
        "theme_color": (235, 75, 60)
    },
    "coco": {
        "name": "泽渡可可",
        "emotion_count": 5,
        "font": "font3.ttf",
        "theme_color": (251, 114, 78)
    }
}

# 角色列表（按顺序）
CHARACTER_LIST = list(CHARACTER_CONFIG.keys())


# ===================== 角色文字配置（名称显示）=====================

TEXT_CONFIGS: Dict[str, List[Dict[str, Any]]] = {
    "nanoka": [
        {"text": "黑", "position": (759, 63), "font_color": (131, 143, 147), "font_size": 196},
        {"text": "部", "position": (955, 175), "font_color": (255, 255, 255), "font_size": 92},
        {"text": "奈", "position": (1053, 117), "font_color": (255, 255, 255), "font_size": 147},
        {"text": "叶香", "position": (1197, 175), "font_color": (255, 255, 255), "font_size": 92}
    ],
    "hiro": [
        {"text": "二", "position": (759, 63), "font_color": (239, 79, 84), "font_size": 196},
        {"text": "阶堂", "position": (955, 175), "font_color": (255, 255, 255), "font_size": 92},
        {"text": "希", "position": (1143, 110), "font_color": (255, 255, 255), "font_size": 147},
        {"text": "罗", "position": (1283, 175), "font_color": (255, 255, 255), "font_size": 92}
    ],
    "ema": [
        {"text": "樱", "position": (759, 73), "font_color": (253, 145, 175), "font_size": 186},
        {"text": "羽", "position": (949, 175), "font_color": (255, 255, 255), "font_size": 92},
        {"text": "艾", "position": (1039, 117), "font_color": (255, 255, 255), "font_size": 147},
        {"text": "玛", "position": (1183, 175), "font_color": (255, 255, 255), "font_size": 92}
    ],
    "sherri": [
        {"text": "橘", "position": (759, 73), "font_color": (137, 177, 251), "font_size": 186},
        {"text": "雪", "position": (943, 110), "font_color": (255, 255, 255), "font_size": 147},
        {"text": "莉", "position": (1093, 175), "font_color": (255, 255, 255), "font_size": 92},
        {"text": "", "position": (0, 0), "font_color": (255, 255, 255), "font_size": 1}
    ],
    "anan": [
        {"text": "夏", "position": (759, 73), "font_color": (159, 145, 251), "font_size": 186},
        {"text": "目", "position": (949, 175), "font_color": (255, 255, 255), "font_size": 92},
        {"text": "安", "position": (1039, 117), "font_color": (255, 255, 255), "font_size": 147},
        {"text": "安", "position": (1183, 175), "font_color": (255, 255, 255), "font_size": 92}
    ],
    "noa": [
        {"text": "城", "position": (759, 73), "font_color": (104, 223, 231), "font_size": 186},
        {"text": "崎", "position": (945, 175), "font_color": (255, 255, 255), "font_size": 92},
        {"text": "诺", "position": (1042, 117), "font_color": (255, 255, 255), "font_size": 147},
        {"text": "亚", "position": (1186, 175), "font_color": (255, 255, 255), "font_size": 92}
    ],
    "coco": [
        {"text": "泽", "position": (759, 73), "font_color": (251, 114, 78), "font_size": 186},
        {"text": "渡", "position": (945, 175), "font_color": (255, 255, 255), "font_size": 92},
        {"text": "可", "position": (1042, 117), "font_color": (255, 255, 255), "font_size": 147},
        {"text": "可", "position": (1186, 175), "font_color": (255, 255, 255), "font_size": 92}
    ],
    "alisa": [
        {"text": "紫", "position": (759, 73), "font_color": (235, 75, 60), "font_size": 186},
        {"text": "藤", "position": (945, 175), "font_color": (255, 255, 255), "font_size": 92},
        {"text": "亚", "position": (1042, 117), "font_color": (255, 255, 255), "font_size": 147},
        {"text": "里沙", "position": (1186, 175), "font_color": (255, 255, 255), "font_size": 92}
    ],
    "reia": [
        {"text": "莲", "position": (759, 73), "font_color": (253, 177, 88), "font_size": 186},
        {"text": "见", "position": (945, 175), "font_color": (255, 255, 255), "font_size": 92},
        {"text": "蕾", "position": (1042, 117), "font_color": (255, 255, 255), "font_size": 147},
        {"text": "雅", "position": (1186, 175), "font_color": (255, 255, 255), "font_size": 92}
    ],
    "mago": [
        {"text": "宝", "position": (759, 73), "font_color": (185, 124, 235), "font_size": 186},
        {"text": "生", "position": (945, 175), "font_color": (255, 255, 255), "font_size": 92},
        {"text": "玛", "position": (1042, 117), "font_color": (255, 255, 255), "font_size": 147},
        {"text": "格", "position": (1186, 175), "font_color": (255, 255, 255), "font_size": 92}
    ],
    "hanna": [
        {"text": "远", "position": (759, 73), "font_color": (169, 199, 30), "font_size": 186},
        {"text": "野", "position": (945, 175), "font_color": (255, 255, 255), "font_size": 92},
        {"text": "汉", "position": (1042, 117), "font_color": (255, 255, 255), "font_size": 147},
        {"text": "娜", "position": (1186, 175), "font_color": (255, 255, 255), "font_size": 92}
    ],
    "meruru": [
        {"text": "冰", "position": (759, 73), "font_color": (227, 185, 175), "font_size": 186},
        {"text": "上", "position": (945, 175), "font_color": (255, 255, 255), "font_size": 92},
        {"text": "梅", "position": (1042, 117), "font_color": (255, 255, 255), "font_size": 147},
        {"text": "露露", "position": (1186, 175), "font_color": (255, 255, 255), "font_size": 92}
    ],
    "miria": [
        {"text": "佐", "position": (759, 73), "font_color": (235, 207, 139), "font_size": 186},
        {"text": "伯", "position": (945, 175), "font_color": (255, 255, 255), "font_size": 92},
        {"text": "米", "position": (1042, 117), "font_color": (255, 255, 255), "font_size": 147},
        {"text": "莉亚", "position": (1186, 175), "font_color": (255, 255, 255), "font_size": 92}
    ],
    "yuki": [
        {"text": "月", "position": (759, 63), "font_color": (195, 209, 231), "font_size": 196},
        {"text": "代", "position": (948, 175), "font_color": (255, 255, 255), "font_size": 92},
        {"text": "雪", "position": (1053, 117), "font_color": (255, 255, 255), "font_size": 147},
        {"text": "", "position": (0, 0), "font_color": (255, 255, 255), "font_size": 1}
    ]
}


# ===================== 默认用户设置 =====================

DEFAULT_SETTINGS = {
    # 常规设置
    "default_character": "sherri",
    "auto_copy_to_clipboard": True,
    
    # 自动监听设置
    "auto_listen_enabled": False,
    "auto_paste": True,
    "auto_send": True,
    "whitelist_enabled": True,
    "whitelist": DEFAULT_WHITELIST.copy(),
    
    # 自定义角色名称（覆盖默认显示）
    # 格式: {"角色ID": [文字配置列表]}
    "custom_names": {},
    
    # 窗口设置
    "window_width": 1200,
    "window_height": 750,
}


# ===================== 配置管理类 =====================

class Config:
    """用户配置管理类"""
    
    _instance: Optional['Config'] = None
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._settings: Dict[str, Any] = DEFAULT_SETTINGS.copy()
        self._load()
        self._initialized = True
    
    def _load(self):
        """从文件加载配置"""
        if os.path.exists(CONFIG_FILE_PATH):
            try:
                with open(CONFIG_FILE_PATH, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # 合并加载的设置（保留默认值作为基础）
                    for key, value in loaded.items():
                        if key in self._settings:
                            self._settings[key] = value
            except Exception as e:
                print(f"加载配置文件失败: {e}")
    
    def save(self):
        """保存配置到文件"""
        try:
            with open(CONFIG_FILE_PATH, 'w', encoding='utf-8') as f:
                json.dump(self._settings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置文件失败: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        return self._settings.get(key, default)
    
    def set(self, key: str, value: Any):
        """设置配置项"""
        self._settings[key] = value
    
    def get_all(self) -> Dict[str, Any]:
        """获取所有配置"""
        return self._settings.copy()
    
    def reset(self):
        """重置为默认设置"""
        self._settings = DEFAULT_SETTINGS.copy()
        self.save()
    
    # ========== 便捷属性 ==========
    
    @property
    def default_character(self) -> str:
        return self.get("default_character", "sherri")
    
    @default_character.setter
    def default_character(self, value: str):
        self.set("default_character", value)
    
    @property
    def auto_listen_enabled(self) -> bool:
        return self.get("auto_listen_enabled", False)
    
    @auto_listen_enabled.setter
    def auto_listen_enabled(self, value: bool):
        self.set("auto_listen_enabled", value)
    
    @property
    def auto_paste(self) -> bool:
        return self.get("auto_paste", True)
    
    @auto_paste.setter
    def auto_paste(self, value: bool):
        self.set("auto_paste", value)
    
    @property
    def auto_send(self) -> bool:
        return self.get("auto_send", True)
    
    @auto_send.setter
    def auto_send(self, value: bool):
        self.set("auto_send", value)
    
    @property
    def whitelist_enabled(self) -> bool:
        return self.get("whitelist_enabled", True)
    
    @whitelist_enabled.setter
    def whitelist_enabled(self, value: bool):
        self.set("whitelist_enabled", value)
    
    @property
    def whitelist(self) -> List[str]:
        return self.get("whitelist", DEFAULT_WHITELIST.copy())
    
    @whitelist.setter
    def whitelist(self, value: List[str]):
        self.set("whitelist", value)
    
    @property
    def custom_names(self) -> Dict[str, List[Dict]]:
        return self.get("custom_names", {})
    
    @custom_names.setter
    def custom_names(self, value: Dict[str, List[Dict]]):
        self.set("custom_names", value)
    
    def get_custom_name(self, character_id: str) -> Optional[List[Dict]]:
        """获取角色的自定义名称配置"""
        return self.custom_names.get(character_id)
    
    def set_custom_name(self, character_id: str, name_config: List[Dict]):
        """设置角色的自定义名称配置"""
        custom_names = self.custom_names
        custom_names[character_id] = name_config
        self.custom_names = custom_names
    
    def remove_custom_name(self, character_id: str):
        """移除角色的自定义名称配置"""
        custom_names = self.custom_names
        if character_id in custom_names:
            del custom_names[character_id]
            self.custom_names = custom_names
    
    def get_text_config(self, character_id: str) -> List[Dict]:
        """获取角色的文字配置（优先使用自定义配置）"""
        custom = self.get_custom_name(character_id)
        if custom:
            # JSON 加载后列表需要转换为元组
            return self._convert_config_colors(custom)
        return TEXT_CONFIGS.get(character_id, [])
    
    def _convert_config_colors(self, configs: List[Dict]) -> List[Dict]:
        """将配置中的颜色列表转换为元组"""
        result = []
        for cfg in configs:
            new_cfg = cfg.copy()
            # 转换 font_color
            if "font_color" in new_cfg:
                color = new_cfg["font_color"]
                if isinstance(color, list):
                    new_cfg["font_color"] = tuple(color)
            # 转换 position
            if "position" in new_cfg:
                pos = new_cfg["position"]
                if isinstance(pos, list):
                    new_cfg["position"] = tuple(pos)
            result.append(new_cfg)
        return result


# 全局配置实例
config = Config()
