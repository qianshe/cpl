#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
跨平台剪贴板助手打包脚本
支持Windows、macOS、Linux
"""

import subprocess
import sys
import os
import shutil
import platform
from pathlib import Path

def get_platform_info():
    """获取平台信息"""
    system = platform.system().lower()
    machine = platform.machine().lower()
    
    if system == "windows":
        return "windows", "exe"
    elif system == "darwin":
        return "macos", "app"
    elif system == "linux":
        return "linux", "bin"
    else:
        return "unknown", "bin"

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

def build_for_platform(platform_name, file_ext):
    """为特定平台打包"""
    print(f"\n🚀 开始打包 {platform_name} 版本...")
    
    # 根据平台设置不同的参数
    if platform_name == "windows":
        app_name = "cpl"
        dist_dir = "dist/windows"
        extra_args = ["--windowed"]  # Windows无控制台
    elif platform_name == "macos":
        app_name = "ClipboardHelper"
        dist_dir = "dist/macos"
        extra_args = ["--windowed"]  # macOS应用包
    else:  # Linux
        app_name = "clipboard-helper"
        dist_dir = "dist/linux"
        extra_args = []  # Linux可以有控制台
    
    # 检查图标文件
    ico_path = os.path.abspath("assets/icon.ico")
    png_path = os.path.abspath("assets/icon.png")
    icon_args = []

    if os.path.exists(ico_path):
        icon_args = ["--icon", ico_path]
        print(f"✓ 使用ICO图标文件: {ico_path}")
    elif os.path.exists(png_path):
        # 如果只有PNG，先转换为ICO
        try:
            from PIL import Image
            img = Image.open(png_path)
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
            sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
            img.save(ico_path, format='ICO', sizes=sizes)
            icon_args = ["--icon", ico_path]
            print(f"✓ PNG转换为ICO成功: {png_path} -> {ico_path}")
        except Exception as e:
            print(f"⚠️ PNG转ICO失败: {e}，使用默认图标")
    else:
        print("⚠️ 图标文件不存在，使用默认图标")

    # PyInstaller命令参数
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",  # 打包成单个文件
        "--name", app_name,  # 可执行文件名
        "--distpath", dist_dir,  # 输出目录
        "--workpath", f"build/{platform_name}-temp",  # 临时目录
        "--specpath", "build",  # spec文件目录
        "--clean",  # 清理临时文件
    ] + extra_args + icon_args + ["clipboard_helper.py"]
    
    try:
        subprocess.check_call(cmd)
        print(f"✓ {platform_name} 版本打包完成")
        return True, dist_dir, app_name
    except subprocess.CalledProcessError as e:
        print(f"✗ {platform_name} 版本打包失败: {e}")
        return False, None, None

def get_file_size(file_path):
    """获取文件大小"""
    try:
        if os.path.isfile(file_path):
            return os.path.getsize(file_path)
        elif os.path.isdir(file_path):
            # 对于macOS的.app包，计算整个目录大小
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(file_path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    total_size += os.path.getsize(filepath)
            return total_size
        return 0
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

def create_platform_readme(dist_dir, platform_name, app_name):
    """创建平台特定的说明文件"""
    if platform_name == "windows":
        readme_content = """剪贴板助手 - Windows版

使用方法：
1. 双击"剪贴板助手.exe"启动程序
2. 程序会在系统托盘中运行
3. 复制任何文本，会自动保存到历史记录
4. 连续Ctrl+V（5秒内）会移除已粘贴记录并粘贴下一条
5. 全局快捷键 Ctrl+Alt+C 可切换工具开关

系统要求：
- Windows 10 或更高版本
- 至少 50MB 可用磁盘空间

注意事项：
- 首次启动可能需要几秒钟
- 关闭窗口不会退出程序
- 要完全退出，请右键托盘图标选择"退出程序"
"""
    elif platform_name == "macos":
        readme_content = """剪贴板助手 - macOS版

使用方法：
1. 双击"ClipboardHelper.app"启动程序
2. 程序会在菜单栏中运行
3. 复制任何文本，会自动保存到历史记录
4. 连续Ctrl+V（5秒内）会移除已粘贴记录并粘贴下一条
5. 全局快捷键 Cmd+Alt+C 可切换工具开关

系统要求：
- macOS 10.14 或更高版本
- 至少 50MB 可用磁盘空间

注意事项：
- 首次启动可能需要允许辅助功能权限
- 关闭窗口不会退出程序
- 要完全退出，请在菜单栏中选择"退出程序"
"""
    else:  # Linux
        readme_content = """剪贴板助手 - Linux版

