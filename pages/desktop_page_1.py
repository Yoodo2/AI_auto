# -*- coding: utf-8 -*-
"""
-------------------------------------------------
   File Name   : desktop_page.py
   Description : 桌面
   Create Date : 02/03/26
-------------------------------------------------
"""

from common.element import Element
from base.operation import close_obstacle


class DesktopPage(object):

    def __init__(self, device):
        self.d = device

        # 状态栏，显示时间、网络信号和电池电量
        self.status_bar_displaying_time_locator = {
            'Android': {
                'xpath': "//android.widget.LinearLayout[@resource-id='com.android.systemui:id/status_bar']"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.status_bar_displaying_time = Element(self.d, self.status_bar_displaying_time_locator)
        # 微信应用图标，带有未读消息提示（22条）
        self.wechat_application_icon_with_locator = {
            'Android': {
                'resource-id': "com.tencent.mm:id/fb"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.wechat_application_icon_with = Element(self.d, self.wechat_application_icon_with_locator)
        # 电话应用图标
        self.phone_application_icon_locator = {
            'Android': {
                'resource-id': "com.android.dialer:id/dialpad_button"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.phone_application_icon = Element(self.d, self.phone_application_icon_locator)
        # 相机应用图标
        self.camera_application_icon_locator = {
            'Android': {
                'resource-id': "com.android.camera2:id/camera_app_icon"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.camera_application_icon = Element(self.d, self.camera_application_icon_locator)
        # 信息应用图标
        self.information_application_icon_locator = {
            'Android': {
                'resource-id': "com.android.mms:id/icon"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.information_application_icon = Element(self.d, self.information_application_icon_locator)
        # 设置应用图标，带有一个未读通知（1个）
        self.set_the_application_icon_locator = {
            'Android': {
                'resource-id': "com.android.settings:id/settings_icon"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.set_the_application_icon = Element(self.d, self.set_the_application_icon_locator)
        # 小红书应用图标
        self.xiaohongshu_application_icon_locator = {
            'Android': {
                'resource-id': "com.xiaohongshu.mistral:id/app_icon"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.xiaohongshu_application_icon = Element(self.d, self.xiaohongshu_application_icon_locator)
        # Bilibili应用图标
        self.bilibili_app_icon_locator = {
            'Android': {
                'resource-id': "com.bilibili.app.in:id/app_icon"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.bilibili_app_icon = Element(self.d, self.bilibili_app_icon_locator)
        # 倒数日应用图标，显示日期为23号
        self.countdown_day_application_icon_locator = {
            'Android': {
                'resource-id': "com.miui.calculator:id/widget_date"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.countdown_day_application_icon = Element(self.d, self.countdown_day_application_icon_locator)
        # 美团应用图标
        self.meituan_application_icon_locator = {
            'Android': {
                'resource-id': "com.sankuai.meituan:id/app_icon"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.meituan_application_icon = Element(self.d, self.meituan_application_icon_locator)
        # 麦当劳应用图标
        self.mcdonald_s_app_icon_locator = {
            'Android': {
                'resource-id': "com.mcdonalds.mobile:id/app_icon"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.mcdonald_s_app_icon = Element(self.d, self.mcdonald_s_app_icon_locator)
        # 哈啰出行应用图标
        self.hello_travel_app_icon_locator = {
            'Android': {
                'resource-id': "com.hellobike.client:id/app_icon"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.hello_travel_app_icon = Element(self.d, self.hello_travel_app_icon_locator)
        # 顺风回家应用图标
        self.shunfeng_home_app_icon_locator = {
            'Android': {
                'resource-id': "com.chinaums.idlecar:id/app_icon"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.shunfeng_home_app_icon = Element(self.d, self.shunfeng_home_app_icon_locator)
        # 盒马双12促销活动图标
        self.hema_double_12_promotion_locator = {
            'Android': {
                'resource-id': "com.alimama.mtk:id/app_icon"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.hema_double_12_promotion = Element(self.d, self.hema_double_12_promotion_locator)
        # 未读消息徽章，显示数字22
        self.unread_message_badge_displaying_locator = {
            'Android': {
                'resource-id': "com.tencent.mm:id/num"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.unread_message_badge_displaying = Element(self.d, self.unread_message_badge_displaying_locator)
        # 底部导航栏指示器，当前选中第一个页面
        self.bottom_navigation_bar_indicator_locator = {
            'Android': {
                'resource-id': "com.miui.home:id/pager_indicator"
            },
            'iOS': {}  #     为空 后续补充
        }
        self.bottom_navigation_bar_indicator = Element(self.d, self.bottom_navigation_bar_indicator_locator)
