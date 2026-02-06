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
                'xpath': "//android.widget.TextView[@text='6:45']"
            },
            'iOS': {
                {}
            }
        }
        self.status_bar_displaying_time = Element(self.d, self.status_bar_displaying_time_locator)

        # 微信应用图标，底部导航栏，带有22条未读消息的红点提示
        self.wechat_application_icon_bottom_locator = {
            'Android': {
                'resource-id': "com.tencent.mm:id/fb"
            },
            'iOS': {
            #     为空 后续补充
            }
        }
        self.wechat_application_icon_bottom = Element(self.d, self.wechat_application_icon_bottom_locator)
        # 电话应用图标，底部导航栏
        self.phone_application_icon_bottom_locator = {
            'Android': {
                'resource-id': "com.android.dialer:id/dialpad_tab"
            },
            'iOS': {
                {}
            }
        }
        self.phone_application_icon_bottom = Element(self.d, self.phone_application_icon_bottom_locator)
        # 相机应用图标，底部导航栏
        self.camera_application_icon_bottom_locator = {
            'Android': {
                'resource-id': "com.android.camera2:id/icon"
            },
            'iOS': {
                {}
            }
        }
        self.camera_application_icon_bottom = Element(self.d, self.camera_application_icon_bottom_locator)
        # 小红书应用图标，位于屏幕中上部
        self.xiaohongshu_application_icon_located_locator = {
            'Android': {
                'resource-id': "com.xiaohongshu.mihoyo:id/app_icon"
            },
            'iOS': {
                {}
            }
        }
        self.xiaohongshu_application_icon_located = Element(self.d, self.xiaohongshu_application_icon_located_locator)
        # Bilibili应用图标，位于屏幕中部偏右
        self.bilibili_app_icon_located_locator = {
            'Android': {
                'resource-id': "com.bilibili.android:id/app_icon"
            },
            'iOS': {
                {}
            }
        }
        self.bilibili_app_icon_located = Element(self.d, self.bilibili_app_icon_located_locator)
        # 设置应用图标，位于屏幕右上角，带有一个红色的1条通知徽章
        self.set_the_application_icon_locator = {
            'Android': {
                'resource-id': "com.android.settings:id/app_icon"
            },
            'iOS': {
                {}
            }
        }
        self.set_the_application_icon = Element(self.d, self.set_the_application_icon_locator)
        # 信息应用图标，绿色气泡形状，位于屏幕中部
        self.information_application_icon_green_locator = {
            'Android': {
                'resource-id': "com.android.mms:id/app_icon"
            },
            'iOS': {
                {}
            }
        }
        self.information_application_icon_green = Element(self.d, self.information_application_icon_green_locator)
        # 倒数日应用图标，显示数字23，位于屏幕中下部
        self.countdown_day_app_icon_locator = {
            'Android': {
                'resource-id': "com.miui.calculator:id/app_icon"
            },
            'iOS': {
                {}
            }
        }
        self.countdown_day_app_icon = Element(self.d, self.countdown_day_app_icon_locator)
        # 美团应用图标，黄色背景，位于屏幕左侧中部
        self.meituan_application_icon_yellow_locator = {
            'Android': {
                'resource-id': "com.sankuai.meituan:id/app_icon"
            },
            'iOS': {
                {}
            }
        }
        self.meituan_application_icon_yellow = Element(self.d, self.meituan_application_icon_yellow_locator)
        # 麦当劳应用图标，红色背景，位于屏幕左侧中部
        self.mcdonald_s_app_icon_locator = {
            'Android': {
                'resource-id': "com.mcdonalds.mobile:id/app_icon"
            },
            'iOS': {
                {}
            }
        }
        self.mcdonald_s_app_icon = Element(self.d, self.mcdonald_s_app_icon_locator)
        # 哈啰应用图标，蓝色背景，位于屏幕左侧中部
        self.hello_app_icon_blue_locator = {
            'Android': {
                'resource-id': "com.hellobike.app:id/app_icon"
            },
            'iOS': {
                {}
            }
        }
        self.hello_app_icon_blue = Element(self.d, self.hello_app_icon_blue_locator)
        # 中国铁路应用图标，蓝色背景，位于屏幕左侧中部
        self.chinese_railway_application_icon_locator = {
            'Android': {
                'resource-id': "com.12306:id/app_icon"
            },
            'iOS': {
            }
        }
        self.chinese_railway_application_icon = Element(self.d, self.chinese_railway_application_icon_locator)
        # 盒马双12促销活动图标，蓝色背景，位于屏幕左侧中部
        self.hema_double_12_promotion_locator = {
            'Android': {
                'resource-id': "com.hema.id/app_icon"
            },
            'iOS': {
                {}
            }
        }
        self.hema_double_12_promotion = Element(self.d, self.hema_double_12_promotion_locator)
        # 未读消息徽章，显示数字22，位于微信图标上方
        self.unread_message_badge_displaying_locator = {
            'Android': {
                'resource-id': "com.tencent.mm:id/num"
            },
            'iOS': {
                {}
            }
        }
        self.unread_message_badge_displaying = Element(self.d, self.unread_message_badge_displaying_locator)
        # 壁纸图片，显示一棵大树和池塘，作为桌面背景
        self.wallpaper_image_displaying_a_locator = {
            'Android': {
                'xpath': "//android.widget.ImageView[@content-desc='壁纸']"
            },
            'iOS': {
                {}
            }
        }
        self.wallpaper_image_displaying_a = Element(self.d, self.wallpaper_image_displaying_a_locator)
        # 底部导航栏指示器，当前选中第一个页面
        self.bottom_navigation_bar_indicator_locator = {
            'Android': {
                'resource-id': "com.miui.home:id/pager_indicator"
            },
            'iOS': {
                {}
            }
        }
        self.bottom_navigation_bar_indicator = Element(self.d, self.bottom_navigation_bar_indicator_locator)
