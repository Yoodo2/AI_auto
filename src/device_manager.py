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
from config import get_config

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
        """获取设备当前页面的DOM树（使用uiautomator）"""
        if not self.adb_available:
            print("ADB不可用，无法获取DOM树")
            return None

        try:
            timeout = get_config('device.dom_timeout', 10)

            # 使用uiautomator dump获取UI层次结构
            result = subprocess.run([
                'adb', '-s', device_id, 'shell', 'uiautomator', 'dump', '/sdcard/ui.xml'
            ], capture_output=True, timeout=timeout)

            if result.returncode == 0:
                # 获取XML内容
                pull_result = subprocess.run([
                    'adb', '-s', device_id, 'pull', '/sdcard/ui.xml', '/tmp/ui.xml'
                ], capture_output=True, timeout=timeout)

                if pull_result.returncode == 0:
                    with open('/tmp/ui.xml', 'r', encoding='utf-8') as f:
                        return f.read()
        except (subprocess.SubprocessError, IOError) as e:
            print(f"获取DOM树失败: {e}")

        return None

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

def main():
    """测试设备管理功能"""
    dm = DeviceManager()

    print("=== 设备检测测试 ===")
    devices = dm.get_connected_devices()

    if devices:
        print(f"发现 {len(devices)} 个设备:")
        for i, device in enumerate(devices, 1):
            print(f"  {i}) {device['type']}设备 ({device['id']}) - {device['name']}")
    else:
        print("未发现可用设备")

if __name__ == '__main__':
    main()