# -*- coding: utf-8 -*-
"""
-------------------------------------------------
   File Name   : login_page.py
   Description : 登录页面
   Create Date : 02/02/26
-------------------------------------------------
"""

from common.element import Element
from base.operation import close_obstacle


class YoLoginPage(object):

    def __init__(self, device):
        self.d = device

        # 隐私协议同意按钮
        self.privacy_agree_locator = {
            'Android': {
                'xpath': '//*[@text="同意"]'
            },
            'iOS': {
                'predicate': 'label == "同意"'
            }
        }
        self.privacy_agree = Element(self.d, self.privacy_agree_locator)
        # 登录页面勾选隐私协议按钮
        self.login_check_privacy_locator = {
            'Android': {
                'xpath': '//android.widget.CheckBox[@content-desc="cb_login_agree"]'
            },
            'iOS': {
                'name': 'checkPrivacyPolicy'
            }
        }
        self.login_check_privacy = Element(self.d, self.login_check_privacy_locator)
        # 隐私协议不同意并退出
        self.privacy_disagree_exit_locator = {
            'Android': {
                'xpath': '//android.widget.TextView[@text="不同意并退出应用"]'
            },
            'iOS': {
                'predicate': ''
            }
        }
        self.privacy_disagree_exit = Element(self.d, self.privacy_disagree_exit_locator)
        # Phone number input
        self.phone_input_locator = {
            'Android': {
                'resource-id': 'phone_input'
            },
            'iOS': {
                'name': 'phoneInput'
            }
        }
        self.phone_input = Element(self.d, self.phone_input_locator)
        # Password input
        self.password_input_locator = {
            'Android': {
                'resource-id': 'password_input'
            },
            'iOS': {
                'name': 'passwordInput'
            }
        }
        self.password_input = Element(self.d, self.password_input_locator)
