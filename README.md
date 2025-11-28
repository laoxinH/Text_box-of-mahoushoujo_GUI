# 🎀 魔法少女的魔女裁判 - 文本框生成器 GUI 版

<p align="center">
  <img src="icon.png" alt="Logo" width="128" height="128">
</p>

<p align="center">
  <b>一款可爱的二次元风格文本框图片生成工具</b><br>
  让你的聊天更加生动有趣！✨
</p>

<p align="center">
  <a href="#功能特性">功能特性</a> •
  <a href="#截图展示">截图展示</a> •
  <a href="#安装使用">安装使用</a> •
  <a href="#快捷键">快捷键</a> •
  <a href="#自定义">自定义</a> •
  <a href="#致谢">致谢</a>
</p>

---

## ✨ 功能特性

- 🎭 **14位角色** - 支持多种可爱的魔法少女角色
- 🎨 **多种表情** - 每个角色都有丰富的表情变化
- 📝 **自动文本适配** - 智能调整字体大小和换行
- 😊 **Emoji 支持** - 支持在文本中使用表情符号
- 🎯 **自动监听** - 监听聊天窗口，按 Enter 自动生成图片
- 📋 **一键复制** - 生成后自动复制到剪贴板
- ⚡ **自动粘贴发送** - 支持自动粘贴和发送
- 🪟 **窗口白名单** - 仅在指定程序中触发
- ✏️ **自定义名称** - 可自定义每个角色的显示名称
- 📦 **资源管理** - 支持释放和自定义图片资源
- 💾 **设置自动保存** - 所有设置自动保存

## 📸 截图展示

### 主界面
可直接生成图片并复制到粘贴板
<!-- 截图位置 1: 主界面截图 -->
![主界面](https://image.modwu.com/file/1764346453822_image.png)

### 自动监控
在设置中勾选自动监控即可实现自动生成图片并发送，支持自定义添加聊天软件白名单（默认已添加QQ、微信等）
<!-- 截图位置 2: 生成的图片效果 -->
![自动监控](https://image.modwu.com/file/1764346733169_image.png)
![生成效果](https://image.modwu.com/file/1764346631255_image.png)

### 自定义资源
在设置中释放资源后可在资源目录修改人物表情、背景等（修改完成后重启软件生效）
<!-- 截图位置 3: 设置页面截图 -->
![自定义资源](https://image.modwu.com/file/1764346785938_image.png)

### 自定义名称
自定义名称可以修改角色名称、字体大小、颜色、位置等
<!-- 截图位置 4: 自定义名称功能截图 -->
![自定义名称](image/README/1764346901474.png)
![自定义名称设置](https://image.modwu.com/file/1764346933936_image.png)

## 📥 安装使用

### 方式一：直接下载（推荐）

1. 前往 [Releases](../../releases) 页面下载最新版本
2. 解压后运行 `魔法少女文本框生成器.exe`
3. 首次运行会自动释放资源到 `文档/魔裁` 目录

### 方式二：从源码运行

```bash
# 克隆仓库
git clone https://github.com/your-username/your-repo.git
cd your-repo

# 创建虚拟环境
python -m venv .venv
.venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 运行程序
python app_gui_qt6.py
```

### 方式三：自行打包

```bash
# 安装 PyInstaller
pip install pyinstaller

# 使用打包脚本
.\build.bat

# 或手动打包
pyinstaller build_gui.spec --clean
```

## ⌨️ 快捷键

| 快捷键 | 功能 |
|--------|------|
| `Ctrl + 1~9` | 快速切换角色 1-9 |
| `Ctrl + Q/E/R/T/Y` | 快速切换角色 10-14 |
| `Enter` | 自动监听模式下生成图片 |

## 🎭 支持角色

| 角色 | 名称 | 表情数 |
|------|------|--------|
| 樱羽艾玛 | ema | 8 |
| 二阶堂希罗 | hiro | 6 |
| 橘雪莉 | sherri | 7 |
| 远野汉娜 | hanna | 5 |
| 夏目安安 | anan | 9 |
| 月代雪 | yuki | 18 |
| 冰上梅露露 | meruru | 6 |
| 城崎诺亚 | noa | 6 |
| 莲见蕾雅 | reia | 7 |
| 佐伯米莉亚 | miria | 4 |
| 黑部奈叶香 | nanoka | 5 |
| 宝生玛格 | mago | 5 |
| 紫藤亚里沙 | alisa | 6 |
| 泽渡可可 | coco | 5 |

## 🎨 自定义

### 自定义资源

程序会将资源释放到 `C:\Users\<用户名>\Documents\魔裁\resources\` 目录，你可以：

- 📁 **替换角色立绘** - 修改对应角色文件夹中的 PNG 图片
- 🖼️ **替换背景** - 修改 `background` 文件夹中的图片
- 🔤 **替换字体** - 替换 `font1.ttf` / `font2.ttf` / `font3.ttf`
- 😊 **添加 Emoji** - 在 `emoji_png` 文件夹中添加自定义表情

### 自定义角色名称

在程序的「自定义名称」标签页中，可以为每个角色设置自定义的显示名称。

## 📋 系统要求

- **操作系统**: Windows 10/11
- **Python**: 3.10+ (从源码运行)
- **内存**: 建议 4GB+

## 🔧 技术栈

- **GUI**: PyQt6
- **图像处理**: Pillow, pilmoji
- **热键监听**: keyboard
- **剪贴板**: pyperclip, pywin32

## 📝 更新日志

### v2.0.0 (GUI 版)
- ✨ 全新 PyQt6 GUI 界面
- 🎨 可爱的二次元风格设计
- 📦 资源管理功能
- ✏️ 自定义角色名称
- 💾 设置自动保存
- 🖼️ 图片预览功能
- 🐛 修复中文输入法兼容问题

## 🙏 致谢

本项目基于以下开源项目开发：

- **原项目**: [manosaba_text_box](https://github.com/oplivilqo/manosaba_text_box) - 感谢原作者的创意和基础实现

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

<p align="center">
  Made with ❤️ for 魔法少女的魔女裁判 fans
</p>







