#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
代码生成模块 - 按照模板生成Page对象代码
"""

import os
from datetime import datetime
from string import Template
from src.config import get_config
from src.translator import chinese_to_variable_name, translate_filename

class CodeGenerator:
    """按照模板生成Page对象代码"""

    PAGE_TEMPLATE = Template('''# -*- coding: utf-8 -*-
"""
-------------------------------------------------
   File Name   : $filename
   Description : $description
   Create Date : $date
-------------------------------------------------
"""

from common.element import Element
from base.operation import close_obstacle


class $classname(object):

    def __init__(self, device):
        self.d = device
$elements
''')

    @staticmethod
    def translate_page_name(chinese_name):
        """中文页面名转英文命名"""
        # 使用翻译器转换文件名
        return translate_filename(chinese_name.replace('页面', '').replace('页', ''))

    @staticmethod
    def generate_class_name(chinese_name):
        """中文页面名转类名"""
        replace_map = get_config('naming.page_replace_map', {
            '登录': 'Login',
            '注册': 'Register',
            '主页': 'Home',
            '设置': 'Settings',
            '个人中心': 'Profile'
        })

        result = chinese_name
        for cn, en in replace_map.items():
            result = result.replace(cn, en)
        result = result.replace('页面', '').replace('页', '')

        # 如果还有中文，使用翻译器翻译
        if any(ord(c) >= 0x4e00 and ord(c) <= 0x9fff for c in result):
            result = chinese_to_variable_name(result)
            result = result.replace('_', ' ').title().replace(' ', '')

        return f"{result}Page"

    @staticmethod
    def generate_element_name(description):
        """元素描述转变量名"""
        # 使用智能翻译工具将中文描述转换为英文变量名
        return chinese_to_variable_name(description)

    @staticmethod
    def _format_locator(locator):
        """格式化定位器字典为代码字符串"""
        if not locator or all(not v for v in locator.values()):
            return "{}"  # 直接返回空字典，而不是空字符串

        formatted_parts = []
        for k, v in locator.items():
            if v and str(v).strip():  # 只添加非空的定位器
                # 转义字符串中的双引号
                escaped_v = str(v).replace('"', '\\"')
                formatted_parts.append(f"'{k}': \"{escaped_v}\"")

        if not formatted_parts:
            return "{}"  # 直接返回空字典

        return ',\n                '.join(formatted_parts)

    @staticmethod
    def generate_page_file(output_dir, page_description, elements_data, current_device_type=None):
        """生成Page对象文件

        Args:
            output_dir: 输出目录
            page_description: 页面描述
            elements_data: 元素数据
            current_device_type: 当前设备类型 ('Android', 'iOS', None)
        """
        # 使用配置中的输出目录，如果未指定
        if not output_dir:
            output_dir = get_config('generation.output_directory', './pages')

        elements_code = []

        # 限制元素数量
        max_elements = get_config('generation.max_elements', 20)
        elements_data = elements_data[:max_elements]

        for element in elements_data:
            # 使用预处理阶段生成的英文变量名，或者通过翻译生成
            if 'english_name' in element:
                element_name = element['english_name']
            else:
                element_name = CodeGenerator.generate_element_name(element['description'])

            # 获取原始定位器
            android_locator = element.get('android_locator', {})
            ios_locator = element.get('ios_locator', {})

            # 根据当前设备平台智能设置定位器值
            if current_device_type == 'Android':
                # Android设备：保留Android定位器，iOS设为空对象
                android_block = CodeGenerator._format_locator(android_locator)
                ios_block = "{}"  # iOS平台设为空对象
            elif current_device_type == 'iOS':
                # iOS设备：保留iOS定位器，Android设为空对象
                android_block = "{}"  # Android平台设为空对象
                ios_block = CodeGenerator._format_locator(ios_locator)
            else:
                # 无设备信息：保留两个平台的定位器
                android_block = CodeGenerator._format_locator(android_locator)
                ios_block = CodeGenerator._format_locator(ios_locator)

            # 生成定位器代码，正确处理空定位器格式
            # 只有当有内容时才使用嵌套格式
            if android_block != "{}":
                android_code = f"{{\n                {android_block}\n            }}"
            else:
                android_code = "{}"

            if ios_block != "{}":
                ios_code = f"{{\n                {ios_block}\n            }}"
            else:
                # 空iOS定位器使用简单的单层花括号加注释
                ios_code = "{}  #     为空 后续补充"

            element_code = f"""
        # {element['description']}
        self.{element_name}_locator = {{
            'Android': {android_code},
            'iOS': {ios_code}
        }}
        self.{element_name} = Element(self.d, self.{element_name}_locator)"""
            elements_code.append(element_code)

        filename = f"{CodeGenerator.translate_page_name(page_description)}_page.py"
        classname = CodeGenerator.generate_class_name(page_description)

        content = CodeGenerator.PAGE_TEMPLATE.substitute(
            filename=filename,
            description=page_description,
            date=datetime.now().strftime('%m/%d/%y'),
            classname=classname,
            elements=''.join(elements_code)
        )

        os.makedirs(output_dir, exist_ok=True)
        file_path = os.path.join(output_dir, filename)

        # 检查是否覆盖现有文件
        overwrite = get_config('generation.overwrite_existing', False)
        if os.path.exists(file_path) and not overwrite:
            # 生成新文件名
            counter = 1
            base_name = filename.replace('.py', '')
            while os.path.exists(file_path):
                filename = f"{base_name}_{counter}.py"
                file_path = os.path.join(output_dir, filename)
                counter += 1

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return file_path, filename, classname

