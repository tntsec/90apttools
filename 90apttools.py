import tkinter as tk
from tkinter import messagebox, ttk
import os
import subprocess
import shutil
import time
import sys
import ctypes


class HotspotManager:
    def __init__(self, root):
        self.root = root
        self.root.title("90APT笔记本一键部署调试模式无线ADB5.0.1")
        self.root.geometry("600x450")  # 增加窗口大小确保内容完整显示

        # 状态变量
        self.is_running = False
        self.nginx_process = None
        self.selected_option = tk.StringVar()  # 存储下拉框选择的值

        # 创建界面元素
        self.create_widgets()

        # 初始状态
        self.update_status()

    def create_widgets(self):
        # 菜单栏文字
        menu_label = tk.Label(self.root, text="90APT笔记本一键部署调试模式无线ADB5.0.1",
                              font=("Arial", 12, "bold"), pady=10)
        menu_label.pack()

        # 重要提示
        tip_label = tk.Label(self.root,
                             text="使用前请仔细阅读 gwm.90apt.com 教程",
                             font=("Arial", 10, "bold"),
                             fg="red",
                             pady=10)
        tip_label.pack()

        # 热点提示
        hotspot_tip = tk.Label(self.root,
                               text="请确保已手动开启Windows热点，并将车机连接到笔记本热点",
                               font=("Arial", 9),
                               fg="blue")
        hotspot_tip.pack(pady=5)

        # 状态标签
        self.status_label = tk.Label(self.root, text="程序状态: 未运行",
                                     font=("Arial", 14), fg="red")
        self.status_label.pack(pady=10)

        # 下拉选择框框架
        selector_frame = tk.Frame(self.root)
        selector_frame.pack(pady=10)

        tk.Label(selector_frame, text="选择类型:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

        # 下拉选择框
        self.option_combo = ttk.Combobox(selector_frame,
                                         textvariable=self.selected_option,
                                         values=["", "安波福", "华阳"],
                                         state="readonly",
                                         width=15)
        self.option_combo.pack(side=tk.LEFT, padx=5)
        self.option_combo.set("")  # 默认为空

        # 绑定选择事件
        self.option_combo.bind('<<ComboboxSelected>>', self.on_option_selected)

        # 按钮框架
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=20)

        # 启动按钮
        self.start_button = tk.Button(button_frame, text="一键启动",
                                      command=self.start_all,
                                      bg="green", fg="white",
                                      font=("Arial", 12), width=10,
                                      state=tk.DISABLED)  # 初始禁用
        self.start_button.pack(side=tk.LEFT, padx=10)

        # 关闭按钮
        self.stop_button = tk.Button(button_frame, text="一键关闭",
                                     command=self.stop_all,
                                     bg="red", fg="white",
                                     font=("Arial", 12), width=10,
                                     state=tk.DISABLED)  # 初始禁用
        self.stop_button.pack(side=tk.LEFT, padx=10)

        # 退出按钮
        self.quit_button = tk.Button(self.root, text="退出程序",
                                     command=self.root.quit,
                                     font=("Arial", 10))
        self.quit_button.pack(pady=10)

        # 操作说明 - 使用Frame确保完整显示
        instruction_frame = tk.Frame(self.root, relief="solid", borderwidth=1)
        instruction_frame.pack(pady=10, fill=tk.X, padx=20)

        instruction_title = tk.Label(instruction_frame,
                                     text="操作步骤:",
                                     font=("Arial", 10, "bold"),
                                     justify=tk.LEFT)
        instruction_title.pack(anchor=tk.W, padx=10, pady=(10, 5))

        instruction_text = (
            "1. 解压出来运行，不要在压缩包里运行 \n"
            "2. 手动开启Windows热点，将车机连接到笔记本热点\n"
            "3. 选择类型（安波福/华阳）\n"
            "4. 点击'一键启动'"
        )
        instruction_label = tk.Label(instruction_frame,
                                     text=instruction_text,
                                     font=("Arial", 9),
                                     justify=tk.LEFT,
                                     padx=10,
                                     pady=5)
        instruction_label.pack(anchor=tk.W, fill=tk.X)

    def on_option_selected(self, event):
        """当下拉框有选择时启用启动按钮"""
        if self.selected_option.get():
            self.start_button.config(state=tk.NORMAL)
        else:
            self.start_button.config(state=tk.DISABLED)

    def update_status(self):
        if self.is_running:
            self.status_label.config(text="程序状态: 已运行", fg="green")
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            self.option_combo.config(state=tk.DISABLED)  # 运行中禁用下拉框
        else:
            self.status_label.config(text="程序状态: 未运行", fg="red")
            # 只有选择了选项才启用启动按钮
            if self.selected_option.get():
                self.start_button.config(state=tk.NORMAL)
            else:
                self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.DISABLED)
            self.option_combo.config(state="readonly")  # 停止后启用下拉框

    def check_hosts_entry(self):
        """检查hosts文件中是否已存在指定的解析记录"""
        hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
        target_entry = "192.168.137.1 dzsms.gwm.com.cn"

        try:
            with open(hosts_path, 'r', encoding='utf-8') as f:
                content = f.read()
                return target_entry in content
        except Exception as e:
            messagebox.showerror("错误", f"读取hosts文件失败: {str(e)}")
            return False

    def add_hosts_entry(self):
        """在hosts文件中添加解析记录"""
        hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
        target_entry = "192.168.137.1 dzsms.gwm.com.cn"

        try:
            # 以管理员权限写入
            with open(hosts_path, 'a', encoding='utf-8') as f:
                f.write(f"\n{target_entry}\n")
            print("已添加hosts解析记录")
            return True
        except Exception as e:
            messagebox.showerror("错误", f"写入hosts文件失败: {str(e)}\n请以管理员身份运行程序")
            return False

    def remove_hosts_entry(self):
        """从hosts文件中移除解析记录"""
        hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
        target_entry = "192.168.137.1 dzsms.gwm.com.cn"

        try:
            with open(hosts_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            # 过滤掉目标条目
            new_lines = [line for line in lines if target_entry not in line]

            with open(hosts_path, 'w', encoding='utf-8') as f:
                f.writelines(new_lines)

            print("已移除hosts解析记录")
            return True
        except Exception as e:
            messagebox.showerror("错误", f"修改hosts文件失败: {str(e)}\n请以管理员身份运行程序")
            return False

    def manage_apk_files(self):
        """根据选择的选项管理APK文件"""
        selected = self.selected_option.get()
        html_dir = "html"
        target_apk = os.path.join(html_dir, "3.0.apk")

        # 检查html目录是否存在
        if not os.path.exists(html_dir):
            messagebox.showerror("错误", f"未找到 {html_dir} 目录")
            return False

        # 删除现有的3.0.apk
        if os.path.exists(target_apk):
            try:
                os.remove(target_apk)
                print(f"已删除现有的 {target_apk}")
            except Exception as e:
                messagebox.showerror("错误", f"删除 {target_apk} 失败: {str(e)}")
                return False

        # 根据选择复制对应的APK文件
        if selected == "安波福":
            source_apk = os.path.join(html_dir, "安波福.apk")
            if not os.path.exists(source_apk):
                messagebox.showerror("错误", f"未找到 {source_apk} 文件")
                return False

            try:
                shutil.copy2(source_apk, target_apk)
                print(f"已将 安波福.apk 复制为 3.0.apk")
                return True
            except Exception as e:
                messagebox.showerror("错误", f"复制文件失败: {str(e)}")
                return False

        elif selected == "华阳":
            source_apk = os.path.join(html_dir, "华阳.apk")
            if not os.path.exists(source_apk):
                messagebox.showerror("错误", f"未找到 {source_apk} 文件")
                return False

            try:
                shutil.copy2(source_apk, target_apk)
                print(f"已将 华阳.apk 复制为 3.0.apk")
                return True
            except Exception as e:
                messagebox.showerror("错误", f"复制文件失败: {str(e)}")
                return False

        return False

    def start_nginx(self):
        """启动nginx.exe"""
        nginx_path = "nginx.exe"

        if not os.path.exists(nginx_path):
            messagebox.showerror("错误", f"未找到 {nginx_path}，请确保文件在程序目录中")
            return False

        try:
            self.nginx_process = subprocess.Popen(nginx_path)
            time.sleep(2)  # 等待nginx启动
            print("nginx已启动")
            return True
        except Exception as e:
            messagebox.showerror("错误", f"启动nginx失败: {str(e)}")
            return False

    def stop_nginx(self):
        """停止nginx.exe"""
        try:
            # 使用taskkill命令终止nginx进程
            subprocess.run(["taskkill", "/f", "/im", "nginx.exe"],
                           capture_output=True, text=True)
            print("nginx已停止")
            return True
        except Exception as e:
            messagebox.showerror("错误", f"停止nginx失败: {str(e)}")
            return False

    def start_all(self):
        """一键启动所有服务"""
        # 检查是否已选择类型
        if not self.selected_option.get():
            messagebox.showerror("错误", "请先选择类型（安波福或华阳）")
            return

        # 不再弹出热点检查确认对话框，直接继续执行

        # 管理APK文件
        if not self.manage_apk_files():
            return

        # 检查并添加hosts记录
        if not self.check_hosts_entry():
            if not self.add_hosts_entry():
                return

        # 启动nginx
        if not self.start_nginx():
            # 如果nginx启动失败，回滚操作
            self.remove_hosts_entry()
            return

        self.is_running = True
        self.update_status()
        messagebox.showinfo("成功", "所有服务已启动\n请确保车机已连接到热点")

    def stop_all(self):
        """一键停止所有服务"""
        # 移除hosts记录
        self.remove_hosts_entry()

        # 停止nginx
        self.stop_nginx()

        self.is_running = False
        self.update_status()
        messagebox.showinfo("成功", "所有服务已停止")


def is_admin():
    """检查当前是否以管理员权限运行"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


def run_as_admin():
    """以管理员权限重新运行程序"""
    if not is_admin():
        try:
            # 使用ctypes请求管理员权限
            ctypes.windll.shell32.ShellExecuteW(
                None, "runas", sys.executable, " ".join(sys.argv), None, 1)
            sys.exit(0)
        except Exception as e:
            print(f"请求管理员权限失败: {e}")
            return False
    return True


def main():
    # 检查管理员权限，如果不是管理员则请求权限并重新启动
    if not is_admin():
        print("未检测到管理员权限，尝试以管理员权限重新启动...")
        if run_as_admin():
            print("已重新启动为管理员权限")
        else:
            messagebox.showerror("错误", "无法获取管理员权限，程序可能无法正常工作")

    root = tk.Tk()
    app = HotspotManager(root)
    root.mainloop()


if __name__ == "__main__":
    main()