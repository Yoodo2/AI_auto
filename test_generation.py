#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试代码生成功能
"""

from generate_page import CodeGenerator

# 测试数据
page_description = "登录页面"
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

# 生成文件
file_path, filename, classname = CodeGenerator.generate_page_file('./test_output', page_description, elements_data)

print(f"生成成功！")
print(f"文件名: {filename}")
print(f"类名: {classname}")
print(f"文件路径: {file_path}")

# 显示生成的内容
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()
    print("\n生成的内容预览:")
    print("=" * 50)
    print(content)
    print("=" * 50)