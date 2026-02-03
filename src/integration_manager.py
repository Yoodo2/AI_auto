#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成管理器 - 协调设备管理、AI分析、代码生成各模块
"""

import os
import tempfile
from typing import Optional
import sys
from config import get_config
from device_manager import DeviceManager
from ai_service import AIService
from code_generator import CodeGenerator

class IntegrationManager:
    """集成管理器"""

    def __init__(self):
        self.device_manager = DeviceManager()
        self.ai_service = AIService()
        self.code_generator = CodeGenerator()

    def analyze_and_generate_page(self, page_description: str, device_id: Optional[str] = None,
                                output_dir: Optional[str] = None) -> dict:
        """
        完整流程：分析页面并生成Page对象
        """
        result = {
            'success': False,
            'message': '',
            'file_path': '',
            'elements_count': 0
        }

        # 使用配置中的默认输出目录
        if output_dir is None:
            output_dir = get_config('generation.output_directory', './pages')

        try:
            # 1. 设备选择
            devices = self.device_manager.get_connected_devices()
            if not devices:
                result['message'] = '未发现可用设备'
                return result

            if not device_id:
                # 如果有多个设备，选择第一个
                device_id = devices[0]['id']
                print(f"自动选择设备: {devices[0]['name']} ({device_id})")

            # 验证设备连接
            if not self.device_manager.validate_device_connection(device_id):
                result['message'] = f'设备 {device_id} 连接失败'
                return result

            # 2. 页面捕获
            print("开始捕获页面...")
            with tempfile.TemporaryDirectory() as temp_dir:
                screenshot_path = os.path.join(temp_dir, 'screenshot.png')
                dom_tree_path = os.path.join(temp_dir, 'dom_tree.xml')

                # 截屏
                if not self.device_manager.capture_screen(device_id, screenshot_path):
                    result['message'] = '截屏失败，使用模拟数据继续'
                    # 继续使用模拟数据

                # 获取DOM树
                dom_tree = self.device_manager.get_dom_tree(device_id)
                if dom_tree:
                    with open(dom_tree_path, 'w', encoding='utf-8') as f:
                        f.write(dom_tree)

                # 3. AI分析
                print("AI分析页面元素...")
                elements_data = self.ai_service.analyze_page_elements(
                    screenshot_path if os.path.exists(screenshot_path) else None,
                    dom_tree,
                    page_description
                )

                if not elements_data:
                    result['message'] = 'AI分析未识别到元素'
                    return result

                # 4. 代码生成
                print(f"生成Page对象代码...")
                file_path, filename, classname = self.code_generator.generate_page_file(
                    output_dir, page_description, elements_data
                )

                result.update({
                    'success': True,
                    'message': '生成成功',
                    'file_path': file_path,
                    'filename': filename,
                    'classname': classname,
                    'elements_count': len(elements_data)
                })

        except Exception as e:
            result['message'] = f'处理过程中发生错误: {str(e)}'

        return result

def main():
    """测试集成功能"""
    im = IntegrationManager()
    print("=== 集成功能测试 ===")

    result = im.analyze_and_generate_page("登录页面")

    if result['success']:
        print(f"✅ {result['message']}")
        print(f"文件: {result['filename']}")
        print(f"类名: {result['classname']}")
        print(f"元素数量: {result['elements_count']}")
        print(f"路径: {result['file_path']}")
    else:
        print(f"❌ {result['message']}")

if __name__ == '__main__':
    main()