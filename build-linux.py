#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Linux专用打包脚本
需要在Linux环境下运行
"""

import subprocess
import sys
import os
import shutil
import platform
from pathlib import Path

def check_linux_environment():
    """检查是否在Linux环境下运行"""
    if platform.system() != "Linux":
        print("❌ 此脚本只能在Linux环境下运行")
        print("💡 请在Linux系统上运行此脚本")
        return False
    return True

def install_requirements():
    """安装依赖包"""
    print("📦 安装Python依赖包...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ 依赖包安装完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ 依赖包安装失败: {e}")
        return False

def install_system_dependencies():
    """安装系统依赖"""
    print("📦 检查系统依赖...")
    
    # 检查常用的剪贴板工具
    clipboard_tools = ["xclip", "xsel"]
    missing_tools = []
    
    for tool in clipboard_tools:
        try:
            subprocess.check_output(["which", tool], stderr=subprocess.DEVNULL)
            print(f"✓ {tool} 已安装")
        except subprocess.CalledProcessError:
            missing_tools.append(tool)
    
    if missing_tools:
        print(f"⚠️ 缺少剪贴板工具: {missing_tools}")
        print("💡 建议安装: sudo apt-get install xclip xsel (Ubuntu/Debian)")
        print("💡 或: sudo yum install xclip xsel (CentOS/RHEL)")
        print("💡 或: sudo pacman -S xclip xsel (Arch Linux)")

def build_linux_app():
    """构建Linux应用"""
    print("\n🚀 开始打包 Linux 版本...")
    
    app_name = "clipboard-helper"
    dist_dir = "dist/linux"
    
    # 确保输出目录存在
    Path(dist_dir).mkdir(parents=True, exist_ok=True)
    
    # 检查图标文件
    icon_path = os.path.abspath("assets/icon.png")
    icon_args = []

    if os.path.exists(icon_path):
        icon_args = ["--icon", icon_path]
        print(f"✓ 使用PNG图标文件: {icon_path}")
    else:
        print("⚠️ 图标文件不存在，使用默认图标")

    # PyInstaller命令参数
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",  # 打包成单个文件
        "--name", app_name,  # 可执行文件名
        "--distpath", dist_dir,  # 输出目录
        "--workpath", "build/linux-temp",  # 临时目录
        "--specpath", "build",  # spec文件目录
        "--clean",  # 清理临时文件
    ] + icon_args + ["clipboard_helper.py"]
    
    try:
        subprocess.check_call(cmd)
        print(f"✓ Linux 版本打包完成")
        return True, dist_dir, app_name
    except subprocess.CalledProcessError as e:
        print(f"✗ Linux 版本打包失败: {e}")
        return False, None, None

def create_linux_readme(dist_dir, app_name):
    """创建Linux使用说明"""
    readme_content = f"""剪贴板助手 - Linux版

使用方法：
1. 在终端中运行 ./{app_name} 或双击启动
2. 程序会在系统托盘中运行（如果支持）
3. 复制任何文本，会自动保存到历史记录
4. 按 Ctrl+Shift+V 进入历史模式
5. 在历史模式下，连续按 Ctrl+V 按顺序粘贴记录
6. 全局快捷键 Ctrl+Alt+C 可切换工具开关

系统要求：
- Linux发行版（Ubuntu 18.04+, CentOS 7+等）
- Python 3.7+ （通常已包含在打包文件中）
- X11 或 Wayland 桌面环境
- 至少 50MB 可用磁盘空间

依赖工具：
- xclip 或 xsel （用于剪贴板操作）
- 安装命令：
  Ubuntu/Debian: sudo apt-get install xclip xsel
  CentOS/RHEL:   sudo yum install xclip xsel
  Arch Linux:    sudo pacman -S xclip xsel

注意事项：
- 某些发行版可能需要额外的权限设置
- 如果全局快捷键不工作，请检查桌面环境的快捷键冲突
- 关闭窗口不会退出程序
- 要完全退出，请右键托盘图标选择"退出程序"

