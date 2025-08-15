# 剪贴板助手

一个轻量级的剪贴板历史记录工具，支持系统级监听和连续粘贴功能。

## 🌟 核心功能

- ✅ **系统级监听**：自动检测所有复制操作（右键菜单、Ctrl+C、应用按钮等）
- ✅ **连续粘贴**：支持队列/栈模式的连续粘贴功能
- ✅ **历史记录管理**：自动保存复制内容，支持数据持久化
- ✅ **简洁界面**：按钮式操作，无需记忆复杂快捷键
- ✅ **后台运行**：最小化到托盘，关闭窗口不退出
- ✅ **付费版支持**：免费版5条记录，付费版无限制
- ✅ **跨平台支持**：Windows、macOS、Linux

## 🚀 快速开始

### 运行程序
```bash
# 安装依赖
pip install -r requirements.txt

# 运行程序
python clipboard_helper.py
```

### 基本使用
1. **启动程序**：运行后自动开始监听所有复制操作
2. **复制内容**：使用任何方式复制文本（Ctrl+C、右键菜单、应用按钮等）
3. **查看历史**：在历史记录列表中查看所有复制的内容
4. **选择模式**：选择队列模式（先进先出）或栈模式（后进先出）
5. **连续粘贴**：点击"连续粘贴"按钮，按顺序粘贴所有内容
6. **控制功能**：使用按钮控制监听开关、清空历史等

### 打包为可执行文件
```bash
# Windows
python build-cross-platform.py

# macOS (需要在macOS系统上运行)
python build-macos.py

# Linux (需要在Linux系统上运行)
python build-linux.py
```

## 📋 连续粘贴功能

### 粘贴模式
- **📥 队列模式**：先复制的先粘贴（先进先出）
- **📤 栈模式**：后复制的先粘贴（后进先出）

### 使用示例
```
场景：复制了 A、B、C 三段文本

队列模式（先进先出）：
1. 点击"连续粘贴"按钮
2. 确认操作
3. 按顺序粘贴：A → B → C

栈模式（后进先出）：
1. 点击"连续粘贴"按钮
2. 确认操作
3. 按顺序粘贴：C → B → A
```

### 典型使用场景
- **表单批量填写**：依次填写姓名、电话、邮箱等字段
- **文档内容整理**：按顺序粘贴标题、段落、结论
- **代码片段组装**：按顺序组装导入、类定义、方法等

## 💰 激活付费版

### 测试激活码
以下激活码可用于测试付费版功能：
- `CPL-2024-DEMO-0001`
- `CPL-2024-TEST-0001`
- `CPL-PREMIUM-2024`

### 付费版功能
- 无限剪贴板历史记录
- 优先技术支持
- 更多高级功能

## 🛠️ 开发和构建

### 环境要求
- Python 3.7+
- 依赖包：`pyperclip`, `pyinstaller`, `keyboard`

### 安装依赖
```bash
pip install -r requirements.txt
```

### 构建应用
```bash
# Windows 平台
python build-cross-platform.py

# macOS 平台（需要在macOS系统上运行）
python build-macos.py

# Linux 平台（需要在Linux系统上运行）
python build-linux.py
```

详细的跨平台打包说明请参考：[跨平台打包说明.md](跨平台打包说明.md)

### 项目结构
```
cpl/
├── clipboard_helper.py          # 主程序
├── build-cross-platform.py     # Windows构建脚本
├── build-macos.py              # macOS构建脚本
├── build-linux.py              # Linux构建脚本
├── requirements.txt            # 依赖包列表
├── README.md                   # 项目说明
├── 跨平台打包说明.md            # 详细打包说明
├── test_basic_functionality.py # 功能测试脚本
├── assets/                     # 资源文件
│   ├── icon.ico               # Windows图标
│   ├── icon.png               # 通用图标
│   └── icon.svg               # 矢量图标
└── dist/                       # 构建输出目录
    ├── windows/               # Windows版本
    ├── macos/                 # macOS版本
    └── linux/                 # Linux版本
```

## 📊 版本对比

| 特性 | 免费版 | 付费版 |
|------|--------|--------|
| 剪贴板监听 | ✅ | ✅ |
| 历史记录数量 | 5条 | 无限 |
| 自动切换粘贴 | ✅ | ✅ |
| 全局快捷键 | ✅ | ✅ |
| 后台运行 | ✅ | ✅ |
| 技术支持 | 基础 | 优先 |

## 🔧 技术细节

### 架构设计
- **GUI框架**：Tkinter（Python标准库）
- **剪贴板处理**：pyperclip库
- **全局快捷键**：keyboard库
- **数据存储**：JSON格式本地文件
- **打包工具**：PyInstaller

### 性能特点
- **文件大小**：约10-15MB
- **内存占用**：20-50MB
- **启动时间**：1-3秒
- **CPU占用**：极低（后台监听）

### 兼容性
- **Windows**：Windows 10+
- **macOS**：macOS 10.14+
- **Linux**：主流发行版（Ubuntu 18.04+, CentOS 7+等）

## 📝 更新日志

### v1.0.0 (2024-01-07)
- ✅ 初始版本发布
- ✅ 基础剪贴板功能
- ✅ 自动切换粘贴
- ✅ 全局快捷键支持
- ✅ 付费激活系统
- ✅ 跨平台支持

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

## 📞 联系方式

- 邮箱：support@clipboard-helper.com
- QQ群：123456789

---

**剪贴板助手** - 让复制粘贴更高效！
