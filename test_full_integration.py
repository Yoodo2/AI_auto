#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整集成功能测试
"""

import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.integration_manager import IntegrationManager

def main():
    print("=== AI辅助UI自动化Page对象生成工具 - 完整功能测试 ===")

    # 测试数据
    test_cases = [
        {"description": "登录页面", "output_dir": "./test_output"},
        {"description": "注册页面", "output_dir": "./test_output"},
        {"description": "设置页面", "output_dir": "./test_output"}
    ]

    im = IntegrationManager()

    # 显示设备检测结果
    devices = im.device_manager.get_connected_devices()
    print(f"设备检测: 发现 {len(devices)} 个设备")
    for device in devices:
        print(f"  - {device['name']} ({device['id']})")

    # 测试每个案例
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n--- 测试案例 {i}: {test_case['description']} ---")

        result = im.analyze_and_generate_page(
            test_case['description'],
            None,  # 自动选择设备
            test_case['output_dir']
        )

        if result['success']:
            print(f"✅ 测试成功")
            print(f"   文件: {result['filename']}")
            print(f"   类名: {result['classname']}")
            print(f"   元素数: {result['elements_count']}")

            # 显示生成的文件内容预览
            with open(result['file_path'], 'r', encoding='utf-8') as f:
                lines = f.readlines()
                print("   文件预览 (前10行):")
                for j, line in enumerate(lines[:10], 1):
                    print(f"     {j:2d}: {line.rstrip()}")
        else:
            print(f"❌ 测试失败: {result['message']}")

    print(f"\n=== 测试完成 ===")
    print(f"请检查 ./test_output/ 目录中的生成文件")

if __name__ == '__main__':
    main()