#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI辅助UI自动化Page对象生成工具 - 主程序
"""

import os
from src.integration_manager import IntegrationManager

def main():
    """主函数 - 交互式生成Page文件"""
    print("=== Page对象AI生成工具 ===")

    # 用户输入
    page_description = input("1. 请输入页面功能描述（中文，如：登录页面）：").strip()
    if not page_description:
        page_description = "登录页面"

    # 设备选择
    im = IntegrationManager()
    devices = im.device_manager.get_connected_devices()

    if devices:
        print(f"2. 检测到以下设备：")
        for i, device in enumerate(devices, 1):
            print(f"   {i}) {device['type']}设备 ({device['id']}) - {device['name']}")

        choice = input("   请选择设备序号 [1]: ").strip()
        device_id = devices[int(choice)-1]['id'] if choice and choice.isdigit() else devices[0]['id']
    else:
        print("2. 未检测到设备，使用模拟设备")
        device_id = None

    output_dir = input("3. 请输入输出目录 [./pages]: ").strip()
    if not output_dir:
        output_dir = "./pages"

    # 开始分析
    print("4. 开始分析页面...")
    print("   - 调用AI分析中...")

    # 执行完整流程
    result = im.analyze_and_generate_page(page_description, device_id, output_dir)

    if result['success']:
        print(f"5. 分析完成，发现{result['elements_count']}个可交互元素")
        print(f"6. 生成预览（文件名：{result['filename']}，类名：{result['classname']}）")

        if 'validation_rate' in result:
            print(f"   验证结果: {result['valid_count']}/{result['elements_count']} ({result['validation_rate']*100:.1f}%) 定位器有效")

        confirm = input("   确认生成？[Y/n]: ").strip().lower()

        if confirm in ['', 'y', 'yes']:
            print(f"7. 生成成功！文件已保存到：{result['file_path']}")
        else:
            if os.path.exists(result['file_path']):
                os.remove(result['file_path'])
            print("已取消生成")
    else:
        print(f"❌ {result['message']}")

if __name__ == '__main__':
    main()