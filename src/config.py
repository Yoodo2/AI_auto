#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理模块 - 管理和加载应用配置
"""

import os
import yaml
from typing import Dict, Any, Optional

class ConfigManager:
    """配置管理器"""

    def __init__(self, config_file: str = "config.yaml"):
        self.config_file = config_file
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        default_config = {
            'ai': {
                'provider': 'openai',
                'api_key': os.getenv('OPENAI_API_KEY', ''),
                'model': 'gpt-4-vision-preview',
                'qwen3_vl_model': 'qwen-vl-plus',
                'qwen3_vl_base_url': 'https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation',
                'timeout': 30
            },
            'device': {
                'preferred_platform': 'android',
                'screenshot_quality': 'high',
                'dom_timeout': 10
            },
            'generation': {
                'max_elements': 20,
                'min_confidence': 0.8,
                'output_directory': './pages'
            },
            'logging': {
                'level': 'INFO',
                'file': 'ai_page_generator.log'
            }
        }

        # 尝试加载用户配置文件
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    user_config = yaml.safe_load(f) or {}
                # 合并配置
                return self._merge_config(default_config, user_config)
            except Exception as e:
                print(f"加载配置文件失败: {e}")

        return default_config

    def _merge_config(self, default: Dict, user: Dict) -> Dict:
        """递归合并配置"""
        result = default.copy()
        for key, value in user.items():
            if isinstance(value, dict) and key in result and isinstance(result[key], dict):
                result[key] = self._merge_config(result[key], value)
            else:
                result[key] = value
        return result

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key: str, value: Any) -> None:
        """设置配置值"""
        keys = key.split('.')
        config = self.config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value

    def save(self) -> bool:
        """保存配置到文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
            return True
        except Exception as e:
            print(f"保存配置文件失败: {e}")
            return False

# 全局配置实例
config = ConfigManager()

def get_config(key: str, default: Any = None) -> Any:
    """获取配置的便捷函数"""
    return config.get(key, default)