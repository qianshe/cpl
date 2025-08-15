#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
macOS专用打包脚本
需要在macOS环境下运行
"""

import subprocess
import sys
import os
import shutil
import platform
from pathlib import Path

def check_macos_environment():
    """检查是否在macOS环境下运行"""
    if platform.system() != "Darwin":
        print("❌ 此脚本只能在macOS环境下运行")
        print("💡 请在macOS系统上运行此脚本")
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

def build_macos_app():
    """构建macOS应用"""
    print("\n🚀 开始打包 macOS 版本...")
    
    app_name = "ClipboardHelper"
    dist_dir = "dist/macos"
    
    # 确保输出目录存在
    Path(dist_dir).mkdir(parents=True, exist_ok=True)
    
    # 检查图标文件
    icon_path = os.path.abspath("assets/icon.png")
    icns_path = os.path.abspath("assets/icon.icns")
    icon_args = []

    # 如果有PNG图标，转换为ICNS
    if os.path.exists(icon_path) and not os.path.exists(icns_path):
        try:
            print("🔄 转换PNG图标为ICNS格式...")
            # 使用sips命令转换（macOS内置工具）
            subprocess.check_call([
                "sips", "-s", "format", "icns", 
                icon_path, "--out", icns_path
            ])
            print(f"✓ 图标转换成功: {icns_path}")
        except subprocess.CalledProcessError as e:
            print(f"⚠️ 图标转换失败: {e}，使用默认图标")

    if os.path.exists(icns_path):
        icon_args = ["--icon", icns_path]
        print(f"✓ 使用ICNS图标文件: {icns_path}")
    else:
        print("⚠️ 图标文件不存在，使用默认图标")

    # PyInstaller命令参数
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",  # 打包成单个文件
        "--windowed",  # macOS应用包，无控制台
        "--name", app_name,  # 应用名称
        "--distpath", dist_dir,  # 输出目录
        "--workpath", "build/macos-temp",  # 临时目录
        "--specpath", "build",  # spec文件目录
        "--clean",  # 清理临时文件
        "--osx-bundle-identifier", "com.clipboard.helper",  # Bundle ID
    ] + icon_args + ["clipboard_helper.py"]
    
    try:
        subprocess.check_call(cmd)
        print(f"✓ macOS 版本打包完成")
        return True, dist_dir, app_name
    except subprocess.CalledProcessError as e:
        print(f"✗ macOS 版本打包失败: {e}")
        return False, None, None

def create_macos_readme(dist_dir, app_name):
    """创建macOS使用说明"""
    readme_content = f"""剪贴板助手 - macOS版

使用方法：
1. 双击"{app_name}.app"启动程序
2. 程序会在菜单栏中运行
3. 复制任何文本，会自动保存到历史记录
4. 按 Cmd+Shift+V 进入历史模式
5. 在历史模式下，连续按 Cmd+V 按顺序粘贴记录
6. 全局快捷键 Cmd+Alt+C 可切换工具开关

系统要求：
- macOS 10.14 或更高版本
- 至少 50MB 可用磁盘空间

注意事项：
- 首次启动可能需要允许辅助功能权限
- 在"系统偏好设置" > "安全性与隐私" > "辅助功能"中添加应用
- 关闭窗口不会退出程序
- 要完全退出，请在菜单栏中选择"退出程序"

安装方法：
1. 将 {app_name}.app 拖拽到"应用程序"文件夹
2. 首次运行时，可能需要右键点击选择"打开"
3. 如果系统阻止运行，请在"系统偏好设置" > "安全性与隐私"中允许

权限设置：
- 辅助功能权限：用于全局快捷键监听
- 可访问性权限：用于剪贴板操作
"""
    
    readme_path = Path(dist_dir) / "使用说明.txt"
    try:
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        print(f"✓ 创建 macOS 使用说明")
    except Exception as e:
        print(f"✗ 创建说明文件失败: {e}")

def create_macos_install_script(dist_dir, app_name):
    """创建macOS安装脚本"""
    install_script = f"""#!/bin/bash
# 剪贴板助手 macOS 安装脚本

APP_NAME="{app_name}.app"
INSTALL_DIR="/Applications"

echo "正在安装剪贴板助手到应用程序文件夹..."

# 检查应用是否存在
if [ ! -d "$APP_NAME" ]; then
    echo "错误：找不到 $APP_NAME"
    exit 1
fi

# 复制到应用程序文件夹
echo "复制应用到 $INSTALL_DIR..."
cp -R "$APP_NAME" "$INSTALL_DIR/"

if [ $? -eq 0 ]; then
    echo "✓ 安装完成！"
    echo ""
    echo "使用方法："
    echo "1. 在启动台或应用程序文件夹中找到'剪贴板助手'"
    echo "2. 双击启动应用"
    echo "3. 首次运行可能需要授予辅助功能权限"
    echo ""
    echo "权限设置："
    echo "- 打开'系统偏好设置' > '安全性与隐私' > '辅助功能'"
    echo "- 点击锁图标解锁设置"
    echo "- 添加'剪贴板助手'到允许列表"
    echo ""
    echo "🎉 享受使用剪贴板助手！"
else
    echo "✗ 安装失败"
    exit 1
fi
"""
    
    script_path = Path(dist_dir) / "install.sh"
    try:
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(install_script)
        os.chmod(script_path, 0o755)  # 设置可执行权限
        print("✓ 创建macOS安装脚本")
    except Exception as e:
        print(f"✗ 创建安装脚本失败: {e}")

def get_file_size(file_path):
    """获取文件大小"""
    try:
        if os.path.isfile(file_path):
            return os.path.getsize(file_path)
        elif os.path.isdir(file_path):
            # 对于.app包，计算整个目录大小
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

def analyze_result(dist_dir, app_name):
    """分析打包结果"""
    app_path = Path(dist_dir) / f"{app_name}.app"
    
    if app_path.exists():
        size = get_file_size(app_path)
        print(f"\n✅ macOS 版打包完成！")
        print(f"📍 输出目录: {dist_dir}")
        print(f"📊 应用大小: {format_size(size)}")
        print(f"🎉 可以运行 'open {app_path}' 来测试应用")
        return True
    else:
        print(f"\n❌ macOS 版打包失败，未找到应用包")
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
    print("🍎 macOS剪贴板助手打包工具\n")
    
    # 检查macOS环境
    if not check_macos_environment():
        return False
    
    # 检查Python版本
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 7):
        print("❌ 需要Python 3.7或更高版本")
        return False
    
    print(f"✓ Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
    print(f"✓ 当前平台: macOS")
    
    # 安装依赖
    if not install_requirements():
        return False
    
    # 打包应用
    success, dist_dir, app_name = build_macos_app()
    if not success:
        return False
    
    # 创建说明文件
    create_macos_readme(dist_dir, app_name)
    
    # 创建安装脚本
    create_macos_install_script(dist_dir, app_name)
    
    # 分析结果
    success = analyze_result(dist_dir, app_name)
    
    # 清理临时文件
    clean_temp_files()
    
    if success:
        print(f"\n🎉 macOS 版本打包完成！")
        print(f"\n📋 功能特点:")
        print(f"- ✓ 原生macOS应用包")
        print(f"- ✓ 菜单栏集成")
        print(f"- ✓ 全局快捷键支持")
        print(f"- ✓ 辅助功能权限管理")
        print(f"- ✓ 系统原生界面")
    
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