权限问题：
- 如果程序无法启动，请检查可执行权限：chmod +x {app_name}
- 如果无法访问剪贴板，请确保安装了 xclip 或 xsel
- 某些发行版可能需要将用户添加到特定组

故障排除：
1. 无法启动：
   - 检查可执行权限
   - 运行 ldd {app_name} 检查依赖库
   
2. 剪贴板不工作：
   - 安装 xclip: sudo apt-get install xclip
   - 检查 $DISPLAY 环境变量
   
3. 全局快捷键不工作：
   - 检查桌面环境快捷键设置
   - 某些发行版可能需要额外配置

支持的发行版：
- Ubuntu 18.04+
- Debian 10+
- CentOS 7+
- Fedora 30+
- Arch Linux
- openSUSE Leap 15+
"""
    
    readme_path = Path(dist_dir) / "使用说明.txt"
    try:
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        print(f"✓ 创建 Linux 使用说明")
    except Exception as e:
        print(f"✗ 创建说明文件失败: {e}")

def create_linux_install_script(dist_dir, app_name):
    """创建Linux安装脚本"""
    install_script = f"""#!/bin/bash
# 剪贴板助手 Linux 安装脚本

APP_NAME="{app_name}"
INSTALL_DIR="/opt/clipboard-helper"
DESKTOP_FILE="/usr/share/applications/clipboard-helper.desktop"
BIN_LINK="/usr/local/bin/clipboard-helper"

echo "正在安装剪贴板助手..."

# 检查权限
if [ "$EUID" -ne 0 ]; then
    echo "请使用 sudo 运行此脚本"
    exit 1
fi

# 检查应用文件
if [ ! -f "$APP_NAME" ]; then
    echo "错误：找不到 $APP_NAME"
    exit 1
fi

# 创建安装目录
echo "创建安装目录..."
mkdir -p "$INSTALL_DIR"

# 复制文件
echo "复制应用文件..."
cp "$APP_NAME" "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/$APP_NAME"

# 创建符号链接
echo "创建命令行链接..."
ln -sf "$INSTALL_DIR/$APP_NAME" "$BIN_LINK"

# 创建桌面文件
echo "创建桌面快捷方式..."
cat > "$DESKTOP_FILE" << EOF
[Desktop Entry]
Name=剪贴板助手
Name[en]=Clipboard Helper
Comment=轻量级剪贴板历史记录工具
Comment[en]=Lightweight clipboard history tool
Exec=$INSTALL_DIR/$APP_NAME
Icon=accessories-text-editor
Terminal=false
Type=Application
Categories=Utility;Office;
Keywords=clipboard;history;copy;paste;
StartupNotify=true
EOF

# 更新桌面数据库
if command -v update-desktop-database >/dev/null 2>&1; then
    echo "更新桌面数据库..."
    update-desktop-database /usr/share/applications/
fi

echo ""
echo "✓ 安装完成！"
echo ""
echo "使用方法："
echo "1. 在终端中输入: clipboard-helper"
echo "2. 在应用程序菜单中找到'剪贴板助手'"
echo "3. 或直接运行: $INSTALL_DIR/$APP_NAME"
echo ""
echo "依赖检查："

# 检查剪贴板工具
if command -v xclip >/dev/null 2>&1; then
    echo "✓ xclip 已安装"
elif command -v xsel >/dev/null 2>&1; then
    echo "✓ xsel 已安装"
else
    echo "⚠️  建议安装剪贴板工具："
    echo "   Ubuntu/Debian: sudo apt-get install xclip"
    echo "   CentOS/RHEL:   sudo yum install xclip"
    echo "   Arch Linux:    sudo pacman -S xclip"
fi

echo ""
echo "🎉 享受使用剪贴板助手！"
"""
    
    script_path = Path(dist_dir) / "install.sh"
    try:
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(install_script)
        os.chmod(script_path, 0o755)  # 设置可执行权限
        print("✓ 创建Linux安装脚本")
    except Exception as e:
        print(f"✗ 创建安装脚本失败: {e}")

def create_uninstall_script(dist_dir):
    """创建卸载脚本"""
    uninstall_script = """#!/bin/bash
# 剪贴板助手卸载脚本

