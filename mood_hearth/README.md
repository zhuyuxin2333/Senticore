# 情绪壁炉 (Mood Hearth) 🔥

[!\[License: CC BY-NC 4.0\](https://img.shields.io/badge/License-CC%20BY--NC%204.0-lightgrey.svg null)](https://creativecommons.org/licenses/by-nc/4.0/)

一个温暖的桌面治愈日记应用，让你的情绪像壁炉里的火焰一样，被温柔地记录和安放。

## ✨ 核心功能

- **沉浸式写作体验**：
  - 无边框悬浮窗设计，半透明毛玻璃效果，完美融入桌面。
  - **实时情绪感知**：当你输入文字时，背景色会根据你的情绪实时在冷暖色调间平滑流转。
  - **动态环境特效**：
    - 输入“开心”、“阳光”等词汇：唤起温暖的太阳和飞舞的花瓣。
    - 输入“难过”、“雨”等词汇：窗外会下起淅淅沥沥的小雨。
- **治愈系小火炉**：
  - 点击最小化按钮，主窗口会缩成一个精致的**悬浮小壁炉**。
  - 小壁炉内有真实的火焰粒子动画，为你的桌面增添一丝暖意。
  - **仪式感退出**：右键点击小壁炉 -> 选择“浇水”，体验独特的熄灭动画（火焰渐熄，水雾升腾），优雅地结束程序。
- **时光回顾**：
  - 内置带有**农历显示**的日历组件。
  - 日历上会根据当天的平均情绪分标记颜色（暖橘/冷蓝）。
  - 精美的卡片式列表展示历史随笔。

## 🛠️ 技术栈

- **Python 3.11**
- **PyQt6**: 高性能桌面 GUI 框架
- **SQLite**: 本地数据存储
- **lunarcalendar**: 农历转换支持

## 📦 安装与运行

### 方式一：直接运行 (推荐)

直接下载 Release 中的 `MoodHearth.exe`，双击即可运行，无需安装任何环境。

### 方式二：源码运行

1. 克隆本项目到本地：
   ```bash
   git clone https://github.com/yourusername/mood-hearth.git
   cd mood-hearth
   ```
2. 安装依赖：
   ```bash
   pip install PyQt6 lunarcalendar
   ```
3. 运行：
   ```bash
   python main.py
   ```

## 📜 开源协议 (License)

本项目采用 **[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)** (Creative Commons Attribution-NonCommercial 4.0 International) 协议进行许可。

**这意味着您可以：**

- **分享** — 在任何媒介以任何形式复制、发行本作品。
- **修改** —  remix、转换，或以本作品为基础进行创作。

**只要您遵守以下条件：**

- **署名 (Attribution)** — 您必须给出适当的署名，提供指向本许可协议的链接，同时标明是否（对原始作品）作了修改。
- **非商业性使用 (NonCommercial)** — 您**不得**将本作品用于商业目的。

详细协议内容请参阅 [LICENSE](LICENSE) 文件。

***

*Created with ❤️ by Trae & Zhu*