使用方法：
1. 在终端中运行 ./clipboard-helper 或双击启动
2. 程序会在系统托盘中运行（如果支持）
3. 复制任何文本，会自动保存到历史记录
4. 连续Ctrl+V（5秒内）会移除已粘贴记录并粘贴下一条
5. 全局快捷键 Ctrl+Alt+C 可切换工具开关

系统要求：
- Linux发行版（Ubuntu 18.04+, CentOS 7+等）
- Python 3.7+ （通常已包含在打包文件中）
- X11 或 Wayland 桌面环境
- 至少 50MB 可用磁盘空间

注意事项：
- 可能需要安装 xclip 或 xsel 工具
- 某些发行版可能需要额外的权限设置
- 关闭窗口不会退出程序
"""
    
    readme_path = Path(dist_dir) / "使用说明.txt"
    try:
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        print(f"✓ 创建 {platform_name} 使用说明")
    except Exception as e:
        print(f"✗ 创建说明文件失败: {e}")

def create_install_script(dist_dir, platform_name, app_name):
    """创建安装脚本"""
    if platform_name == "linux":
        # 为Linux创建安装脚本
        install_script = f"""#!/bin/bash
# 剪贴板助手安装脚本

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

# 创建安装目录
mkdir -p "$INSTALL_DIR"

# 复制文件
cp "$APP_NAME" "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/$APP_NAME"

# 创建符号链接
ln -sf "$INSTALL_DIR/$APP_NAME" "$BIN_LINK"

# 创建桌面文件
cat > "$DESKTOP_FILE" << EOF
[Desktop Entry]
Name=剪贴板助手
Comment=轻量级剪贴板历史记录工具
Exec=$INSTALL_DIR/$APP_NAME
Icon=accessories-text-editor
Terminal=false
Type=Application
Categories=Utility;
EOF

echo "安装完成！"
echo "您可以通过以下方式启动："
echo "1. 在终端中输入: clipboard-helper"
echo "2. 在应用程序菜单中找到'剪贴板助手'"
"""
        
        script_path = Path(dist_dir) / "install.sh"
        try:
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(install_script)
            os.chmod(script_path, 0o755)  # 设置可执行权限
            print("✓ 创建Linux安装脚本")
        except Exception as e:
            print(f"✗ 创建安装脚本失败: {e}")

def analyze_result(dist_dir, platform_name, app_name):
    """分析打包结果"""
    if platform_name == "macos":
        app_path = Path(dist_dir) / f"{app_name}.app"
    else:
        app_path = Path(dist_dir) / f"{app_name}{'.exe' if platform_name == 'windows' else ''}"
    
    if app_path.exists():
        size = get_file_size(app_path)
        print(f"\n✅ {platform_name.title()} 版打包完成！")
        print(f"📍 输出目录: {dist_dir}")
        print(f"📊 文件大小: {format_size(size)}")
        print(f"🎉 可以运行 '{app_path}' 来测试应用")
        return True
    else:
        print(f"\n❌ {platform_name.title()} 版打包失败，未找到可执行文件")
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
    print("🌍 跨平台剪贴板助手打包工具\n")
    
    # 检查Python版本
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 7):
        print("❌ 需要Python 3.7或更高版本")
        return False
    
    print(f"✓ Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # 获取当前平台信息
    platform_name, file_ext = get_platform_info()
    print(f"✓ 当前平台: {platform_name}")
    
    # 安装依赖
    if not install_requirements():
        return False
    
    # 打包应用
    success, dist_dir, app_name = build_for_platform(platform_name, file_ext)
    if not success:
        return False
    
    # 创建说明文件
    create_platform_readme(dist_dir, platform_name, app_name)
    
    # 创建安装脚本（仅Linux）
    if platform_name == "linux":
        create_install_script(dist_dir, platform_name, app_name)
    
    # 分析结果
    success = analyze_result(dist_dir, platform_name, app_name)
    
    # 清理临时文件
    clean_temp_files()
    
    if success:
        print(f"\n🎉 {platform_name.title()} 版本打包完成！")
        print(f"\n📋 功能特点:")
        print(f"- ✓ 轻量级设计（约10-15MB）")
        print(f"- ✓ 跨平台支持")
        print(f"- ✓ 全局快捷键支持")
        print(f"- ✓ 付费激活功能")
        print(f"- ✓ 原生界面")
    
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
