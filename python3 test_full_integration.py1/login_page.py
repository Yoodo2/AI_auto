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


class YologinPage(object):

    def __init__(self, device):
        self.d = device

        # 隐私协议同意按钮
        self.privacyagree_locator = {
            'Android': {
                'xpath': '//*[@text="同意"]'
            },
            'iOS': {
                'predicate': 'label == "同意"'
            }
        }
        self.privacyagree = Element(self.d, self.privacyagree_locator)
        # 登录页面勾选隐私协议按钮
        self.login页面checkprivacy_locator = {
            'Android': {
                'xpath': '//android.widget.CheckBox[@content-desc="cb_login_agree"]'
            },
            'iOS': {
                'name': 'checkPrivacyPolicy'
            }
        }
        self.login页面checkprivacy = Element(self.d, self.login页面checkprivacy_locator)
        # 隐私协议不同意并退出
        self.privacy不agreeexit_locator = {
            'Android': {
                'xpath': '//android.widget.TextView[@text="不同意并退出应用"]'
            },
            'iOS': {
                'predicate': ''
            }
        }
        self.privacy不agreeexit = Element(self.d, self.privacy不agreeexit_locator)
        # 手机号输入框
        self.手机号_locator = {
            'Android': {
                'resource-id': 'phone_input'
            },
            'iOS': {
                'name': 'phoneInput'
            }
        }
        self.手机号 = Element(self.d, self.手机号_locator)
        # 密码输入框
        self.密码_locator = {
            'Android': {
                'resource-id': 'password_input'
            },
            'iOS': {
                'name': 'passwordInput'
            }
        }
        self.密码 = Element(self.d, self.密码_locator)
