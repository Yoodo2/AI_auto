# AI辅助UI自动化Page对象生成工具

基于AI技术自动生成UI自动化测试的Page Object代码，支持Android/iOS双平台。集成阿里云百炼(Qwen3-VL)多模态AI，提供智能化的UI元素识别和自动化代码生成，彻底解决中文命名问题。

## 🎯 已实现功能

### ✅ 核心模块
- **设备管理模块** (`src/device_manager.py`) - 检测和连接移动设备
- **AI分析模块** (`src/ai_service.py`) - 集成Qwen3-VL多模态AI进行元素识别
- **代码生成模块** (`src/code_generator.py`) - 按标准模板生成Page对象
- **集成管理器** (`src/integration_manager.py`) - 协调各模块工作流
- **翻译模块** (`src/translator.py`) - 百度翻译API集成，解决中文命名问题

### ✅ 主要特性
- 🚀 **智能设备检测** - 自动识别连接的Android设备
- 📱 **页面元素捕获** - 获取屏幕截图和DOM树（需ADB环境）
- 🤖 **AI元素识别** - 集成阿里云百炼Qwen3-VL多模态AI分析
- 💻 **标准代码生成** - 严格遵循团队代码规范，无中文残留
- 🌍 **双向平台支持** - Android和iOS定位器自动生成
- ⚡ **智能翻译** - 自动处理中文元素名，生成规范的英文变量名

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



## 📁 项目结构

```
.
├── generate_page.py           # 主程序 - 交互式界面
├── requirements.txt           # Python依赖
├── README.md                  # 项目说明
├── config.yaml                # 配置文件
├── setup.py                   # 项目安装配置
├── 项目完成报告.md            # 项目开发总结
├── pages/                     # 生成的Page文件目录
│   └── head_page.py           # 首页页面示例
└── src/                       # 核心源代码
    ├── base/
    │   └── operation.py       # 基础操作
    ├── common/
    │   └── element.py         # 元素定义
    ├── pages/
    │   └── login_page.py      # 登录页面模块
    ├── device_manager.py      # 设备管理
    ├── ai_service.py          # AI分析服务  
    ├── code_generator.py      # 代码生成器
    ├── integration_manager.py # 集成管理器
    ├── translator.py          # 翻译服务
    └── __init__.py            # 包初始化
```

## 📋 使用示例

### 生成的Page对象文件示例
```python
# head_page.py
class HeadPage(object):
    def __init__(self, device):
        self.d = device

        # 搜索框
        self.search_box_locator = {
            'Android': {
                'xpath': "//android.widget.EditText[@resource-id='com.example.app:id/search_bar']"
            },
            'iOS': {
                'predicate': "name == 'search_bar'"
            }
        }
        self.search_box = Element(self.d, self.search_box_locator)
```

### 生成流程示例
1. 运行 `python generate_page.py`
2. 输入页面描述："首页"
3. 工具自动：
   - ✅ 检测设备并获取截图
   - ✅ 调用AI识别20+个UI元素
   - ✅ 自动处理中文元素名翻译
   - ✅ 生成标准的Python类文件
   - ✅ 确保变量名长度合理（最多4个单词）
```]

## 🔧 环境配置与API密钥获取教程

### 必需环境
- Python 3.10+
- 移动设备连接（Android设备或模拟器）

### API密钥获取教程

#### 1. 阿里云百炼 (Qwen3-VL) API 密钥获取
**适用场景：主要AI分析功能**

**获取步骤：**
1. 访问 [阿里云百炼控制台](https://bailian.console.aliyun.com/)
2. 登录或注册阿里云账号
3. 进入「API密钥管理」页面
4. 创建新的API密钥
5. 开通「多模态生成服务」
6. 复制API密钥到 `config.yaml` 文件

**配置方式：**
```bash
# 方式1：环境变量（推荐）
export QWEN3_VL_API_KEY="your-qwen3-vl-api-key"

# 方式2：直接修改 config.yaml
ai:
  provider: "qwen3_vl"
  api_key: "your-qwen3-vl-api-key"
```

#### 2. 百度翻译 API 密钥获取
**适用场景：中文元素名翻译功能**

**获取步骤：**
1. 访问 [百度翻译开放平台](https://api.fanyi.baidu.com/)
2. 注册百度翻译开发者账号
3. 在控制台创建新应用
4. 获取 App ID 和 Secret Key
5. 复制到 `config.yaml` 文件

**配置方式：**
```yaml
baidu_translate:
  app_id: "your-baidu-app-id"
  secret_key: "your-baidu-secret-key"
```

#### 3. OpenAI API 密钥获取（备用）
**适用场景：备用的AI分析功能**

**获取步骤：**
1. 访问 [OpenAI API平台](https://platform.openai.com/)
2. 注册或登录OpenAI账号
3. 进入「API Keys」页面
4. 创建新的API密钥
5. 确保有足够的配额支持GPT-4 Vision

**配置方式：**
```bash
# 环境变量方式
export OPENAI_API_KEY="your-openai-api-key"

# 或修改 config.yaml
ai:
  provider: "openai"
  api_key: "your-openai-api-key"
```

### 可选工具安装
```bash
# 安装ADB工具（启用设备连接功能）
# macOS: brew install android-platform-tools
# Windows: 下载 Android SDK Platform Tools
# Linux: sudo apt install android-tools-adb
```

### 配置验证
运行以下命令验证配置是否正确：
```bash
python generate_page.py
```
系统将自动检测API密钥并提示配置状态。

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