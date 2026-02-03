# AI辅助UI自动化Page对象生成工具

基于AI技术自动生成UI自动化测试的Page Object代码，支持Android/iOS双平台。

## 🎯 已实现功能

### ✅ 核心模块
- **设备管理模块** (`src/device_manager.py`) - 检测和连接移动设备
- **AI分析模块** (`src/ai_service.py`) - 集成OpenAI API进行元素识别
- **代码生成模块** (`src/code_generator.py`) - 按标准模板生成Page对象
- **集成管理器** (`src/integration_manager.py`) - 协调各模块工作流

### ✅ 主要特性
- 🚀 **智能设备检测** - 自动识别连接的Android设备
- 📱 **页面元素捕获** - 获取屏幕截图和DOM树（需ADB环境）
- 🤖 **AI元素识别** - 支持OpenAI GPT-4V等大模型分析
- 💻 **标准代码生成** - 严格遵循团队代码规范
- 🌍 **双向平台支持** - Android和iOS定位器自动生成

## ?? 快速开始

### 安装依赖
```bash
pip install -r requirements.txt
```

### 交互式使用
```bash
python generate_page.py
```

按照提示输入页面描述和目标目录即可生成Page对象代码。

### 非交互式测试
```bash
python test_generation.py        # 基础代码生成测试
python test_full_integration.py  # 完整集成功能测试
```

## 📁 项目结构

```
.
├── generate_page.py           # 主程序 - 交互式界面
├── test_generation.py         # 代码生成测试
├── test_full_integration.py   # 完整集成测试
├── requirements.txt           # Python依赖
├── README.md                  # 项目说明
└── src/                       # 核心源代码
    ├── device_manager.py      # 设备管理
    ├── ai_service.py          # AI分析服务  
    ├── code_generator.py      # 代码生成器
    ├── integration_manager.py # 集成管理器
    └── __init__.py            # 包初始化
└── test_output/               # 生成的Page对象文件
    ├── login_page.py          # 登录页面示例
    ├── register_page.py       # 注册页面示例
    └── settings_page.py       # 设置页面示例
```

## 📋 使用示例

### 生成的Page对象文件示例
```python
# login_page.py
class YoLoginPage(object):
    def __init__(self, device):
        self.d = device

        # 隐私协议同意按钮
        self.privacy_agree_locator = {
            'Android': {'xpath': '//*[@text="同意"]'},
            'iOS': {'predicate': 'label == "同意"'}
        }
        self.privacy_agree = Element(self.d, self.privacy_agree_locator)
```

## 🔧 环境配置

### 必需环境
- Python 3.10+
- 移动设备连接（Android设备或模拟器）

### 可选配置
```bash
# 设置OpenAI API密钥（启用完整AI分析）
export OPENAI_API_KEY="your-api-key-here"

# 安装ADB工具（启用设备连接功能）
# macOS: brew install android-platform-tools
# 其他平台: 下载Android SDK Platform Tools
```

## 🛠️ 下一步开发计划

### 阶段1：强化设备连接（已完成基础）
- [ ] 完善ADB集成和错误处理
- [ ] 支持iOS设备连接
- [ ] 设备状态监控和自动重连

### 阶段2：AI功能增强
- [ ] 支持多模态AI模型（Claude、本地模型等）
- [ ] 提高元素识别准确率
- [ ] 增加元素重要性评分

### 阶段3：企业级功能
- [ ] 配置文件管理系统
- [ ] 批量处理和任务队列
- [ ] 性能优化和缓存机制

### 阶段4：测试和质量保证
- [ ] 完整的单元测试套件
- [ ] 集成测试和端到端验证
- [ ] 代码质量检查和CI/CD

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进项目！

## 📄 许可证

MIT License