#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通用的元素封装类 - 提供页面元素的操作封装
"""

class Element:
    """页面元素封装类"""

    def __init__(self, device, locator_config):
        """
        Args:
            device: 设备对象
            locator_config: 定位器配置字典
                           {'Android': {'xpath': '...'}, 'iOS': {'predicate': '...'}}
        """
        self.device = device
        self.locator_config = locator_config

    def click(self):
        """点击元素"""
        # 根据平台选择定位器
        if hasattr(self.device, 'platform'):
            platform = self.device.platform
        else:
            platform = 'Android'  # 默认Android

        locator = self.locator_config.get(platform, {})

        # 检查定位器是否有效
        if not locator or all(not v for v in locator.values()):
            print(f"⚠️  警告: {platform}平台的定位器为空，无法执行点击操作")
            return False

        print(f"点击元素 - 平台: {platform}, 定位器: {locator}")
        # 实际实现中会根据具体框架调用点击操作
        return True

    def send_keys(self, text):
        """输入文本"""
        if hasattr(self.device, 'platform'):
            platform = self.device.platform
        else:
            platform = 'Android'

        locator = self.locator_config.get(platform, {})

        # 检查定位器是否有效
        if not locator or all(not v for v in locator.values()):
            print(f"⚠️  警告: {platform}平台的定位器为空，无法执行输入操作")
            return False

        print(f"输入文本: {text} - 平台: {platform}, 定位器: {locator}")
        return True

    def is_displayed(self):
        """检查元素是否显示"""
        return True  # 简化实现