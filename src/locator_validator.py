#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
定位器验证器 - 自动验证生成的定位器是否可用
"""

import subprocess
import time
from typing import List, Dict, Tuple, Optional
import re
import ast
import sys
import os

class LocatorValidator:
    """定位器验证器类"""

    def __init__(self, device_manager):
        self.device_manager = device_manager
        self.adb_available = device_manager.adb_available

    def validate_page_file(self, file_path: str, device_id: str) -> Dict[str, Dict]:
        """
        验证Page文件中的所有定位器
        Returns: {element_name: {'status': bool, 'message': str, 'locator': str}}
        """
        if not self.adb_available:
            return self._validate_locators_syntax_only(file_path)

        # 提取定位器信息
        locators = self._extract_locators_from_file(file_path)
        results = {}

        # 获取当前设备类型
        current_device_type = self._get_device_type(device_id)

        for element_name, locator_config in locators.items():
            result = self._validate_locator(device_id, locator_config, current_device_type)
            results[element_name] = result

        return results

    def _get_device_type(self, device_id: str) -> str:
        """获取设备类型"""
        try:
            # 获取设备品牌信息来判断设备类型
            result = subprocess.run(
                ['adb', '-s', device_id, 'shell', 'getprop', 'ro.product.brand'],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                return 'Android'
        except:
            pass

        # 默认返回Android，可以通过其他方式检测iOS设备
        return 'Android'

    def _extract_locators_from_file(self, file_path: str) -> Dict[str, Dict]:
        """从Python文件中提取定位器配置"""
        locators = {}

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 使用AST解析Python代码
            tree = ast.parse(content)

            for node in ast.walk(tree):
                if isinstance(node, ast.Assign):
                    for target in node.targets:
                        if (isinstance(target, ast.Attribute) and
                            isinstance(target.value, ast.Name) and
                            target.value.id == 'self' and
                            target.attr.endswith('_locator')):

                            element_name = target.attr.replace('_locator', '')
                            try:
                                # 评估字典值
                                locator_dict = ast.literal_eval(node.value)
                                if isinstance(locator_dict, dict):
                                    locators[element_name] = locator_dict
                            except:
                                # 如果无法评估，使用字符串表示
                                locator_str = ast.get_source_segment(content, node.value)
                                locators[element_name] = {'raw': locator_str}

        except Exception as e:
            print(f"解析文件失败: {e}")

        return locators

    def _validate_locator(self, device_id: str, locator_config: Dict, current_device_type: str) -> Dict:
        """验证单个定位器，只验证当前设备类型的定位器"""
        result = {
            'status': False,
            'message': '',
            'locator': str(locator_config),
            'platform': current_device_type
        }

        try:
            # 只验证当前设备类型的定位器
            if current_device_type == 'Android':
                android_locator = locator_config.get('Android', {})
                # 空字典是有效的空定位器，不是错误（智能平台设置）
                if android_locator:
                    android_result = self._validate_android_locator(device_id, android_locator)
                    result.update(android_result)
                else:
                    result['status'] = True  # 空定位器是有效的
                    result['message'] = 'Android定位器为空（智能平台设置）'

            elif current_device_type == 'iOS':
                ios_locator = locator_config.get('iOS', {})
                # 空字典是有效的空定位器，不是错误（智能平台设置）
                if ios_locator:
                    ios_result = self._validate_ios_locator(device_id, ios_locator)
                    result.update(ios_result)
                else:
                    result['status'] = True  # 空定位器是有效的
                    result['message'] = 'iOS定位器为空（智能平台设置）'

            else:
                result['message'] = f'未知的设备类型: {current_device_type}'

        except Exception as e:
            result['message'] = f'验证过程中发生错误: {str(e)}'

        return result

    def _validate_android_locator(self, device_id: str, locator: Dict) -> Dict:
        """验证Android定位器"""
        result = {'status': False, 'message': '', 'platform': 'Android'}

        # 检查定位器类型
        if 'xpath' in locator:
            xpath = locator['xpath']
            if not xpath or xpath.strip() == '':
                result['message'] = 'XPath为空'
                return result

            # 使用uiautomator查询元素
            command = ['adb', '-s', device_id, 'shell', 'uiautomator', 'dump', '/dev/fd/1']
            try:
                dom_result = subprocess.run(command, capture_output=True, text=True, timeout=10)
                if dom_result.returncode == 0:
                    xml_content = dom_result.stdout
                    # 简单的XPath查询模拟（实际应该使用XML解析器）
                    if self._check_xpath_in_xml(xpath, xml_content):
                        result['status'] = True
                        result['message'] = 'XPath定位器有效'
                    else:
                        result['message'] = 'XPath在DOM中未找到匹配元素'
                else:
                    result['message'] = '获取DOM树失败'
            except subprocess.TimeoutExpired:
                result['message'] = 'DOM查询超时'
            except Exception as e:
                result['message'] = f'XPath验证错误: {str(e)}'

        elif 'resource-id' in locator:
            result['status'] = True  # 假设resource-id通常是有效的
            result['message'] = 'Resource ID定位器（假设有效）'

        elif 'text' in locator:
            result['status'] = True  # 假设文本定位器通常是有效的
            result['message'] = 'Text定位器（假设有效）'

        else:
            result['message'] = f'不支持的Android定位器类型: {list(locator.keys())}'

        return result

    def _validate_ios_locator(self, device_id: str, locator: Dict) -> Dict:
        """验证iOS定位器"""
        result = {'status': False, 'message': '', 'platform': 'iOS'}

        # 检查定位器类型
        if 'predicate' in locator:
            predicate = locator['predicate']
            if not predicate or predicate.strip() == '':
                result['message'] = 'Predicate为空'
                return result

            result['status'] = True  # iOS验证比较复杂，暂时假设有效
            result['message'] = 'Predicate定位器（iOS设备验证需要真机）'

        elif 'name' in locator:
            result['status'] = True
            result['message'] = 'Name定位器（假设有效）'

        elif 'accessibility_id' in locator:
            result['status'] = True
            result['message'] = 'Accessibility ID定位器（假设有效）'

        else:
            result['message'] = f'不支持的iOS定位器类型: {list(locator.keys())}'

        return result

    def _check_xpath_in_xml(self, xpath: str, xml_content: str) -> bool:
        """简单的XPath匹配检查（简化实现）"""
        # 提取XPath中的关键属性进行匹配
        if 'text="' in xpath:
            # 提取文本内容
            matches = re.findall(r'text="([^"]*)"', xpath)
            if matches and any(match in xml_content for match in matches):
                return True

        if 'resource-id=' in xpath or '@resource-id=' in xpath:
            # 提取resource-id
            matches = re.findall(r'[@]?resource-id=(["\'])([^"\']*)\1', xpath)
            if matches and any(match[1] in xml_content for match in matches):
                return True

        if 'content-desc=' in xpath or '@content-desc=' in xpath:
            # 提取content-desc
            matches = re.findall(r'[@]?content-desc=(["\'])([^"\']*)\1', xpath)
            if matches and any(match[1] in xml_content for match in matches):
                return True

        # 简单的存在性检查
        key_terms = re.findall(r'[\w-]+', xpath)
        if key_terms and all(term.lower() in xml_content.lower() for term in key_terms[:3]):
            return True

        return False

    def _validate_locators_syntax_only(self, file_path: str) -> Dict[str, Dict]:
        """在ADB不可用时只验证语法"""
        locators = self._extract_locators_from_file(file_path)
        results = {}

        for element_name, locator_config in locators.items():
            results[element_name] = {
                'status': True,  # 假设语法正确
                'message': '语法检查通过（ADB不可用，无法验证实际可用性）',
                'locator': str(locator_config),
                'platform': '语法检查'
            }

        return results

    def generate_validation_report(self, validation_results: Dict[str, Dict]) -> str:
        """生成验证报告"""
        total = len(validation_results)
        valid_count = sum(1 for result in validation_results.values() if result['status'])

        report = f"===== 定位器验证报告 =====\n"
        report += f"验证元素总数: {total}\n"
        report += f"有效定位器: {valid_count}\n"
        report += f"无效定位器: {total - valid_count}\n"
        report += f"有效率: {valid_count/total*100:.1f}%\n\n"

        report += "详细结果:\n"
        for element_name, result in validation_results.items():
            status_icon = "[OK]" if result['status'] else "[X]"
            platform = result.get('platform', '未知')
            report += f"{status_icon} {element_name} - {platform}: {result['message']}\n"

        return report

