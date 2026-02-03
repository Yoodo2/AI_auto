#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成管理器 - 协调设备管理、AI分析、代码生成各模块
"""

import os
import tempfile
from typing import Optional
import sys
from src.config import get_config
from src.device_manager import DeviceManager
from src.ai_service import AIService
from src.code_generator import CodeGenerator
from src.translator import chinese_to_variable_name
from src.locator_validator import LocatorValidator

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
                print("=== AI分析阶段 ===")
                print("开始AI分析页面元素...")
                elements_data = self.ai_service.analyze_page_elements(
                    screenshot_path if os.path.exists(screenshot_path) else None,
                    dom_tree,
                    page_description
                )

                if not elements_data:
                    result['message'] = 'AI分析未识别到元素'
                    return result

                # 输出AI分析结果日志
                print(f"AI分析完成，识别到 {len(elements_data)} 个元素")
                print("AI返回的原始元素描述:")
                for i, element in enumerate(elements_data, 1):
                    print(f"  [{i}] {element['description']}")

                # 4. 预处理：翻译中文描述为英文变量名
                print("=== 预处理阶段 ===")
                print("开始翻译中文描述为英文变量名...")
                processed_elements = []

                for i, element in enumerate(elements_data, 1):
                    original_desc = element['description']
                    english_name = chinese_to_variable_name(original_desc)

                    # 记录翻译日志
                    has_chinese = any('\u4e00' <= char <= '\u9fff' for char in english_name)
                    status = "[FAIL] 失败" if has_chinese else "[SUCCESS] 成功"
                    print(f"  [{i}] '{original_desc}' -> '{english_name}' {status}")

                    # 创建处理后的元素数据
                    processed_element = element.copy()
                    processed_element['description'] = original_desc  # 保留原始描述用于注释
                    processed_element['english_name'] = english_name  # 添加英文变量名
                    processed_elements.append(processed_element)

                # 5. 代码生成
                print("=== 代码生成阶段 ===")
                print("开始生成Page对象代码...")

                # 获取当前设备的类型
                current_device_type = None
                if device_id:
                    for device in devices:
                        if device['id'] == device_id:
                            current_device_type = device['type']
                            break

                file_path, filename, classname = self.code_generator.generate_page_file(
                    output_dir, page_description, processed_elements, current_device_type
                )

                # 6. 定位器验证
                print("=== 定位器验证阶段 ===")
                validator = LocatorValidator(self.device_manager)
                validation_results = validator.validate_page_file(file_path, device_id)
                validation_report = validator.generate_validation_report(validation_results)
                print(validation_report)

                # 统计验证结果
                valid_count = sum(1 for result in validation_results.values() if result['status'])
                validation_rate = valid_count / len(validation_results) if validation_results else 0

                result.update({
                    'success': True,
                    'message': '生成成功',
                    'file_path': file_path,
                    'filename': filename,
                    'classname': classname,
                    'elements_count': len(elements_data),
                    'validation_results': validation_results,
                    'validation_rate': validation_rate,
                    'valid_count': valid_count
                })

        except Exception as e:
            result['message'] = f'处理过程中发生错误: {str(e)}'

        return result

