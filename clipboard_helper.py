#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
剪贴板助手 - Python版本
轻量级剪贴板历史记录工具
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import pyperclip
import json
import os
import threading
import time
from pathlib import Path
import sys
import platform
from datetime import datetime

# 尝试导入全局快捷键库
try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False
    print("keyboard库未安装，全局快捷键功能将不可用")

# 尝试导入系统托盘库
try:
    import pystray
    from PIL import Image, ImageDraw
    TRAY_AVAILABLE = True
except ImportError:
    TRAY_AVAILABLE = False
    print("pystray库未安装，系统托盘功能将不可用")

class ClipboardMonitor:
    """系统级剪贴板监听器 - 监听所有复制操作"""

    def __init__(self, callback, interval=0.3):
        """
        初始化剪贴板监听器

        Args:
            callback: 检测到新内容时的回调函数，接收参数(content, source)
            interval: 监听间隔（秒），默认300ms
        """
        self.callback = callback
        self.interval = interval
        self.min_interval = 0.1  # 最小间隔100ms
        self.max_interval = 2.0  # 最大间隔2秒
        self.adaptive_interval = True  # 启用自适应间隔

        self.running = False
        self.thread = None
        self.last_content = ""
        self.last_check_time = 0
        self.consecutive_same_count = 0  # 连续相同内容计数
        self.total_checks = 0
        self.content_changes = 0
        self.max_content_size = 10 * 1024 * 1024  # 10MB限制

        # 性能统计
        self.stats = {
            'total_checks': 0,
            'content_changes': 0,
            'errors': 0,
            'start_time': None,
            'last_change_time': None
        }

        print("🔍 剪贴板监听器已初始化")
        print(f"   - 监听间隔: {interval}s")
        print(f"   - 自适应间隔: {'启用' if self.adaptive_interval else '禁用'}")
        print(f"   - 内容大小限制: {self.max_content_size // (1024*1024)}MB")

    def start(self):
        """启动监听器"""
        if self.running:
            print("⚠️ 剪贴板监听器已在运行")
            return

        self.running = True
        self.stats['start_time'] = datetime.now()
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()
        print("🚀 剪贴板监听器已启动")

    def stop(self):
        """停止监听器"""
        if not self.running:
            return

        self.running = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=1.0)

        print("🛑 剪贴板监听器已停止")
        self._print_stats()

    def _monitor_loop(self):
        """监听循环"""
        print("🔄 开始监听剪贴板变化...")

        # 初始化当前剪贴板内容
        try:
            self.last_content = pyperclip.paste() or ""
        except Exception as e:
            print(f"⚠️ 初始化剪贴板内容失败: {e}")
            self.last_content = ""

        while self.running:
            try:
                current_time = time.time()
                self.stats['total_checks'] += 1

                # 获取当前剪贴板内容
                current_content = pyperclip.paste() or ""

                # 检查内容是否变化
                if current_content != self.last_content:
                    self._handle_content_change(current_content)
                    self.consecutive_same_count = 0
                else:
                    self.consecutive_same_count += 1

                # 自适应间隔调整
                if self.adaptive_interval:
                    self._adjust_interval()

                self.last_check_time = current_time
                time.sleep(self.interval)

            except Exception as e:
                self.stats['errors'] += 1
                print(f"❌ 剪贴板监听错误: {e}")
                time.sleep(self.interval * 2)  # 错误时延长间隔

    def _handle_content_change(self, content):
        """处理剪贴板内容变化"""
        # 内容验证
        if not content or not content.strip():
            return

        # 大小限制检查
        if len(content.encode('utf-8')) > self.max_content_size:
            print(f"⚠️ 剪贴板内容过大，跳过 ({len(content.encode('utf-8')) // (1024*1024)}MB)")
            return

        # 更新统计
        self.stats['content_changes'] += 1
        self.stats['last_change_time'] = datetime.now()

        # 更新最后内容
        self.last_content = content

        # 调用回调函数
        try:
            print(f"📋 检测到剪贴板变化: {content[:50]}{'...' if len(content) > 50 else ''}")
            self.callback(content, "system_monitor")
        except Exception as e:
            print(f"❌ 回调函数执行失败: {e}")

    def _adjust_interval(self):
        """自适应调整监听间隔"""
        if self.consecutive_same_count > 20:  # 20次无变化
            # 逐渐增加间隔
            self.interval = min(self.interval * 1.1, self.max_interval)
        elif self.consecutive_same_count < 5:  # 最近有变化
            # 逐渐减少间隔
            self.interval = max(self.interval * 0.9, self.min_interval)

    def _print_stats(self):
        """打印统计信息"""
        if self.stats['start_time']:
            duration = datetime.now() - self.stats['start_time']
            print(f"📊 剪贴板监听统计:")
            print(f"   - 运行时间: {duration}")
            print(f"   - 总检查次数: {self.stats['total_checks']}")
            print(f"   - 内容变化次数: {self.stats['content_changes']}")
            print(f"   - 错误次数: {self.stats['errors']}")
            if self.stats['total_checks'] > 0:
                print(f"   - 变化率: {self.stats['content_changes']/self.stats['total_checks']*100:.2f}%")

    def get_stats(self):
        """获取统计信息"""
        return self.stats.copy()

