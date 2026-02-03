#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI分析服务模块 - 调用大模型API进行页面元素识别和分析
"""

import os
import json
import base64
import time
from typing import Dict, List, Optional
import requests
from src.config import get_config

class AIService:
    """AI分析服务"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or get_config('ai.api_key') or os.getenv('OPENAI_API_KEY') or os.getenv('QWEN3_VL_API_KEY')
        self.provider = get_config('ai.provider', 'openai')
        self.model = get_config('ai.model', 'gpt-4-vision-preview')
        self.qwen3_vl_model = get_config('ai.qwen3_vl_model', 'qwen-vl-plus')
        self.qwen3_vl_base_url = get_config('ai.qwen3_vl_base_url', 'https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation')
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
            print("未设置API密钥，使用模拟分析")
            return self._mock_analysis(page_description)

        try:
            # 读取并编码截图
            with open(screenshot_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode('utf-8')

            # 构建AI请求
            prompt = self._build_analysis_prompt(dom_tree, page_description)

            # 根据提供商调用不同的API
            if self.provider == 'qwen3_vl':
                response = self._call_qwen3_vl_api(image_data, prompt)
            else:
                response = self._call_vision_api(image_data, prompt)

            return self._parse_ai_response(response)

        except Exception as e:
            print(f"AI分析失败: {e}")
            return self._mock_analysis(page_description)

    def _build_analysis_prompt(self, dom_tree: str, page_description: str) -> str:
        """构建分析提示词"""
        return f"""请仔细分析这个移动应用页面截图和DOM树，识别页面上的所有可见和可交互元素。

页面功能描述: {page_description}

DOM树信息(只包含相关节点):
{self._simplify_dom_tree(dom_tree)}

请全面识别以下18种类型的元素（尽量识别更多元素）：
1. 导航栏元素（返回按钮、标题、菜单图标）
2. 搜索框和输入区域
3. 按钮（主要按钮、次要按钮、图标按钮）
4. 标签页/Tab栏（包括选中状态）
5. 列表项和卡片（头像、标题、描述、图片）
6. 图标按钮（收藏、点赞、分享、评论等）
7. 文本框和文本标签
8. 图片和头像
9. 进度条和滑块
10. 开关和复选框
11. 下拉菜单和选择器
12. 底部导航栏的所有标签
13. 状态栏信息（时间、信号、电池）
14. 弹窗和对话框元素
15. 广告横幅和推广内容
16. 未读消息徽章和红点
17. 进度指示器和加载动画
18. 手势操作区域（左滑、右滑等）

对于每个识别出的元素，请提供详细定位信息：
- 元素描述（清晰的中文描述，包含功能说明）
- Android定位器（优先顺序：resource-id > content-desc > text > xpath）
- iOS定位器（优先顺序：accessibility-id > label > name > predicate）

定位策略：
- 尽可能使用稳定属性（resource-id, accessibility-id）
- 避免使用绝对位置和索引定位
- 对于重复元素，使用相对定位或包含文本
- 确保定位器具有唯一性

请返回详细的JSON格式，至少识别12个以上元素：

{{
    "elements": [
        {{
            "description": "详细的中文功能描述（如：顶部搜索框，用于输入搜索内容）",
            "android_locator": {{
                "resource-id": "com.example.app:id/search_bar",
                "xpath": "//android.widget.EditText[@resource-id='com.example.app:id/search_bar']"
            }},
            "ios_locator": {{
                "name": "search_bar",
                "predicate": "name == 'search_bar'"
            }}
        }}
    ]
}}"""

    def _simplify_dom_tree(self, dom_tree: str) -> str:
        """简化DOM树，提取关键信息"""
        # 在实际实现中，这里应该解析XML并提取重要属性
        # 目前返回原始内容的前1000字符作为演示
        return dom_tree[:1000] if dom_tree else "无DOM树数据"

    def _call_qwen3_vl_api(self, image_data: str, prompt: str) -> Dict:
        """调用Qwen3-VL API"""
        if not self.api_key:
            raise ValueError("未设置Qwen3-VL API密钥")

        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}',
            'X-DashScope-Security-Token': os.getenv('QWEN3_VL_SECURITY_TOKEN', '')  # 如需STS token
        }

        payload = {
            "model": self.qwen3_vl_model,
            "input": {
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"image": f"data:image/jpeg;base64,{image_data}"},
                            {"text": prompt}
                        ]
                    }
                ]
            },
            "parameters": {
                "result_format": "message"
            }
        }

        response = requests.post(
            self.qwen3_vl_base_url,
            headers=headers,
            json=payload,
            timeout=self.timeout
        )
        response.raise_for_status()

        return response.json()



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
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()

    def _parse_ai_response(self, response: Dict) -> List[Dict]:
        """解析AI响应"""
        try:
            # 处理Qwen3-VL响应格式
            if 'output' in response and 'choices' not in response:
                # Qwen3-VL响应格式
                content = response['output']['choices'][0]['message']['content']
                if isinstance(content, list):
                    # 多模态内容，提取文本部分
                    text_parts = [c['text'] for c in content if c.get('text')]
                    content = ' '.join(text_parts)
            else:
                # OpenAI响应格式
                content = response['choices'][0]['message']['content']

            # 提取JSON部分
            start = content.find('{')
            end = content.rfind('}') + 1
            if start == -1 or end == 0:
                raise ValueError("未找到JSON内容")

            json_str = content[start:end]
            data = json.loads(json_str)
            return data.get('elements', [])
        except (KeyError, IndexError, json.JSONDecodeError, ValueError) as e:
            print(f"解析AI响应失败: {e}")
            print(f"原始响应: {response}")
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
        elif '首页' in page_description or '主页' in page_description:
            # 首页特有的丰富元素
            return [
                # 顶部区域
                {
                    'description': '顶部搜索框，用于搜索用户和内容',
                    'android_locator': {'resource-id': 'com.yotoe.app:id/search_bar'},
                    'ios_locator': {'name': 'search_bar'}
                },
                {
                    'description': '热门标签页，默认选中状态',
                    'android_locator': {'xpath': '//android.widget.TextView[@text="热门"]'},
                    'ios_locator': {'predicate': 'label == "热门"'}
                },
                {
                    'description': '关注按钮标签页',
                    'android_locator': {'xpath': '//android.widget.TextView[@text="关注"]'},
                    'ios_locator': {'predicate': 'label == "关注"'}
                },
                {
                    'description': '小游戏标签页',
                    'android_locator': {'xpath': '//android.widget.TextView[@text="小游戏"]'},
                    'ios_locator': {'predicate': 'label == "小游戏"'}
                },
                {
                    'description': '派对标签页',
                    'android_locator': {'xpath': '//android.widget.TextView[@text="派对"]'},
                    'ios_locator': {'predicate': 'label == "派对"'}
                },
                {
                    'description': '扩列标签页',
                    'android_locator': {'xpath': '//android.widget.TextView[@text="扩列"]'},
                    'ios_locator': {'predicate': 'label == "扩列"'}
                },
                {
                    'description': '开黑标签页',
                    'android_locator': {'xpath': '//android.widget.TextView[@text="开黑"]'},
                    'ios_locator': {'predicate': 'label == "开黑"'}
                },
                # 内容区域
                {
                    'description': '第一个帖子作者头像',
                    'android_locator': {'resource-id': 'com.yotoe.app:id/avatar_1'},
                    'ios_locator': {'name': 'first_post_avatar'}
                },
                {
                    'description': '第一个帖子标题文本',
                    'android_locator': {'resource-id': 'com.yotoe.app:id/title_1'},
                    'ios_locator': {'name': 'first_post_title'}
                },
                {
                    'description': '第一个帖子内容文本',
                    'android_locator': {'resource-id': 'com.yotoe.app:id/content_1'},
                    'ios_locator': {'name': 'first_post_content'}
                },
                {
                    'description': '点赞按钮（第一个帖子）',
                    'android_locator': {'resource-id': 'com.yotoe.app:id/like_btn_1'},
                    'ios_locator': {'name': 'like_button_1'}
                },
                {
                    'description': '评论按钮（第一个帖子）',
                    'android_locator': {'resource-id': 'com.yotoe.app:id/comment_btn_1'},
                    'ios_locator': {'name': 'comment_button_1'}
                },
                {
                    'description': '分享按钮（第一个帖子）',
                    'android_locator': {'resource-id': 'com.yotoe.app:id/share_btn_1'},
                    'ios_locator': {'name': 'share_button_1'}
                },
                # 底部导航栏
                {
                    'description': '底部导航栏的娱乐标签',
                    'android_locator': {'xpath': '//android.widget.TextView[@text="娱乐"]'},
                    'ios_locator': {'predicate': 'label == "娱乐"'}
                },
                {
                    'description': '底部导航栏的交友标签',
                    'android_locator': {'xpath': '//android.widget.TextView[@text="交友"]'},
                    'ios_locator': {'predicate': 'label == "交友"'}
                },
                {
                    'description': '底部导航栏的发现标签',
                    'android_locator': {'xpath': '//android.widget.TextView[@text="发现"]'},
                    'ios_locator': {'predicate': 'label == "发现"'}
                },
                {
                    'description': '底部导航栏的消息标签',
                    'android_locator': {'xpath': '//android.widget.TextView[@text="消息"]'},
                    'ios_locator': {'predicate': 'label == "消息"'}
                },
                {
                    'description': '底部导航栏的我的标签',
                    'android_locator': {'xpath': '//android.widget.TextView[@text="我的"]'},
                    'ios_locator': {'predicate': 'label == "我的"'}
                },
                # 其他元素
                {
                    'description': '领取金币弹窗按钮',
                    'android_locator': {'xpath': '//android.widget.Button[@text="领200金币"]'},
                    'ios_locator': {'predicate': 'label == "领200金币"'}
                },
                {
                    'description': '刷新按钮，下拉刷新内容',
                    'android_locator': {'resource-id': 'com.yotoe.app:id/refresh_button'},
                    'ios_locator': {'name': 'refresh_button'}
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