INSTALL_DIR="/opt/clipboard-helper"
DESKTOP_FILE="/usr/share/applications/clipboard-helper.desktop"
BIN_LINK="/usr/local/bin/clipboard-helper"

echo "正在卸载剪贴板助手..."

# 检查权限
if [ "$EUID" -ne 0 ]; then
    echo "请使用 sudo 运行此脚本"
    exit 1
fi

# 停止运行中的进程
echo "停止运行中的进程..."
pkill -f clipboard-helper 2>/dev/null || true

# 删除文件
echo "删除应用文件..."
rm -rf "$INSTALL_DIR"
rm -f "$BIN_LINK"
rm -f "$DESKTOP_FILE"

# 更新桌面数据库
if command -v update-desktop-database >/dev/null 2>&1; then
    echo "更新桌面数据库..."
    update-desktop-database /usr/share/applications/
fi

echo ""
echo "✓ 卸载完成！"
echo "用户数据保存在 ~/.clipboard-helper-data/ 目录中"
echo "如需完全清理，请手动删除该目录"
"""
    
    script_path = Path(dist_dir) / "uninstall.sh"
    try:
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(uninstall_script)
        os.chmod(script_path, 0o755)  # 设置可执行权限
        print("✓ 创建Linux卸载脚本")
    except Exception as e:
        print(f"✗ 创建卸载脚本失败: {e}")

def get_file_size(file_path):
    """获取文件大小"""
    try:
        return os.path.getsize(file_path)
    except:
        return 0

def format_size(bytes_size):
    """格式化文件大小"""
    units = ['B', 'KB', 'MB', 'GB']
    size = float(bytes_size)
    unit_index = 0
    
    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1
    
    return f"{size:.1f} {units[unit_index]}"

def analyze_result(dist_dir, app_name):
    """分析打包结果"""
    app_path = Path(dist_dir) / app_name
    
    if app_path.exists():
        size = get_file_size(app_path)
        print(f"\n✅ Linux 版打包完成！")
        print(f"📍 输出目录: {dist_dir}")
        print(f"📊 文件大小: {format_size(size)}")
        print(f"🎉 可以运行 './{app_path}' 来测试应用")
        return True
    else:
        print(f"\n❌ Linux 版打包失败，未找到可执行文件")
        return False

def clean_temp_files():
    """清理临时文件"""
    print("\n🧹 清理临时文件...")
    
    temp_dirs = ["build", "__pycache__"]
    for temp_dir in temp_dirs:
        if os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir)
                print(f"✓ 清理 {temp_dir}")
            except Exception as e:
                print(f"✗ 清理 {temp_dir} 失败: {e}")

def main():
    """主函数"""
    print("🐧 Linux剪贴板助手打包工具\n")
    
    # 检查Linux环境
    if not check_linux_environment():
        return False
    
    # 检查Python版本
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 7):
        print("❌ 需要Python 3.7或更高版本")
        return False
    
    print(f"✓ Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
    print(f"✓ 当前平台: Linux")
    
    # 检查系统依赖
    install_system_dependencies()
    
    # 安装Python依赖
    if not install_requirements():
        return False
    
    # 打包应用
    success, dist_dir, app_name = build_linux_app()
    if not success:
        return False
    
    # 创建说明文件
    create_linux_readme(dist_dir, app_name)
    
    # 创建安装脚本
    create_linux_install_script(dist_dir, app_name)
    
    # 创建卸载脚本
    create_uninstall_script(dist_dir)
    
    # 分析结果
    success = analyze_result(dist_dir, app_name)
    
    # 清理临时文件
    clean_temp_files()
    
    if success:
        print(f"\n🎉 Linux 版本打包完成！")
        print(f"\n📋 功能特点:")
        print(f"- ✓ 原生Linux可执行文件")
        print(f"- ✓ 系统托盘集成")
        print(f"- ✓ 全局快捷键支持")
        print(f"- ✓ 桌面环境集成")
        print(f"- ✓ 完整的安装/卸载脚本")
    
    return success

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n🎉 打包完成！")
        else:
            print("\n❌ 打包失败！")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断操作")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        sys.exit(1)
