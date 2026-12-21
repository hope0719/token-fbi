> 本文档面向零基础用户，从安装到实战，手把手教你使用 OpenAI Codex

# app使用教程

官网https://openai.com/zh-Hans-CN/index/codex-for-almost-everything/

下载登录界面

![图片展示的是Codex的登录界面。界面上方显示“Codex”，中间有一个紫色的机器人头像，下方文字为“Get started with Codex”。下方有两个登录选项，分别是“Sign in with ChatGPT”和“Sign in another way”，其中“Sign in with ChatGPT”选项被黑色边框突出显示。最下方还有“Sign up”注册按钮。该界面与文档中介绍Codex是OpenAI推出的AI编程助手，可进行登录操作的内容相关，直观呈现了登录时的界面样式及登录方式。](https://feishu.cn/file/T58dbsouJoiBwVxcvcicRqMOnpe)

![图片展示了Codex的插件界面。左侧导航栏中“插件”选项被红色框突出显示。右侧主界面标题为“让 Codex 按你的方式工作”，下方有搜索插件的输入框及“Codex official”等下拉选项。在“Featured”部分，有“Computer Use”和“Browser Use”等插件，其中“Computer Use”被红色框突出显示，其图标为蓝色背景的电脑，右侧有“安装插件”按钮。该图片与上文介绍Codex插件功能的内容相关，直观呈现了插件界面及部分插件。](https://feishu.cn/file/NwHrbYcDFo8U6zxY8qlcqRTcnVg)

## 一、Codex 是什么？

### 1.1 简单理解

**Codex 是 OpenAI 推出的 AI 编程助手**，你可以把它理解为"另一个 Claude Code"。

它和 Cursor 这类 AI IDE 的核心区别在于：

| 对比项 | Cursor（AI IDE） | Codex（AI Agent） |
|-|-|-|
| 核心定位 | 智能代码编辑器 | 编码代理（Coding Agent） |
| 工作方式 | 边写边补全，实时协作 | 接收任务，自主执行 |
| 适用场景 | 日常编码、代码补全 | 项目级任务、Bug修复、重构 |
| 上手难度 | 低，新手友好 | 中等，需要一定编程基础 |

**一句话总结**：新手建议先用 Cursor，有经验的开发者可以用 Codex 或 Claude Code。

### 1.2 Codex 能做什么？

- 自动写代码、修改项目
- 运行测试、提交 PR
- 自动修复 Bug
- 执行 Shell 命令
- 项目级代码理解与重构

### 1.3 三种使用形态

```Plain Text
┌─────────────────────────────────────────────────────┐
│                  Codex 使用形态                      │
├─────────────────────────────────────────────────────┤
│  1. Web 版（网页端）                                 │
│     - 打开网页直接用                                 │
│     - 适合体验，不适合做项目                          │
│                                                      │
│  2. IDE 插件（VSCode / Cursor）                      │
│     - 边写边补全                                     │
│     - 中等功能，适合日常开发                          │
│                                                      │
│  3. CLI 命令行（推荐）                                │
│     - 功能最完整                                     │
│     - 支持自动执行命令                                │
│     - 可接入第三方 API                               │
│     - 适合自动化任务                                  │
└─────────────────────────────────────────────────────┘
```

**官方推荐**：CLI 是核心入口，功能最强大。

---

## 二、前置准备

### 2.1 系统要求

| 要求 | 详情 |
|-|-|
| 操作系统 | Windows 10/11、macOS 12+、Linux |
| Node.js | 版本 ≥ 22（推荐）或 ≥ 18（最低） |
| npm | 版本 ≥ 10 |
| 内存 | 最低 2GB，推荐 4GB |
| 网络 | 稳定的 HTTPS 出站连接 |

### 2.2 账号要求（二选一）

**方式一：ChatGPT 订阅账号**

- ChatGPT Plus / Pro / Business / Edu / Enterprise
- Codex 已包含在这些订阅中，无需额外购买

**方式二：OpenAI API Key**

- 格式：`sk-xxxxxx`
- 需要在 OpenAI 官网申请

> 💡 **国内用户提示**：如果使用第三方中转服务，需要准备对应的 API Key。

---

## 三、CLI 版本安装教程

### 3.1 Windows 安装

#### 第一步：安装 Node.js

1. 访问 [Node.js 官网](https://nodejs.org/)
2. 下载 Windows 安装包（.msi，64位）
3. 安装时**务必勾选「Add to PATH」**

```Plain Text
[图示：Node.js 安装界面，标注 "Add to PATH" 选项]
```

1. 验证安装：

```PowerShell
# 以管理员身份打开 PowerShell
node -v
npm -v
```

看到版本号即安装成功。

#### 第二步：安装 Codex CLI

```PowerShell
# 管理员身份运行 PowerShell
npm install -g @openai/codex
```

国内用户如果下载慢，可以使用镜像：

```PowerShell
npm install -g @openai/codex --registry=https://registry.npmmirror.com
```

#### 第三步：验证安装

```PowerShell
codex --version
```

看到版本号说明安装成功。

### 3.2 macOS / Linux 安装

#### 方式一：使用 npm

```Bash
npm install -g @openai/codex
```

已经安装claude的很快就能装好

如果遇到权限错误：

```Bash
sudo npm install -g @openai/codex
```

#### 方式二：使用 Homebrew（macOS 推荐）

```Bash
# 如果尚未安装 Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 安装 Node.js
brew install node

# 安装 Codex
brew install codex
```

#### 验证安装

```Bash
codex --version
```

---

![图片展示了在macOS/Linux系统中使用 addCriterion后安装Codex CLI的验证安装界面。先是执行`node --j .nvm/versions/node/v24.13.0/bin/codexx](https://feishu.cn/file/GPkGbf6xYoY1IQxOhO7co52xnyg)

## 四、配置与登录

### 4.1 方式一：ChatGPT 账号登录（推荐）

```Bash
codex login
```

系统会自动打开浏览器，使用 ChatGPT 账号完成授权，Token 自动保存。

```Plain Text
[图示：浏览器授权页面截图]
```

![图片展示的是OpenAI官网添加电话号码的页面。页面上方显示网址为https://auth.openai.com/add-phone。中间 addCriterion图片位于文档中“方式一：ChatGPT账号登录（推荐）”部分之后 addCriterion图片位于文档中“方式一：ChatGPT账号登录（推荐）”部分](https://feishu.cn/file/UB3MbFssIokfrmxDToKclsZ5nQb)

### 4.2 方式二：API Key 配置

#### 创建配置目录

**Windows：**

```PowerShell
# 进入用户目录
cd C:\Users\你的用户名

# 创建 .codex 文件夹（如果不存在）
mkdir .codex
```

**macOS / Linux：**

```Bash
mkdir -p ~/.codex
```

#### 创建 auth.json 文件

在 `.codex` 目录下创建 `auth.json` 文件：

```JSON
{
  "OPENAI_API_KEY": "sk-你的API密钥"
}
```

#### 创建 config.toml 文件（可选）

在 `.codex` 目录下创建 `config.toml` 文件：

```TOML
# 模型配置
model = "gpt-5.3-codex"
model_reasoning_effort = "high"
disable_response_storage = true
preferred_auth_method = "apikey"

# 如果使用第三方中转
[model_providers.custom]
name = "custom"
base_url = "https://你的中转地址/v1"
wire_api = "responses"
```

**配置说明：**

| 参数 | 说明 |
|-|-|
| `model` | 模型版本，如 `gpt-5.3-codex`、`gpt-5.4`、`gpt-5.5` |
| `model_reasoning_effort` | 推理强度：`high`、`medium`、`low` |
| `base_url` | API 地址（使用中转时需要配置） |

### 4.3 重启终端

配置完成后，**务必重启终端**，让环境变量生效。

---

## 五、VSCode 插件安装教程

### 5.1 安装步骤

#### 第一步：打开 VSCode 扩展商店

- 点击左侧工具栏的积木图标（Extensions）
- 或使用快捷键：

  - Windows / Linux：`Ctrl + Shift + X`
  - macOS：`Cmd + Shift + X`

```Plain Text
[图示：VSCode 界面，标注扩展商店图标位置]
```

#### 第二步：搜索并安装

1. 在搜索框输入：`Codex`
2. 找到发布者是 **OpenAI** 的官方插件
3. 点击 **Install** 按钮

```Plain Text
[图示：扩展商店搜索结果，标注 OpenAI 官方插件]
```

> ⚠️ **注意**：认准发布者是 OpenAI，避免安装山寨插件。

#### 第三步：确认安装成功

安装完成后，左侧活动栏会出现 Codex 图标，点击可打开 Codex 面板。

```Plain Text
[图示：VSCode 左侧活动栏，标注 Codex 图标]
```

### 5.2 登录配置

#### 方式一：ChatGPT 账号登录

1. 点击 Codex 图标
2. 选择 **Sign in with ChatGPT**
3. 浏览器自动打开，完成授权

> ⚠️ **重要**：必须使用 ChatGPT 绑定的邮箱和密码直接登录，**不要使用 Google 等第三方快捷登录**，否则会导致授权失败。

#### 方式二：API Key 配置

与 CLI 配置方式相同，在用户目录下的 `.codex` 文件夹中配置 `auth.json` 和 `config.toml`。

### 5.3 远程服务器配置

如果需要在远程服务器使用 Codex：

1. 通过 VSCode 的 Remote-SSH 连接服务器
2. 在远程服务器上安装 Codex 插件
3. 在服务器上创建 `~/.codex/` 目录
4. 配置 `auth.json` 文件

```Bash
# 在远程服务器上执行
mkdir -p ~/.codex
vim ~/.codex/auth.json
```

写入内容：

```JSON
{
  "OPENAI_API_KEY": "sk-你的API密钥"
}
```

---

## 六、CLI 版本 vs VSCode 插件：核心区别

### 6.1 功能对比表

| 功能特性 | CLI 版本 | VSCode 插件 |
|-|-|-|
| 代码补全 | ❌ | ✅ |
| 代码生成 | ✅ | ✅ |
| 执行 Shell 命令 | ✅ | ❌ |
| 自动运行测试 | ✅ | ❌ |
| 项目级理解 | ✅ 强 | ✅ 中等 |
| 文件自动修改 | ✅ | ✅ 需确认 |
| 自动提交 PR | ✅ | ❌ |
| 沙箱安全 | ✅ | ❌ |
| 第三方 API 接入 | ✅ 灵活 | ✅ 有限 |
| 多模型切换 | ✅ | ✅ |
| 自动化任务编排 | ✅ | ❌ |

### 6.2 使用场景对比

**CLI 版本适合：**

- 项目级重构任务
- 自动化测试与部署
- Bug 自动修复
- 需要执行 Shell 命令的场景
- 复杂的多步骤任务

**VSCode 插件适合：**

- 日常代码编写
- 实时代码补全
- 快速问答
- 代码审查
- 新手入门

### 6.3 工作流程对比

```Plain Text
CLI 版本工作流程：
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│ 输入任务  │ -> │ 分析项目  │ -> │ 执行操作  │ -> │ 验证结果  │
└──────────┘    └──────────┘    └──────────┘    └──────────┘
                                     │
                                     v
                              ┌──────────┐
                              │ 自动执行  │
                              │ Shell命令 │
                              └──────────┘

VSCode 插件工作流程：
┌──────────┐    ┌──────────┐    ┌──────────┐
│ 输入问题  │ -> │ AI 回答  │ -> │ 手动应用  │
└──────────┘    └──────────┘    └──────────┘
                                     │
                                     v
                              ┌──────────┐
                              │ 需要用户  │
                              │ 确认操作  │
                              └──────────┘
```

### 6.4 推荐使用策略

| 场景 | 推荐方案 |
|-|-|
| 新手入门 | VSCode 插件 |
| 日常编码 | VSCode 插件 + CLI 组合 |
| 项目重构 | CLI 版本 |
| Bug 修复 | CLI 版本 |
| 自动化任务 | CLI 版本 |
| 学习 AI 编程 | 先 VSCode，后 CLI |

---

## 七、实战使用

### 7.1 CLI 版本使用

#### 启动 Codex

```Bash
# 进入你的项目目录
cd your-project

# 启动 Codex
codex
```

#### 常用任务示例

**示例 1：检查项目启动失败原因**

```Plain Text
> 帮我检查这个项目为什么启动失败
```

**示例 2：添加新功能**

```Plain Text
> 给这个页面加一个搜索框，支持模糊搜索
```

**示例 3：修复 Bug**

```Plain Text
> 修复登录接口报错，错误信息是 xxx
```

**示例 4：添加导出功能**

```Plain Text
> 帮我补一个导出 CSV 功能
```

**示例 5：性能优化**

```Plain Text
> 找出这个仓库里最可能导致性能问题的部分
```

### 7.2 VSCode 插件使用

#### 基本操作

1. 点击左侧 Codex 图标打开面板
2. 在输入框中输入问题或任务
3. AI 会给出回答或代码建议
4. 点击"应用"按钮将代码插入到当前文件

```Plain Text
[图示：VSCode 中 Codex 面板的使用界面]
```

#### 快捷操作

- 选中代码后，右键选择"Ask Codex"进行代码审查
- 使用快捷键快速调用 Codex（可在设置中自定义）

### 7.3 高效使用技巧

#### 技巧 1：结构化任务描述

使用 CRISP 法则描述任务：

- **C**ontext（上下文）：项目背景
- **R**equest（请求）：具体要做什么
- **I**nput（输入）：需要的数据
- **S**pecification（规格）：约束条件
- **P**referred output（期望输出）：希望的结果格式

示例：

```Plain Text
Context: 这是一个 React 电商项目
Request: 添加购物车功能
Input: 商品数据结构已定义在 src/types/product.ts
Specification: 使用 Redux 管理状态，支持本地存储
Preferred output: 完整的购物车组件代码
```

#### 技巧 2：分步骤执行复杂任务

对于大型任务，拆分为多个小任务：

```Plain Text
第一步：分析现有代码结构
第二步：设计新功能架构
第三步：实现核心功能
第四步：添加测试
第五步：更新文档
```

#### 技巧 3：利用审批模式

CLI 版本支持审批模式，确保安全：

```Bash
# 启用审批模式
codex --approval-mode
```

每次文件修改和命令执行都需要用户确认。

---

## 八、常见问题排查

### 8.1 安装问题

**问题：npm install 失败**

解决方案：

```Bash
# 清除 npm 缓存
npm cache clean --force

# 使用镜像源
npm install -g @openai/codex --registry=https://registry.npmmirror.com
```

**问题：Node.js 版本过低**

解决方案：

- 更新 Node.js 到 22+ 版本
- 或使用 nvm 管理多版本

### 8.2 登录问题

**问题：浏览器授权失败**

解决方案：

1. 确保使用 ChatGPT 绑定的邮箱直接登录
2. 不要使用 Google 等第三方快捷登录
3. 检查网络是否能访问 OpenAI

**问题：API Key 无效**

解决方案：

1. 检查 Key 格式是否正确（以 `sk-` 开头）
2. 确认 Key 未过期或被撤销
3. 检查 `auth.json` 文件格式是否正确

### 8.3 配置问题

**问题：找不到 .codex 文件夹**

Windows 用户：

1. 打开文件资源管理器
2. 点击"查看" → 勾选"隐藏的项目"
3. 路径：`C:\Users\你的用户名\.codex`

**问题：配置不生效**

解决方案：

1. 重启终端
2. 检查文件格式（JSON 不能有注释）
3. 确认文件编码为 UTF-8

### 8.4 VSCode 插件问题

**问题：插件图标不显示**

解决方案：

1. 打开任意文件或页面触发
2. 重启 VSCode
3. 检查插件是否正确安装

**问题：远程服务器无法登录**

解决方案：

1. 在本地完成 CLI 登录
2. 复制 `auth.json` 到远程服务器
3. 确保远程服务器网络正常

---

## 九、进阶配置

### 9.1 模型选择

| 模型 | 适用场景 | 特点 |
|-|-|-|
| gpt-5.3-codex | 日常开发 | 平衡性能与速度 |
| gpt-5.4 | 复杂任务 | 更强推理能力 |
| gpt-5.5 | 最新版本 | 最新功能 |

### 9.2 推理强度配置

```TOML
# 高强度（复杂任务）
model_reasoning_effort = "high"

# 中等强度（日常任务）
model_reasoning_effort = "medium"

# 低强度（快速响应）
model_reasoning_effort = "low"
```

### 9.3 沙箱安全配置

Codex 默认启用沙箱模式，限制文件写入和网络访问：

```Bash
# 查看沙箱状态
codex --sandbox-status

# 禁用沙箱（不推荐）
codex --no-sandbox
```

---

## 十、总结

### 10.1 快速上手路径

```Plain Text
新手入门路径：
┌─────────────┐
│ 1. 安装 Node.js │
└──────┬──────┘
       v
┌─────────────┐
│ 2. 安装 Codex CLI │
└──────┬──────┘
       v
┌─────────────┐
│ 3. 配置账号/API Key │
└──────┬──────┘
       v
┌─────────────┐
│ 4. 在项目中使用 │
└─────────────┘
```

### 10.2 推荐工具组合

| 用户类型 | 推荐组合 |
|-|-|
| 新手 | VSCode 插件 |
| 日常开发 | VSCode 插件 + CLI |
| 资深开发者 | CLI 为主 |
| 自动化需求 | CLI + 脚本 |

### 10.3 学习资源

- [OpenAI Codex 官方文档](https://github.com/openai/codex)
- [Node.js 官网](https://nodejs.org/)
- [VSCode 官网](https://code.visualstudio.com/)

---

## 附录：常用命令速查

```Bash
# 安装
npm install -g @openai/codex

# 验证安装
codex --version

# 登录
codex login

# 启动
codex

# 查看帮助
codex --help

# 指定模型
codex --model gpt-5.4

# 启用审批模式
codex --approval-mode

# 卸载
npm uninstall -g @openai/codex
```

---

## 附录：配图说明（供文档维护者参考）

本文档需要以下截图配合使用，请根据实际界面进行截取：

### 必需配图清单

| 图序 | 位置 | 截图内容 | 说明 |
|-|-|-|-|
| 图1 | 3.1节 | Node.js 安装界面 | 标注 "Add to PATH" 选项位置 |
| 图2 | 4.1节 | 浏览器授权页面 | Codex 登录授权界面 |
| 图3 | 5.1节 | VSCode 扩展商店 | 标注扩展商店图标位置 |
| 图4 | 5.1节 | Codex 搜索结果 | 标注 OpenAI 官方插件 |
| 图5 | 5.1节 | VSCode 活动栏 | 标注 Codex 图标位置 |
| 图6 | 7.2节 | Codex 面板使用界面 | 展示对话和代码建议 |

### 配图建议

**图1：Node.js 安装界面**

```Plain Text
截图要点：
- 展示 Node.js 安装向导界面
- 用红框标注 "Add to PATH" 复选框
- 确保选项处于勾选状态
```

**图2：浏览器授权页面**

```Plain Text
截图要点：
- 展示 Codex 授权页面
- 包含 "Sign in with ChatGPT" 按钮
- 显示 OpenAI logo
```

**图3：VSCode 扩展商店**

```Plain Text
截图要点：
- VSCode 左侧边栏完整界面
- 用箭头指向扩展商店图标（积木形状）
- 可展示快捷键提示
```

**图4：Codex 搜索结果**

```Plain Text
截图要点：
- 搜索框中输入 "Codex"
- 搜索结果列表
- 用红框标注 OpenAI 官方插件
- 显示发布者信息
```

**图5：VSCode 活动栏**

```Plain Text
截图要点：
- VSCode 左侧活动栏
- 用箭头指向 Codex 图标
- 可展示点击后的面板展开效果
```

**图6：Codex 面板使用界面**

```Plain Text
截图要点：
- Codex 对话面板
- 输入框和发送按钮
- AI 回复的代码建议
- "应用" 或 "Accept" 按钮
```

### 配图格式建议

- 格式：PNG（透明背景）或 JPG
- 分辨率：至少 1280x720
- 标注颜色：红色（#FF0000）或橙色（#FF6600）
- 标注样式：矩形框 + 箭头 + 文字说明

### 配图存放位置

建议在文档同目录下创建 `images` 文件夹：

```Plain Text
Codex安装使用完全指南.md
└── images/
    ├── 01-nodejs-install.png
    ├── 02-browser-auth.png
    ├── 03-vscode-extensions.png
    ├── 04-codex-search.png
    ├── 05-codex-icon.png
    └── 06-codex-panel.png
```

然后在文档中引用：

```Markdown

```

---

> 📝 **文档版本**：2026年4月
> 
> 💡 **提示**：本文档会持续更新，建议收藏并定期查看最新版本。

参考链接

下载地址：[https://openai.com/zh-Hans-CN/codex/get-started/](https://openai.com/zh-Hans-CN/codex/get-started/)

官方文档：[https://developers.openai.com/codex](https://developers.openai.com/codex)

官方案例：[https://developers.openai.com/codex/use-cases](https://developers.openai.com/codex/use-cases)

:::

## 什么是 Codex

Codex 是 OpenAI 推出的 AI 编程助手，基于 GPT-5.x Codex 模型构建。2026 年 4 月的重大更新后，Codex 已从单纯的代码助手进化为**全能型桌面 AI Agent**，能够像真人一样操控你的电脑、完成各种任务。

**核心能力：**

- 读写代码、执行命令
- 通过 Computer Use 控制计算机
- 内置浏览器预览网页和前端开发
- 生成图片
- 连接 90+ 第三方插件
- 记忆用户偏好、自动执行定时任务

---

## 安装与使用方式

### 四种使用方式

| 方式 | 说明 | 推荐度 |
|-|-|-|
| **Desktop App** | 桌面应用程序（推荐） | ⭐⭐⭐⭐⭐ |
| **VS Code 扩展** | 在 VS Code 中直接使用 | ⭐⭐⭐⭐ |
| **CLI 命令行** | 通过终端使用 | ⭐⭐⭐ |

### 下载安装

1. 访问 [openai.com/codex](https://openai.com/codex) 下载应用
2. 安装后使用 ChatGPT 账号登录
3. 开始使用

**会员等级说明：**

- Plus/Pro 会员

---

## 界面与核心概念

### 文件夹与线程（Threads）

Codex 的核心组织方式：

| 层级 | 作用 |
|-|-|
| **文件夹（工作区）** | 存放代码和资料，类似项目目录 |
| **线程（Thread）** | 存放对话和任务过程，类似具体话题 |

**最佳实践：** 同一文件夹内处理同一方向的任务，同一线程内只推进一件具体的事。

### 模型选择（已更新 GPT 5.5 ）

| 模型 | 说明 | 适用场景 |
|-|-|-|
| **GPT 5.4** | 主推模型，平衡能力与速度 | 日常任务 |
| **GPT 5.4-mini** | 轻量版，更快更便宜 | 简单任务 |
| **Spark** | 极速模式 | 需要 Max 订阅 |

### 推理深度

| 档位 | 说明 |
|-|-|
| 低 | 快速响应，适合简单任务 |
| 中 | 平衡模式（推荐日常使用） |
| 高 | 深度思考，适合复杂任务 |
| Extra High | 适合大活硬活 |

---

## 主要功能详解

### 1. Computer Use（计算机使用能力）

Codex 可以控制你的光标，像真人一样操作电脑上的所有应用程序。

**可以完成：**

- 打开应用程序
- 点击按钮、输入文字
- 浏览网页并填写表单
- 操作没有开放 API 的软件

**适用场景：**

- 前端效果调试和应用测试
- 自动发布内容到社交媒体
- 定时执行服务器巡检
- 操作未开放 API 的应用

注意：Computer Use 功能目前仅在 macOS 上推出

### 2. 内置浏览器

直接在 Codex 内渲染和预览网页，支持在页面上直接添加评论进行迭代。

**优势：**

- 无需切换窗口即可测试网页开发
- 可以直接在页面上标注要修改的位置
- 支持 HTML 游戏预览

### 3. 图片生成

集成 GPT Image 2.5 模型，可直接在 Codex 内生成图片。

**使用场景：**

- 产品概念图和 UI 设计
- 前端视觉素材
- 游戏开发素材

### 4. 插件生态（90+ 插件）

| 类别 | 插件示例 |
|-|-|
| 开发工具 | Jira、CircleCI、CodeRabbit、GitLab Issues |
| 办公套件 | Microsoft Suite |
| 数据库 | Neon by Databricks |
| 其他 | Raycast、Superpowers 等 |

安装方式：在设置中点击添加即可。

### 5. 记忆功能

Codex 可以跨对话记住：

- 用户偏好设置
- 过往的修正
- 费时获取的上下文

让 Codex 越用越懂你，产出质量更稳定。

### 6. 自动化任务

支持定时任务（类似 cron jobs）：

- 每天早上自动检查代码质量
- 定时推送更新到 GitHub
- 定期备份重要文件
- 跨平台监控（Slack、Gmail、Notion）

### 7. 主动建议

Codex 会根据项目上下文、已连接的插件和记忆，主动建议下一步工作：

- 识别需要关注的待处理事项
- 提供按优先级排序的行动清单
- 从多个来源提取相关背景

---

## 提示词技巧

### 四要素法（4 Pillars）

编写有效提示词的四个关键要素：

| 要素 | 说明 | 示例 |
|-|-|-|
| **Goal** | 目标是什么 | 创建一个用户登录页面 |
| **Context** | 相关文件和文档 | 参考现有的 design-system |
| **Constraints** | 架构和框架限制 | 使用 React + Tailwind |
| **Done When** | 完成后验证条件 | 所有测试通过，无 console 错误 |

### Plan Mode（计划模式）

对于大型项目，建议先使用 Plan Mode：

1. 描述你的需求
2. Codex 生成详细的实现计划
3. 确认计划后开始开发

使用方式：在对话框中输入 `/计划模式` 启用。

---

## AGENTS.md 使用指南

AGENTS.md 是定义项目规范和行为准则的文件，Codex 会自动加载并遵循这些指令。

### 加载层级

| 路径 | 说明 |
|-|-|
| `~/.codex/AGENTS.md` | 全局配置 |
| `项目根目录/AGENTS.md` | 项目规则 |
| `子目录/AGENTS.md` | 局部规则 |

### 良好 AGENTS.md 的要素

| 要素 | 说明 |
|-|-|
| 仓库布局 | 重要的目录和文件组织结构 |
| 运行方式 | 如何构建、运行和测试项目 |
| 命令说明 | 构建、测试、lint 等命令 |
| 工程约定 | 代码风格、命名规范、PR 期望 |
| 约束规则 | 禁止事项和必须遵守的规则 |
| 完成标准 | Done 的定义和验证方法 |

### 示例模板

```Markdown
# 项目规范

## 代码风格
- 使用 Python 3.11+
- 所有函数必须写类型注解

## 执行流程
- 写代码后必须运行 pytest
- 失败必须自动修复

## 工具使用
- 搜索文件用 rg，不用 grep
- 不要修改 .env 文件

## 完成标准
- 所有测试通过
- 无 lint 错误
```

---

## Skills 与 MCP

### Skills（技能）

可重用的工作流模板，支持：

- 创建自己的 Skills
- 分享给团队使用
- 从社区获取现成的 Skills

Codex 提供可视化的 Skill Creator，可通过对话方式创建。

### MCP（Model Context Protocol）

第三方集成协议，让 Codex 能够连接外部服务和工具，扩展能力边界。

---

## 高级功能

### 子代理（Sub-agents）

并行处理复杂任务，保护主线程上下文不被污染。

**使用场景：**

- 同时处理多个功能模块
- 需要并行运行测试
- 复杂的多步骤任务

### Worktrees

分支隔离机制，支持并行开发：

- 不同分支之间互不干扰
- 可以同时运行多个实例
- 轻松切换工作上下文

### 对话管理命令（cli 命令）

| 命令 | 用途 |
|-|-|
| `/compact` | 压缩过长对话，节省上下文 |
| `/fork` | 创建分支对话，尝试不同方案 |
| `/plan` | 启用计划模式，先规划再执行 |

---

## 最佳实践总结

### 工作流优化

1. **单实例单任务原则**：每个实例专注于一个任务，避免上下文污染
2. **合理分类**：先规划好文件夹和线程的结构
3. **使用 Plan Mode**：大型项目先规划再执行
4. **自动化前验证**：确保流程稳定后再创建自动化任务

### 提示词优化

1. 使用四要素法（Goal/Context/Constraints/Done When）
2. 将重复规则放入 AGENTS.md
3. 保持规则简洁明了
4. 定期更新以适应项目变化

### 记忆管理

1. 利用 AGENTS.md 建立长期记忆
2. 及时使用 `/compact` 压缩长对话（cli 版本）
3. 使用 `/fork` 创建分支尝试不同方案（cli 版本）

---
