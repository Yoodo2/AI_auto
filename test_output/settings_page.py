# -*- coding: utf-8 -*-
"""
-------------------------------------------------
   File Name   : settings_page.py
   Description : 设置页面
   Create Date : 02/02/26
-------------------------------------------------
"""

from common.element import Element
from base.operation import close_obstacle


class YoSettingsPage(object):

    def __init__(self, device):
        self.d = device

        # 确认按钮
        self.确认_locator = {
            'Android': {
                'xpath': '//*[@text="确认"]'
            },
            'iOS': {
                'predicate': 'label == "确认"'
            }
        }
        self.确认 = Element(self.d, self.确认_locator)
        # 取消按钮
        self.取消_locator = {
            'Android': {
                'xpath': '//*[@text="取消"]'
            },
            'iOS': {
                'predicate': 'label == "取消"'
            }
        }
        self.取消 = Element(self.d, self.取消_locator)
