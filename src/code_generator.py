#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
代码生成模块 - 按照模板生成Page对象代码
"""

import os
from datetime import datetime
from string import Template
from config import get_config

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
        # 从配置中获取替换映射
        replace_map = get_config('naming.replace_map', {
            '登录': 'login',
            '注册': 'register',
            '主页': 'home',
            '设置': 'settings',
            '个人中心': 'profile'
        })

        result = chinese_name
        for cn, en in replace_map.items():
            result = result.replace(cn, en)
        return result.replace('页面', '').replace('页', '').lower()

    @staticmethod
    def generate_class_name(chinese_name):
        """中文页面名转类名"""
        replace_map = get_config('naming.replace_map', {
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
        return f"Yo{result}Page"

    @staticmethod
    def generate_element_name(description):
        """元素描述转变量名"""
        # 从配置中获取命名规则
        replace_map = get_config('naming.replace_map', {
            '隐私协议': 'privacy',
            '同意': 'agree',
            '不同意': 'disagree',
            '勾选': 'check',
            '登录': 'login',
            '并退出': 'exit'
        })
        ignore_words = get_config('naming.ignore_words', ['按钮', '输入框', '文本', '图片'])

        # 先替换中文字词
        result = description
        for cn, en in replace_map.items():
            result = result.replace(cn, en)

        # 删除忽略词
        for word in ignore_words:
            result = result.replace(word, '')

        # 清理多余空格和下划线
        result = result.strip().replace(' ', '_').replace('__', '_').strip('_').lower()
        return result if result else 'element'

    @staticmethod
    def _format_locator(locator):
        """格式化定位器字典为代码字符串"""
        if not locator:
            return "'predicate': ''"
        return ',\n                '.join(f"'{k}': '{v}'" for k, v in locator.items())

    @staticmethod
    def generate_page_file(output_dir, page_description, elements_data):
        """生成Page对象文件"""
        # 使用配置中的输出目录，如果未指定
        if not output_dir:
            output_dir = get_config('generation.output_directory', './pages')

        elements_code = []

        # 限制元素数量
        max_elements = get_config('generation.max_elements', 20)
        elements_data = elements_data[:max_elements]

        for element in elements_data:
            element_name = CodeGenerator.generate_element_name(element['description'])

            element_code = f"""
        # {element['description']}
        self.{element_name}_locator = {{
            'Android': {{
                {CodeGenerator._format_locator(element.get('android_locator', {}))}
            }},
            'iOS': {{
                {CodeGenerator._format_locator(element.get('ios_locator', {}))}
            }}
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

def main():
    """主函数 - 交互式生成Page文件"""
    print("=== Page对象AI生成工具 ===")

    # 用户输入
    page_description = input("1. 请输入页面功能描述（中文，如：登录页面）：").strip()
    if not page_description:
        page_description = "登录页面"

    output_dir = input("3. 请输入输出目录 [./pages]: ").strip()
    if not output_dir:
        output_dir = "./pages"

    # 模拟AI分析结果 - 实际应从AI模块获取
    print("4. 开始分析页面...")
    print("   - 模拟AI分析中...")

    # 示例元素数据
    elements_data = [
        {
            'description': '隐私协议同意按钮',
            'android_locator': {'xpath': '//*[@text="同意"]'},
            'ios_locator': {'predicate': 'label == "同意"'}
        },
        {
            'description': '登录页面勾选隐私协议按钮',
            'android_locator': {'xpath': '//android.widget.CheckBox[@content-desc="cb_login_agree"]'},
            'ios_locator': {'name': 'checkPrivacyPolicy'}
        },
        {
            'description': '隐私协议不同意并退出',
            'android_locator': {'xpath': '//android.widget.TextView[@text="不同意并退出应用"]'},
            'ios_locator': {'predicate': ''}
        }
    ]

    print(f"5. 分析完成，发现{len(elements_data)}个可交互元素")

    file_path, filename, classname = CodeGenerator.generate_page_file(output_dir, page_description, elements_data)

    print(f"6. 生成预览（文件名：{filename}，类名：{classname}）")
    confirm = input("   确认生成？[Y/n]: ").strip().lower()

    if confirm in ['', 'y', 'yes']:
        print(f"7. 生成成功！文件已保存到：{file_path}")
    else:
        os.remove(file_path)
        print("已取消生成")

if __name__ == '__main__':
    main()