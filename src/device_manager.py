#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
设备管理模块 - 负责Android/iOS设备的检测和连接管理
"""

import os
import subprocess
import platform
import time
from typing import List, Dict, Optional
from src.config import get_config

class DeviceManager:
    """设备管理器"""

    def __init__(self):
        self.adb_available = self.check_adb_availability()

    def check_adb_availability(self) -> bool:
        """检查ADB是否可用"""
        try:
            result = subprocess.run(['adb', 'version'], capture_output=True, text=True)
            return result.returncode == 0
        except (FileNotFoundError, subprocess.SubprocessError):
            return False

    def get_connected_devices(self) -> List[Dict]:
        """获取已连接的设备列表"""
        devices = []

        # Android设备检测
        if self.adb_available:
            try:
                result = subprocess.run(['adb', 'devices'], capture_output=True, text=True)
                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')[1:]  # 跳过第一行标题
                    for line in lines:
                        parts = line.strip().split('\t')
                        if len(parts) >= 2 and parts[1] == 'device':
                            devices.append({
                                'type': 'Android',
                                'id': parts[0],
                                'name': self.get_device_name(parts[0]),
                                'status': 'connected'
                            })
            except subprocess.SubprocessError as e:
                print(f"ADB设备检测失败: {e}")
        else:
            # 模拟设备数据，用于演示
            print("ADB不可用，使用模拟设备数据")
            devices = [
                {
                    'type': 'Android',
                    'id': 'emulator-5554',
                    'name': 'Android模拟器',
                    'status': 'connected'
                },
                {
                    'type': 'Android',
                    'id': '192.168.1.100:5555',
                    'name': '小米13',
                    'status': 'connected'
                }
            ]

        return devices

    def get_device_name(self, device_id: str) -> str:
        """获取设备名称"""
        try:
            if self.adb_available:
                # 获取设备型号
                model_result = subprocess.run(
                    ['adb', '-s', device_id, 'shell', 'getprop', 'ro.product.model'],
                    capture_output=True, text=True
                )
                model = model_result.stdout.strip() if model_result.returncode == 0 else 'Unknown'

                # 获取设备品牌
                brand_result = subprocess.run(
                    ['adb', '-s', device_id, 'shell', 'getprop', 'ro.product.brand'],
                    capture_output=True, text=True
                )
                brand = brand_result.stdout.strip() if brand_result.returncode == 0 else 'Unknown'

                return f"{brand} {model}"
        except subprocess.SubprocessError:
            pass

        return f"设备 {device_id}"

    def capture_screen(self, device_id: str, output_path: str) -> bool:
        """截取设备屏幕"""
        if not self.adb_available:
            print("ADB不可用，无法截屏")
            return False

        try:
            result = subprocess.run([
                'adb', '-s', device_id, 'shell', 'screencap', '-p', '/sdcard/screenshot.png'
            ], capture_output=True)

            if result.returncode == 0:
                # 将截图拉到本地
                pull_result = subprocess.run([
                    'adb', '-s', device_id, 'pull', '/sdcard/screenshot.png', output_path
                ], capture_output=True)

                return pull_result.returncode == 0
        except subprocess.SubprocessError as e:
            print(f"截屏失败: {e}")

        return False

    def get_dom_tree(self, device_id: str) -> Optional[str]:
        """获取设备当前页面的DOM树（优先uiautomator，失败后尝试备用方法）"""
        if not self.adb_available:
            print("ADB不可用，尝试备用方法获取DOM树...")
            return self._get_dom_tree_fallback(device_id)

        timeout = get_config('device.dom_timeout', 10)  # 默认10秒超时
        max_retries = 2  # 最多重试2次
        last_error = None

        # 方法1: 直接获取uiautomator dump输出（不经过文件）
        try:
            result = subprocess.run(
                ['adb', '-s', device_id, 'shell', 'uiautomator', 'dump', '--compressed', '/dev/fd/1'],
                capture_output=True,
                timeout=timeout,
                check=True
            )
            if result.returncode == 0:
                content = result.stdout.decode('utf-8', errors='ignore')
                if self._validate_dom_content(content):
                    return content
        except Exception as e:
            last_error = f"直接获取方法失败: {str(e)}"
            print(last_error)

        # 方法2: 传统文件方式（带重试机制）
        for attempt in range(max_retries + 1):
            try:
                if attempt > 0:
                    delay = (attempt) * 3  # 指数退避：0, 3, 6秒
                    print(f"DOM树获取失败，{delay}秒后重试第{attempt+1}次...")
                    time.sleep(delay)

                # 清除旧文件
                subprocess.run(['adb', '-s', device_id, 'shell', 'rm', '-f', '/sdcard/ui.xml'],
                             timeout=5, check=False)

                # 方法2.1: uiautomator dump到文件
                result = subprocess.run(
                    ['adb', '-s', device_id, 'shell', 'uiautomator', 'dump', '/sdcard/ui.xml'],
                    capture_output=True,
                    timeout=timeout,
                    check=True
                )

                # 方法2.2: 直接cat文件内容（避免pull失败）
                content = subprocess.run(
                    ['adb', '-s', device_id, 'shell', 'cat', '/sdcard/ui.xml'],
                    capture_output=True,
                    timeout=timeout,
                    check=True
                ).stdout.decode('utf-8', errors='ignore')

                if self._validate_dom_content(content):
                    return content
                else:
                    print(f"警告：获取的DOM树内容无效 (长度: {len(content) if content else 0})")
                    raise ValueError("无效的DOM树内容")

            except subprocess.TimeoutExpired as e:
                last_error = f"第{attempt+1}次获取DOM树超时（{timeout}秒）"
                print(last_error)
                if attempt == max_retries:
                    print(f"获取DOM树最终失败: {str(e)}")
            except subprocess.CalledProcessError as e:
                last_error = f"ADB命令执行失败: {e.stderr.decode().strip()}"
                print(last_error)
            except Exception as e:
                last_error = f"意外错误: {str(e)}"
                print(last_error)

        # 所有尝试失败后使用备用方法
        print("尝试备用方法获取DOM树...")
        return self._get_dom_tree_fallback(device_id)

    def _get_dom_tree_fallback(self, device_id: str) -> Optional[str]:
        """备用方法获取DOM树（使用adb shell dumpsys）"""
        try:
            result = subprocess.run(
                ['adb', '-s', device_id, 'shell', 'dumpsys', 'window', 'windows'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0 and result.stdout:
                return self._parse_dumpsys_output(result.stdout)
        except Exception as e:
            print(f"备用方法获取DOM树失败: {str(e)}")
        return None

    def _validate_dom_content(self, content: str) -> bool:
        """验证DOM内容是否有效"""
        return content and len(content) > 100 and 'hierarchy' in content.lower()

    def _parse_dumpsys_output(self, output: str) -> Optional[str]:
        """解析dumpsys window windows输出为简化DOM结构"""
        # 这里可以添加更复杂的解析逻辑
        if not output:
            return None

        # 简单提取关键信息
        lines = []
        for line in output.split('\n'):
            if 'Window#' in line or 'ViewRootImpl@' in line:
                lines.append(line.strip())
        return '\n'.join(lines) if lines else None


    def validate_device_connection(self, device_id: str) -> bool:
        """验证设备连接状态"""
        if not self.adb_available:
            return True  # 演示模式下默认通过

        try:
            result = subprocess.run(['adb', '-s', device_id, 'shell', 'echo', 'test'],
                                  capture_output=True)
            return result.returncode == 0
        except subprocess.SubprocessError:
            return False

