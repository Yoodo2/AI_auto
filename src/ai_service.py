#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI分析服务模块 - 调用大模型API进行页面元素识别和分析
"""

import os
import json
import base64
from typing import Dict, List, Optional
import requests
from config import get_config

class AIService:
    """AI分析服务"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or get_config('ai.api_key') or os.getenv('OPENAI_API_KEY')
        self.provider = get_config('ai.provider', 'openai')
        self.model = get_config('ai.model', 'gpt-4-vision-preview')
        self.timeout = get_config('ai.timeout', 30)
        self.base_url = "https://api.openai.com/v1"

    def analyze_page_elements(self, screenshot_path: str, dom_tree: str,
                            page_description: str) -> Optional[List[Dict]]:
        """
        分析页面元素
        Args:
            screenshot_path: 截图文件路径
            dom_tree: DOM树XML内容
            page_description: 页面功能描述
        Returns:
            元素列表，包含定位信息
        """
        if not self.api_key:
            print("未设置OpenAI API密钥，使用模拟分析")
            return self._mock_analysis(page_description)

        try:
            # 读取并编码截图
            with open(screenshot_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode('utf-8')

            # 构建AI请求
            prompt = self._build_analysis_prompt(dom_tree, page_description)

            response = self._call_vision_api(image_data, prompt)
            return self._parse_ai_response(response)

        except Exception as e:
            print(f"AI分析失败: {e}")
            return self._mock_analysis(page_description)

    def _build_analysis_prompt(self, dom_tree: str, page_description: str) -> str:
        """构建分析提示词"""
        return f"""请分析这个移动应用页面截图和对应的DOM树，识别出用户可交互的重要元素。

页面功能描述: {page_description}

DOM树信息(只包含相关节点):
{self._simplify_dom_tree(dom_tree)}

请识别以下类型的元素：
1. 按钮(Button) - 可点击的交互元素
2. 输入框(Input) - 文本输入区域  
3. 复选框(Checkbox) - 选择框
4. 文本(Text) - 重要的显示文本
5. 图片(Image) - 可点击的图片
6. 列表(List) - 可滚动的列表容器

对于每个识别出的元素，请提供：
- 元素描述（中文）
- Android定位器（优先使用resource-id，其次content-desc，最后xpath）
- iOS定位器（优先使用accessibility-id，其次predicate）

请用JSON格式返回，结构如下：
{{
    "elements": [
        {{
            "description": "元素功能描述",
            "android_locator": {{"xpath": "定位表达式"}},
            "ios_locator": {{"predicate": "定位表达式"}}
        }}
    ]
}}"""

    def _simplify_dom_tree(self, dom_tree: str) -> str:
        """简化DOM树，提取关键信息"""
        # 在实际实现中，这里应该解析XML并提取重要属性
        # 目前返回原始内容的前1000字符作为演示
        return dom_tree[:1000] if dom_tree else "无DOM树数据"

    def _call_vision_api(self, image_data: str, prompt: str) -> Dict:
        """调用OpenAI Vision API"""
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        }

        payload = {
            "model": "gpt-4-vision-preview",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_data}"
                            }
                        }
                    ]
                }
            ],
            "max_tokens": 2000
        }

        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json()

    def _parse_ai_response(self, response: Dict) -> List[Dict]:
        """解析AI响应"""
        try:
            content = response['choices'][0]['message']['content']
            # 提取JSON部分
            start = content.find('{')
            end = content.rfind('}') + 1
            json_str = content[start:end]

            data = json.loads(json_str)
            return data.get('elements', [])
        except (KeyError, IndexError, json.JSONDecodeError) as e:
            print(f"解析AI响应失败: {e}")
            return []

    def _mock_analysis(self, page_description: str) -> List[Dict]:
        """模拟AI分析结果（用于演示）"""
        if '登录' in page_description:
            return [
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
                },
                {
                    'description': '手机号输入框',
                    'android_locator': {'resource-id': 'phone_input'},
                    'ios_locator': {'name': 'phoneInput'}
                },
                {
                    'description': '密码输入框',
                    'android_locator': {'resource-id': 'password_input'},
                    'ios_locator': {'name': 'passwordInput'}
                }
            ]
        else:
            # 通用页面元素
            return [
                {
                    'description': '确认按钮',
                    'android_locator': {'xpath': '//*[@text="确认"]'},
                    'ios_locator': {'predicate': 'label == "确认"'}
                },
                {
                    'description': '取消按钮',
                    'android_locator': {'xpath': '//*[@text="取消"]'},
                    'ios_locator': {'predicate': 'label == "取消"'}
                }
            ]

def main():
    """测试AI服务功能"""
    ai = AIService()
    print("=== AI服务测试 ===")

    # 模拟分析
    elements = ai._mock_analysis("登录页面")
    print(f"模拟分析结果: {len(elements)} 个元素")
    for element in elements:
        print(f"  - {element['description']}")

if __name__ == '__main__':
    main()