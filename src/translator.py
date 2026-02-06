#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
翻译工具 - 使用百度翻译API进行中文到英文的翻译
完全基于API翻译，不使用静态映射
"""

import re
import hashlib
import random
import time
import requests
import yaml
import os
from typing import Optional

class BaiduTranslator:
    """百度翻译API调用工具"""

    def __init__(self, app_id: str = None, secret_key: str = None):
        """
        初始化百度翻译器

        Args:
            app_id: 百度翻译API的APP ID
            secret_key: 百度翻译API的密钥
        """
        self.app_id = app_id
        self.secret_key = secret_key
        self.url = "https://fanyi-api.baidu.com/api/trans/vip/translate"

        # 尝试从配置文件加载
        if not self.app_id or not self.secret_key:
            self._load_config()

        # 翻译缓存，避免重复API调用
        self._cache = {}

    def _load_config(self):
        """从配置文件加载百度翻译API配置"""
        config_paths = ['config.yaml', 'config.yml', '../config.yaml']

        for config_path in config_paths:
            if os.path.exists(config_path):
                try:
                    with open(config_path, 'r', encoding='utf-8') as f:
                        config = yaml.safe_load(f)

                    if config and 'baidu_translate' in config:
                        baidu_config = config['baidu_translate']
                        self.app_id = baidu_config.get('app_id', '')
                        self.secret_key = baidu_config.get('secret_key', '')
                        if baidu_config.get('url'):
                            self.url = baidu_config['url']
                        break
                except Exception as e:
                    print(f"[WARNING] Failed to load config: {e}")

    def _generate_sign(self, query: str, salt: str) -> str:
        """
        生成百度翻译API签名

        Args:
            query: 待翻译文本
            salt: 随机数

        Returns:
            MD5签名
        """
        sign_str = self.app_id + query + salt + self.secret_key
        md5_obj = hashlib.md5(sign_str.encode('utf-8'))
        return md5_obj.hexdigest()

    def translate(self, text: str, from_lang: str = 'zh', to_lang: str = 'en') -> Optional[str]:
        """
        调用百度翻译API进行翻译

        Args:
            text: 待翻译文本
            from_lang: 源语言，默认中文
            to_lang: 目标语言，默认英文

        Returns:
            翻译结果，失败返回None
        """
        # 检查配置
        if not self.app_id or not self.secret_key:
            print("[WARNING] Baidu Translate API not configured. Please set app_id and secret_key in config.yaml")
            return None

        # 检查缓存
        cache_key = f"{text}_{from_lang}_{to_lang}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        try:
            # 生成随机数和签名
            salt = str(random.randint(32768, 65536))
            sign = self._generate_sign(text, salt)

            # 构造请求参数
            params = {
                'q': text,
                'from': from_lang,
                'to': to_lang,
                'appid': self.app_id,
                'salt': salt,
                'sign': sign
            }

            # 发送请求
            response = requests.get(self.url, params=params, timeout=10)
            result = response.json()

            # 检查错误
            if 'error_code' in result:
                error_code = result.get('error_code')
                error_msg = result.get('error_msg', 'Unknown error')
                print(f"[ERROR] Baidu Translate API error: {error_code} - {error_msg}")
                return None

            # 提取翻译结果
            if 'trans_result' in result and len(result['trans_result']) > 0:
                translated = result['trans_result'][0]['dst']
                # 缓存结果
                self._cache[cache_key] = translated
                return translated

            return None

        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Network error during translation: {e}")
            return None
        except Exception as e:
            print(f"[ERROR] Translation failed: {e}")
            return None


class Translator:
    """翻译工具 - 将中文描述转换为英文变量名"""

    def __init__(self):
        self._baidu = BaiduTranslator()

    def chinese_to_english(self, text: str) -> str:
        """
        将中文文本翻译成英文变量名

        Args:
            text: 中文文本

        Returns:
            英文变量名
        """
        # 先清理文本
        cleaned_text = self._clean_text(text)

        # 如果没有中文，直接格式化返回
        if not self._has_chinese(cleaned_text):
            return self._format_variable_name(cleaned_text)

        # 使用百度翻译API
        translated = self._baidu.translate(cleaned_text, 'zh', 'en')

        if translated:
            return self._format_variable_name(translated)

        # 如果翻译失败，使用拼音或生成唯一标识
        return self._fallback_translate(cleaned_text)

    def _has_chinese(self, text: str) -> bool:
        """检查文本是否包含中文"""
        return any('\u4e00' <= char <= '\u9fff' for char in text)

    def _clean_text(self, text: str) -> str:
        """清理文本，移除特殊字符和多余空格"""
        # 移除括号和特殊字符
        text = re.sub(r'[【】（）()《》""''\[\]]', ' ', text)
        # 将特殊分隔符转换为空格
        text = text.replace('/', ' or ')
        text = text.replace('\\', ' ')
        # 处理连接词
        text = text.replace('及', ' and ')
        text = text.replace('与', ' and ')
        text = text.replace('和', ' and ')
        text = text.replace('或者', ' or ')
        text = text.replace('或', ' or ')
        # 移除多余空格
        text = re.sub(r'\s+', ' ', text.strip())
        return text

    def _fallback_translate(self, text: str) -> str:
        """
        翻译失败时的fallback方案
        使用拼音或生成唯一标识符
        """
        try:
            # 尝试使用pypinyin库
            from pypinyin import lazy_pinyin
            pinyin_list = lazy_pinyin(text)
            result = '_'.join(pinyin_list)
            return self._format_variable_name(result)
        except ImportError:
            # 如果没有安装pypinyin，生成唯一标识符
            import hashlib
            hash_str = hashlib.md5(text.encode('utf-8')).hexdigest()[:8]
            return f"element_{hash_str}"

    def _format_variable_name(self, english_text: str) -> str:
        """将英文文本格式化为变量名（最多4个单词）"""
        # 提取前4个单词
        words = re.findall(r'\b\w+\b', english_text.lower())[:4]
        variable_name = '_'.join(words)

        # 移除标点符号，只保留字母数字和下划线
        variable_name = re.sub(r'[^\w]', '_', variable_name)
        # 清理多余下划线
        variable_name = re.sub(r'_+', '_', variable_name).strip('_')

        # 如果变量名无效或为空，返回默认值
        if not variable_name or not re.match(r'^[a-zA-Z_]', variable_name):
            return 'element'

        return variable_name


# 全局实例
_translator_instance = None

def get_translator() -> Translator:
    """获取翻译器单例"""
    global _translator_instance
    if _translator_instance is None:
        _translator_instance = Translator()
    return _translator_instance

def chinese_to_variable_name(text: str) -> str:
    """
    公开接口：将中文描述转换为英文变量名

    Args:
        text: 中文描述文本

    Returns:
        符合Python命名规范的英文变量名
    """
    return get_translator().chinese_to_english(text)


def translate_filename(chinese_name: str) -> str:
    """
    翻译文件名中的中文

    Args:
        chinese_name: 包含中文的文件名

    Returns:
        英文文件名
    """
    # 分离文件名和扩展名
    if '.' in chinese_name:
        name_part, ext = chinese_name.rsplit('.', 1)
        translated_name = chinese_to_variable_name(name_part)
        return f"{translated_name}.{ext}"
    else:
        return chinese_to_variable_name(chinese_name)