class ClipboardHelper:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("剪贴板助手")
        self.root.geometry("650x550")
        self.root.resizable(True, True)
        
        # 设置窗口图标
        try:
            # 优先使用SVG图标，如果不支持则使用PNG
            svg_path = Path(__file__).parent / "assets" / "icon.svg"
            png_path = Path(__file__).parent / "assets" / "icon.png"

            icon_to_use = None
            if svg_path.exists():
                try:
                    # 尝试将SVG转换为PNG
                    import cairosvg
                    from PIL import Image
                    import io

                    # 将SVG转换为PNG数据
                    png_data = cairosvg.svg2png(url=str(svg_path), output_width=32, output_height=32)
                    img = Image.open(io.BytesIO(png_data))
                    icon_to_use = img
                    print("使用SVG图标（已转换为PNG）")
                except ImportError:
                    print("cairosvg未安装，尝试使用PNG图标")
                    if png_path.exists():
                        from PIL import Image
                        icon_to_use = Image.open(png_path)
                        print("使用PNG图标")
                except Exception as e:
                    print(f"SVG转换失败: {e}，尝试使用PNG图标")
                    if png_path.exists():
                        from PIL import Image
                        icon_to_use = Image.open(png_path)
                        print("使用PNG图标")
            elif png_path.exists():
                from PIL import Image
                icon_to_use = Image.open(png_path)
                print("使用PNG图标")

            if icon_to_use:
                # 创建临时ICO文件
                ico_path = Path(__file__).parent / "temp_icon.ico"
                icon_to_use.save(ico_path, format='ICO', sizes=[(32, 32)])
                self.root.iconbitmap(ico_path)
                print("窗口图标设置成功")
            else:
                print("图标文件不存在，使用默认图标")
        except Exception as e:
            print(f"设置窗口图标失败: {e}")
        
        # 数据存储
        self.data_dir = Path.home() / "clipboard-helper-data"
        self.data_dir.mkdir(exist_ok=True)
        self.data_file = self.data_dir / "history.json"
        
        # 设置
        self.settings = {
            "paste_mode": "queue",  # queue: 队列模式, stack: 栈模式
            "max_items": 50,
            "tool_enabled": True,
            "is_activated": False,  # 是否已激活付费版
            "activation_code": "",  # 激活码
            "free_limit": 5,  # 免费版限制
            "monitor_interval": 0.3,  # 监听间隔（秒）
            "max_content_size": 10  # 最大内容大小（MB）
        }
        self.settings_file = self.data_dir / "settings.json"
        
        # 状态
        self.clipboard_history = []
        self.last_clipboard = ""
        self.monitoring = True
        self.tray_icon = None  # 系统托盘图标

        # 连续粘贴状态
        self.continuous_paste_mode = False  # 是否处于连续粘贴模式
        self.paste_contents = []  # 要粘贴的内容列表
        self.current_paste_index = 0  # 当前粘贴索引
        self.last_paste_content = ""  # 最后设置的粘贴内容
        self.paste_start_time = 0  # 粘贴开始时间

        # 剪贴板监听器
        self.clipboard_monitor = None
        
        # 加载数据
        self.load_settings()
        self.load_history()
        
        # 设置样式
        self.setup_styles()

        # 创建界面
        self.create_ui()
        
        # 启动监听系统
        print("🚀 剪贴板助手启动中...")
        self.start_monitoring()

        # 设置窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # 创建系统托盘
        self.create_system_tray()

        print("✅ 剪贴板助手启动完成！")
        print("💡 使用说明：")
        print("   - Ctrl+C: 复制并保存到历史记录")
        print("   - Ctrl+Shift+V: 进入/退出历史模式")
        print("   - 历史模式下 Ctrl+V: 按顺序粘贴记录")
        print("   - Ctrl+Alt+C: 切换工具开关")

    def setup_styles(self):
        """设置UI样式"""
        style = ttk.Style()
        style.theme_use('clam')  # 使用现代主题

        # 配置样式
        style.configure('Title.TLabel', font=('Microsoft YaHei UI', 18, 'bold'), foreground='#2c3e50')
        style.configure('Subtitle.TLabel', font=('Microsoft YaHei UI', 10), foreground='#34495e')
        style.configure('Status.TLabel', font=('Microsoft YaHei UI', 9), foreground='#7f8c8d')
        style.configure('Info.TLabel', font=('Microsoft YaHei UI', 9), foreground='#95a5a6')
        style.configure('Success.TLabel', font=('Microsoft YaHei UI', 9), foreground='#27ae60')
        style.configure('Warning.TLabel', font=('Microsoft YaHei UI', 9), foreground='#f39c12')
        style.configure('Error.TLabel', font=('Microsoft YaHei UI', 9), foreground='#e74c3c')

        # 按钮样式
        style.configure('Action.TButton', font=('Microsoft YaHei UI', 9))
        style.map('Action.TButton',
                 background=[('active', '#3498db'), ('pressed', '#2980b9')])

    def create_ui(self):
        """创建用户界面"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="25")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 标题区域
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky=(tk.W, tk.E))

        title_label = ttk.Label(title_frame, text="剪贴板助手", style='Title.TLabel')
        title_label.grid(row=0, column=0, sticky=tk.W)

        version_label = ttk.Label(title_frame, text="v1.0.0", style='Subtitle.TLabel')
        version_label.grid(row=0, column=1, sticky=tk.E)

        title_frame.columnconfigure(1, weight=1)

        # 状态区域
        status_frame = ttk.LabelFrame(main_frame, text="状态信息", padding="10")
        status_frame.grid(row=1, column=0, columnspan=2, pady=(0, 10), sticky=(tk.W, tk.E))

        self.status_label = ttk.Label(status_frame, text="0 条记录 | 监听中", style='Status.TLabel')
        self.status_label.grid(row=0, column=0, sticky=tk.W, pady=(0, 5))

        self.activation_label = ttk.Label(status_frame, text="免费版 (最多5条记录)", style='Warning.TLabel')
        self.activation_label.grid(row=1, column=0, sticky=tk.W)
        
        # 控制按钮区域
        button_frame = ttk.LabelFrame(main_frame, text="操作控制", padding="10")
        button_frame.grid(row=2, column=0, columnspan=2, pady=(0, 10), sticky=(tk.W, tk.E))

        # 第一行按钮
        self.toggle_btn = ttk.Button(button_frame, text="🔴 停止监听", command=self.toggle_monitoring, style='Action.TButton')
        self.toggle_btn.grid(row=0, column=0, padx=(0, 5), pady=(0, 5), sticky=(tk.W, tk.E))

        self.paste_btn = ttk.Button(button_frame, text="📋 连续粘贴", command=self.continuous_paste, style='Action.TButton')
        self.paste_btn.grid(row=0, column=1, padx=(5, 0), pady=(0, 5), sticky=(tk.W, tk.E))

        # 第二行按钮
        self.clear_btn = ttk.Button(button_frame, text="🗑️ 清空历史", command=self.clear_history, style='Action.TButton')
        self.clear_btn.grid(row=1, column=0, padx=(0, 5), pady=(5, 0), sticky=(tk.W, tk.E))

        self.activate_btn = ttk.Button(button_frame, text="💎 激活付费版", command=self.show_activation_dialog, style='Action.TButton')
        self.activate_btn.grid(row=1, column=1, padx=(5, 0), pady=(5, 0), sticky=(tk.W, tk.E))

        # 设置按钮列权重
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)

        # 粘贴模式选择区域
        mode_frame = ttk.LabelFrame(main_frame, text="粘贴模式", padding="10")
        mode_frame.grid(row=3, column=0, columnspan=2, pady=(0, 10), sticky=(tk.W, tk.E))

        self.mode_var = tk.StringVar(value=self.settings["paste_mode"])

        # 队列模式
        queue_frame = ttk.Frame(mode_frame)
        queue_frame.grid(row=0, column=0, padx=(0, 30), sticky=tk.W)

        self.queue_radio = ttk.Radiobutton(queue_frame, text="📥 队列模式", variable=self.mode_var, value="queue", command=self.on_mode_change)
        self.queue_radio.grid(row=0, column=0, sticky=tk.W)

        queue_desc = ttk.Label(queue_frame, text="先复制的先粘贴", style='Info.TLabel')
        queue_desc.grid(row=1, column=0, sticky=tk.W, padx=(20, 0))

        # 栈模式
        stack_frame = ttk.Frame(mode_frame)
        stack_frame.grid(row=0, column=1, sticky=tk.W)

        self.stack_radio = ttk.Radiobutton(stack_frame, text="📤 栈模式", variable=self.mode_var, value="stack", command=self.on_mode_change)
        self.stack_radio.grid(row=0, column=0, sticky=tk.W)

        stack_desc = ttk.Label(stack_frame, text="后复制的先粘贴", style='Info.TLabel')
        stack_desc.grid(row=1, column=0, sticky=tk.W, padx=(20, 0))

        # 历史记录区域
        history_frame = ttk.LabelFrame(main_frame, text="📝 历史记录", padding="10")
        history_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        # 创建列表框和滚动条
        list_frame = ttk.Frame(history_frame)
        list_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        self.history_listbox = tk.Listbox(list_frame, height=12, font=('Microsoft YaHei UI', 9),
                                         selectbackground='#3498db', selectforeground='white')
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.history_listbox.yview)
        self.history_listbox.configure(yscrollcommand=scrollbar.set)

        self.history_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # 移除双击事件，改用按钮粘贴

        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        history_frame.columnconfigure(0, weight=1)
        history_frame.rowconfigure(0, weight=1)
        
        # 使用说明区域
        info_frame = ttk.LabelFrame(main_frame, text="💡 使用说明", padding="8")
        info_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 0))

        info_text = "• 自动检测所有复制操作并保存到历史记录\n• 点击'连续粘贴'启动无感切换模式，自动顺位到下一项\n• 使用按钮控制监听的开启和关闭"
        info_label = ttk.Label(info_frame, text=info_text, style='Info.TLabel', justify=tk.LEFT)
        info_label.grid(row=0, column=0, sticky=tk.W)
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)  # 历史记录区域可扩展
        button_frame.columnconfigure(2, weight=1)
    
    def create_system_tray(self):
        """创建真正的系统托盘"""
        if not TRAY_AVAILABLE:
            print("pystray库不可用，使用简化托盘菜单")
            self.create_simple_tray_menu()
            return

        try:
            # 创建托盘图标
            svg_path = Path(__file__).parent / "assets" / "icon.svg"
            png_path = Path(__file__).parent / "assets" / "icon.png"

            icon_image = None
            if svg_path.exists():
                try:
                    # 尝试将SVG转换为PNG用于托盘图标
                    import cairosvg
                    import io

                    # 将SVG转换为PNG数据，托盘图标使用64x64
                    png_data = cairosvg.svg2png(url=str(svg_path), output_width=64, output_height=64)
                    icon_image = Image.open(io.BytesIO(png_data))
                    print("托盘图标使用SVG（已转换为PNG）")
                except ImportError:
                    print("cairosvg未安装，托盘图标使用PNG")
                    if png_path.exists():
                        icon_image = Image.open(png_path)
                except Exception as e:
                    print(f"SVG转换失败: {e}，托盘图标使用PNG")
                    if png_path.exists():
                        icon_image = Image.open(png_path)
            elif png_path.exists():
                icon_image = Image.open(png_path)
                print("托盘图标使用PNG")

            if not icon_image:
                # 创建简单的图标
                icon_image = Image.new('RGB', (64, 64), color='blue')
                draw = ImageDraw.Draw(icon_image)
                draw.text((10, 20), "CPL", fill='white')
                print("托盘图标使用默认图标")

            # 创建托盘菜单
            menu_items = [
                pystray.MenuItem("显示窗口", self.show_window, default=True),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("切换监听", self.toggle_monitoring, checked=lambda item: not self.settings["tool_enabled"]),
                pystray.MenuItem("清空历史", self.clear_history),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("退出程序", self.quit_app)
            ]

            # 创建托盘图标
            self.tray_icon = pystray.Icon(
                "clipboard_helper",
                icon_image,
                "剪贴板助手",
                menu=pystray.Menu(*menu_items)
            )

            # 在后台线程中运行托盘
            def run_tray():
                self.tray_icon.run()

            tray_thread = threading.Thread(target=run_tray, daemon=True)
            tray_thread.start()

            print("系统托盘已创建")

        except Exception as e:
            print(f"创建系统托盘失败: {e}")
            self.create_simple_tray_menu()

    def create_simple_tray_menu(self):
        """创建简化的托盘菜单（右键菜单）"""
        self.tray_menu = tk.Menu(self.root, tearoff=0)
        self.tray_menu.add_command(label="显示窗口", command=self.show_window)
        self.tray_menu.add_separator()
        self.tray_menu.add_command(label="切换监听", command=self.toggle_monitoring)
        self.tray_menu.add_command(label="清空历史", command=self.clear_history)
        self.tray_menu.add_separator()
        self.tray_menu.add_command(label="退出程序", command=self.quit_app)

        # 绑定右键菜单
        self.root.bind("<Button-3>", self.show_tray_menu)
    
    def show_tray_menu(self, event):
        """显示托盘菜单"""
        try:
            self.tray_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.tray_menu.grab_release()

    def unregister_keyboard_hooks(self):
        """注销键盘监听"""
        if KEYBOARD_AVAILABLE:
            try:
                keyboard.unhook_all_hotkeys()
                print("键盘监听已注销")
            except Exception as e:
                print(f"注销键盘监听失败: {e}")

    def start_monitoring(self):
        """启动剪贴板监听系统"""
        if not self.settings["tool_enabled"]:
            return

        print("🔧 启动系统监听")
        self.start_system_monitor()
        print("✅ 剪贴板监听系统已启动")

    def start_system_monitor(self):
        """启动系统级剪贴板监听"""
        try:
            # 停止现有监听器
            if self.clipboard_monitor:
                self.clipboard_monitor.stop()

            # 创建新的监听器
            interval = self.settings.get("monitor_interval", 0.3)
            self.clipboard_monitor = ClipboardMonitor(
                callback=self.on_clipboard_change,
                interval=interval
            )

            # 配置监听器
            self.clipboard_monitor.adaptive_interval = self.settings.get("adaptive_interval", True)
            self.clipboard_monitor.max_content_size = self.settings.get("max_content_size", 10) * 1024 * 1024

            # 启动监听器
            self.clipboard_monitor.start()

            print("🔍 系统级剪贴板监听已启动")

        except Exception as e:
            print(f"❌ 启动系统监听失败: {e}")

    def stop_monitoring(self):
        """停止监听"""
        # 停止系统监听
        if self.clipboard_monitor:
            self.clipboard_monitor.stop()
            self.clipboard_monitor = None

        print("🛑 监听已停止")

    def on_clipboard_change(self, content, source):
        """剪贴板变化回调函数"""
        if not self.settings["tool_enabled"]:
            return

        # 检查内容有效性
        if not content or not content.strip():
            return

        # 处理连续粘贴模式
        if self.continuous_paste_mode:
            self.handle_continuous_paste_change(content, source)
            return

        # 避免重复添加
        if content == self.last_clipboard:
            return

        print(f"📋 检测到剪贴板变化: {content[:30]}...")

        # 更新最后内容
        self.last_clipboard = content

        # 添加到历史记录
        self.add_to_history(content)

    def handle_continuous_paste_change(self, content, source):
        """处理连续粘贴模式下的剪贴板变化"""
        # 如果内容是我们刚设置的，说明是我们自己的操作，忽略
        if content == self.last_paste_content:
            print(f"🔄 连续粘贴模式：忽略自己设置的内容 ({content[:30]}...)")
            return

        # 如果内容不是我们设置的，说明用户粘贴了或复制了新内容
        print(f"🔄 连续粘贴模式：检测到用户操作 (来源: {source})")
        print(f"   我们设置的: {self.last_paste_content[:30]}...")
        print(f"   检测到的: {content[:30]}...")
        print(f"   → 用户已粘贴，切换到下一项")

        # 移动到下一项
        self.current_paste_index += 1

        # 检查是否还有更多项目
        if self.current_paste_index >= len(self.paste_contents):
            # 所有项目已完成
            print("🎉 连续粘贴完成，所有项目已处理")
            messagebox.showinfo("连续粘贴完成",
                              f"已完成连续粘贴 {len(self.paste_contents)} 项内容！\n\n"
                              f"所有历史记录已清空")
            self.stop_continuous_paste()
        else:
            # 设置下一项到剪贴板
            print(f"   → 准备第 {self.current_paste_index + 1} 项")
            self.set_next_paste_item()
            self.update_ui()  # 更新进度显示

    def register_keyboard_hooks(self):
        """注册键盘监听（已简化）"""
        # 移除复杂的快捷键功能，保持简洁
        print("键盘监听已简化，使用按钮控制")

    def on_copy_hotkey(self):
        """Ctrl+C热键处理"""
        if not self.settings["tool_enabled"]:
            return

        # 延迟获取剪贴板内容，确保复制操作完成
        def get_clipboard_content():
            try:
                time.sleep(0.1)  # 等待100ms确保复制完成
                content = pyperclip.paste()
                if content and content.strip() and content != self.last_clipboard:
                    # 使用统一的回调处理
                    self.on_clipboard_change(content, "hotkey_ctrl_c")
            except Exception as e:
                print(f"获取复制内容失败: {e}")

        # 在后台线程中处理
        threading.Thread(target=get_clipboard_content, daemon=True).start()









    def set_clipboard_content(self, content):
        """设置剪贴板内容（优化版，减少系统剪贴板操作）"""
        try:
            # 只有当内容确实不同时才设置
            current_content = pyperclip.paste()
            if current_content != content:
                pyperclip.copy(content)
                self.last_clipboard = content
                self.clipboard_operations += 1
                print(f"剪贴板内容已更新 (操作#{self.clipboard_operations}): {content[:30]}...")

                # 如果操作过于频繁，给出提示
                if self.clipboard_operations % 20 == 0:
                    print(f"⚠️ 已进行{self.clipboard_operations}次剪贴板操作，建议适当休息")
            else:
                print(f"剪贴板内容相同，跳过设置: {content[:30]}...")
        except Exception as e:
            print(f"设置剪贴板内容失败: {e}")
    
    def add_to_history(self, content):
        """添加到历史记录"""
        # 移除重复项
        if content in self.clipboard_history:
            self.clipboard_history.remove(content)

        # 添加到开头
        self.clipboard_history.insert(0, content)

        # 限制数量（根据激活状态）
        max_items = self.settings["max_items"] if self.settings["is_activated"] else self.settings["free_limit"]
        if len(self.clipboard_history) > max_items:
            self.clipboard_history = self.clipboard_history[:max_items]

        # 保存和更新界面
        self.save_history()
        self.root.after(0, self.update_ui)
    

    

    
    def clear_history(self):
        """清空历史记录"""
        if messagebox.askyesno("确认", "确定要清空所有历史记录吗？"):
            self.clipboard_history = []
            self.save_history()
            self.update_ui()
    
    def toggle_monitoring(self):
        """切换监听状态"""
        if self.settings["tool_enabled"]:
            # 停止监听
            self.settings["tool_enabled"] = False
            self.stop_monitoring()
            print("🔴 监听已停止")
        else:
            # 开启监听
            self.settings["tool_enabled"] = True
            self.start_monitoring()
            print("🟢 监听已开启")

        self.save_settings()
        self.update_ui()

    def on_mode_change(self, event=None):
        """粘贴模式改变事件"""
        self.settings["paste_mode"] = self.mode_var.get()
        self.save_settings()
        self.update_ui()

    def continuous_paste(self):
        """连续粘贴所有内容（无感切换版本）"""
        if self.continuous_paste_mode:
            # 如果已经在连续粘贴模式，则停止
            self.stop_continuous_paste()
            return

        if not self.clipboard_history:
            messagebox.showinfo("提示", "没有可粘贴的内容")
            return

        try:
            # 准备连续粘贴的内容列表
            if self.settings["paste_mode"] == "queue":
                # 队列模式：先进先出（从末尾开始取）
                self.paste_contents = self.clipboard_history[::-1]  # 反转列表
                mode_desc = "队列模式（先进先出）"
            else:
                # 栈模式：后进先出（从开头开始取）
                self.paste_contents = self.clipboard_history[:]  # 复制列表
                mode_desc = "栈模式（后进先出）"

            # 启动连续粘贴模式
            self.continuous_paste_mode = True
            self.current_paste_index = 0
            self.paste_start_time = time.time()

            print(f"🔄 启动连续粘贴模式 ({mode_desc})")
            print(f"📋 共 {len(self.paste_contents)} 项内容")

            # 立即设置第一项到剪贴板
            self.set_next_paste_item()

            # 更新UI
            self.update_ui()

            # 显示启动提示
            messagebox.showinfo("连续粘贴已启动",
                              f"连续粘贴模式已启动 ({mode_desc})\n\n"
                              f"共 {len(self.paste_contents)} 项内容\n"
                              f"第1项已准备到剪贴板\n\n"
                              f"请按 Ctrl+V 粘贴，系统会自动切换到下一项\n"
                              f"点击'停止连续粘贴'按钮可随时停止")

        except Exception as e:
            print(f"❌ 启动连续粘贴失败: {e}")
            messagebox.showerror("错误", f"启动连续粘贴失败: {e}")
            self.stop_continuous_paste()

    def set_next_paste_item(self):
        """设置下一项到剪贴板"""
        if not self.continuous_paste_mode or self.current_paste_index >= len(self.paste_contents):
            return

        content = self.paste_contents[self.current_paste_index]

        try:
            # 直接设置到剪贴板
            pyperclip.copy(content)
            # 更新最后设置的内容（用于比较）
            self.last_paste_content = content
            print(f"📋 第{self.current_paste_index + 1}/{len(self.paste_contents)}项: {content[:50]}{'...' if len(content) > 50 else ''}")
            print(f"   → 请按 Ctrl+V 粘贴到目标位置")

        except Exception as e:
            print(f"❌ 设置剪贴板内容失败: {e}")

    def stop_continuous_paste(self):
        """停止连续粘贴模式"""
        if not self.continuous_paste_mode:
            return

        print("🛑 停止连续粘贴模式")

        # 重置状态
        self.continuous_paste_mode = False
        self.paste_contents = []
        self.current_paste_index = 0
        self.last_paste_content = ""
        self.paste_start_time = 0

        # 清空历史记录（因为已经用于粘贴）
        self.clipboard_history = []
        self.save_history()

        # 更新UI
        self.update_ui()

        print("✅ 连续粘贴模式已停止")


    


    def show_activation_dialog(self):
        """显示激活对话框"""
        if self.settings["is_activated"]:
            messagebox.showinfo("已激活", "您已经是付费版用户！\n感谢您的支持！")
            return

        # 创建自定义激活窗口
        activation_window = tk.Toplevel(self.root)
        activation_window.title("💎 升级到付费版")
        activation_window.geometry("400x500")
        activation_window.resizable(False, False)
        activation_window.transient(self.root)
        activation_window.grab_set()

        # 居中显示
        activation_window.geometry("+%d+%d" % (
            self.root.winfo_rootx() + 50,
            self.root.winfo_rooty() + 50
        ))

        # 主框架
        main_frame = ttk.Frame(activation_window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        title_label = ttk.Label(main_frame, text="💎 升级到付费版",
                               style='Title.TLabel', font=('Microsoft YaHei UI', 16, 'bold'))
        title_label.pack(pady=(0, 20))

        # 功能介绍
        features_frame = ttk.LabelFrame(main_frame, text="✨ 付费版功能", padding="15")
        features_frame.pack(fill=tk.X, pady=(0, 15))

        features_text = "• 无限剪贴板历史记录\n• 优先技术支持\n• 更多高级功能\n• 定期功能更新"
        features_label = ttk.Label(features_frame, text=features_text,
                                  font=('Microsoft YaHei UI', 10))
        features_label.pack(anchor=tk.W)

        # 价格信息
        price_frame = ttk.LabelFrame(main_frame, text="💰 价格信息", padding="15")
        price_frame.pack(fill=tk.X, pady=(0, 15))

        price_label = ttk.Label(price_frame, text="仅需 1.88 元",
                               font=('Microsoft YaHei UI', 14, 'bold'),
                               foreground='#e74c3c')
        price_label.pack()

        # 联系信息
        contact_frame = ttk.LabelFrame(main_frame, text="📞 联系方式", padding="15")
        contact_frame.pack(fill=tk.X, pady=(0, 15))

        contact_text = "邮箱：2471651438@qq.com"
        contact_label = ttk.Label(contact_frame, text=contact_text,
                                 font=('Microsoft YaHei UI', 9))
        contact_label.pack(anchor=tk.W)

        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)

        # 取消按钮
        cancel_btn = ttk.Button(button_frame, text="取消",
                               command=activation_window.destroy)
        cancel_btn.pack(side=tk.RIGHT)

    # def input_activation_code(self):
    #     """输入激活码"""
    #     code = simpledialog.askstring("输入激活码",
    #                                  "请输入您的激活码：",
    #                                  parent=self.root)
    #     if code:
    #         if self.validate_activation_code(code.strip()):
    #             self.settings["is_activated"] = True
    #             self.settings["activation_code"] = code.strip()
    #             self.save_settings()
    #             self.update_ui()
    #             messagebox.showinfo("激活成功", "恭喜！您已成功激活付费版！\n现在可以享受无限剪贴板历史记录了！")
    #         else:
    #             messagebox.showerror("激活失败", "激活码无效，请检查后重试。\n\n如有问题请联系客服。")

    # def validate_activation_code(self, code):
    #     """验证激活码"""
    #     valid_codes = [
    #         "CPL-2024-DEMO-0001",
    #         "CPL-2024-TEST-0001",
    #         "CPL-PREMIUM-2024"
    #     ]
    #     return code.upper() in [c.upper() for c in valid_codes]
    
    def update_ui(self):
        """更新界面"""
        # 更新状态
        count = len(self.clipboard_history)

        if self.continuous_paste_mode:
            # 连续粘贴模式状态
            progress = f"{self.current_paste_index + 1}/{len(self.paste_contents)}"
            status_text = f"连续粘贴模式 ({progress})"
        else:
            # 正常模式状态
            status_text = "监听中" if self.settings["tool_enabled"] else "已停止"

        self.status_label.config(text=f"{count} 条记录 | {status_text}")

        # 更新激活状态
        if self.settings["is_activated"]:
            self.activation_label.config(text="💎 付费版 (无限记录)", style='Success.TLabel')
            self.activate_btn.config(text="✅ 已激活", state="disabled")
        else:
            max_items = self.settings["free_limit"]
            self.activation_label.config(text=f"⚠️ 免费版 (最多{max_items}条记录)", style='Warning.TLabel')
            self.activate_btn.config(text="💎 激活付费版", state="normal")

        # 更新按钮
        self.clear_btn.config(state="normal" if count > 0 and not self.continuous_paste_mode else "disabled")

        # 更新粘贴按钮
        if self.continuous_paste_mode:
            self.paste_btn.config(text="🛑 停止连续粘贴", state="normal")
        else:
            self.paste_btn.config(text="📋 连续粘贴", state="normal" if count > 0 else "disabled")

        # 更新监听按钮
        if self.settings["tool_enabled"]:
            self.toggle_btn.config(text="🔴 停止监听")
        else:
            self.toggle_btn.config(text="🟢 开始监听")
        # 更新历史记录列表
        self.history_listbox.delete(0, tk.END)
        for i, item in enumerate(self.clipboard_history):
            display_text = item.replace('\n', ' ').replace('\r', '')[:80]
            if len(item) > 80:
                display_text += "..."

            # 在连续粘贴模式下标记当前项
            if self.continuous_paste_mode and len(self.paste_contents) > 0:
                # 找到当前项在原始历史记录中的位置
                current_content = self.paste_contents[self.current_paste_index] if self.current_paste_index < len(self.paste_contents) else None
                if current_content and item == current_content:
                    display_text = f"👉 {display_text}"
                elif self.current_paste_index < len(self.paste_contents) and item in self.paste_contents[:self.current_paste_index]:
                    display_text = f"✅ {display_text}"

            self.history_listbox.insert(tk.END, display_text)
    
    def show_window(self):
        """显示窗口"""
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
    
    def on_closing(self):
        """窗口关闭事件"""
        # 最小化到托盘而不是退出
        self.root.withdraw()
    
    def quit_app(self):
        """退出应用"""
        self.monitoring = False

        # 停止所有监听
        self.stop_monitoring()

        # 停止系统托盘
        if hasattr(self, 'tray_icon') and self.tray_icon:
            try:
                self.tray_icon.stop()
            except:
                pass

        # 清理临时图标文件
        try:
            ico_path = Path(__file__).parent / "temp_icon.ico"
            if ico_path.exists():
                ico_path.unlink()
        except:
            pass

        self.save_settings()
        self.save_history()
        self.root.quit()
        self.root.destroy()
    
    def load_settings(self):
        """加载设置"""
        try:
            if self.settings_file.exists():
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    saved_settings = json.load(f)
                    self.settings.update(saved_settings)

                # 确保免费版限制为5条（强制更新）
                if self.settings.get("free_limit", 10) != 5:
                    self.settings["free_limit"] = 5
                    print("已更新免费版限制为5条记录")
                    self.save_settings()  # 立即保存更新后的设置
        except Exception as e:
            print(f"加载设置失败: {e}")
    
    def save_settings(self):
        """保存设置"""
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存设置失败: {e}")
    
    def load_history(self):
        """加载历史记录"""
        try:
            if self.data_file.exists():
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.clipboard_history = json.load(f)
        except Exception as e:
            print(f"加载历史记录失败: {e}")
            self.clipboard_history = []
    
    def save_history(self):
        """保存历史记录"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.clipboard_history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存历史记录失败: {e}")
    
    def run(self):
        """运行应用"""
        self.update_ui()
        self.root.mainloop()

def main():
    """主函数"""
    try:
        app = ClipboardHelper()
        app.run()
    except Exception as e:
        print(f"应用启动失败: {e}")
        messagebox.showerror("错误", f"应用启动失败: {e}")

if __name__ == "__main__":
    main()
