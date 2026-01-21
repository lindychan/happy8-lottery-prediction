# Happy8 彩票预测系统开发手册

## 1. 项目概述

Happy8 彩票预测系统是一个基于 Python Flask 和 Vue 3 开发的彩票号码分析预测系统，提供号码预测、组合统计、推荐号码等功能。

### 1.1 技术栈

| 分类 | 技术/框架 | 版本 | 用途 |
|------|-----------|------|------|
| 后端 | Python | 3.8+ | 开发语言 |
| 后端 | Flask | 2.0+ | Web 框架 |
| 后端 | Flask-CORS | 3.0+ | 跨域支持 |
| 后端 | requests | 2.28+ | HTTP 请求 |
| 前端 | Vue.js | 3.3+ | 前端框架 |
| 前端 | Vite | 4.4+ | 构建工具 |
| 前端 | CSS3 | - | 样式设计 |
| 开发工具 | Git | 2.0+ | 版本控制 |
| 开发工具 | npm | 6+ | 前端包管理 |
| 开发工具 | pip | 21+ | Python 包管理 |

### 1.2 项目架构

项目采用前后端分离架构：

```
happy8-lottery-prediction/
├── happy8-backend/        # 后端服务
│   ├── app.py             # Flask 应用入口
│   ├── requirements.txt   # Python 依赖
│   └── ...
├── happy8-vue/            # 前端应用
│   ├── src/               # Vue 源代码
│   ├── public/            # 静态资源
│   ├── package.json       # npm 依赖
│   └── ...
├── fetchhappy8.py         # 独立的数据获取和预测工具
├── LICENSE                # 开源许可证
├── README.md              # 项目说明
└── .gitignore            # Git 忽略文件
```

## 2. 开发环境搭建

### 2.1 克隆项目

```bash
git clone https://gitee.com/chenlin556666/happy8-lottery-prediction.git
cd happy8-lottery-prediction
```

### 2.2 后端开发环境

#### 2.2.1 安装依赖

```bash
cd happy8-backend
# 创建虚拟环境
python -m venv .venv
# 激活虚拟环境
# Windows
.venv\Scripts\activate
# Linux/Mac
# source .venv/bin/activate
# 安装依赖
pip install -r requirements.txt
```

#### 2.2.2 启动开发服务器

```bash
python app.py
```

后端服务将在 `http://localhost:5000` 运行，支持热重载（调试模式下）。

### 2.3 前端开发环境

#### 2.3.1 安装依赖

```bash
cd ../happy8-vue
npm install
```

#### 2.3.2 启动开发服务器

```bash
npm run dev
```

前端服务将在 `http://localhost:5174` 运行，支持热重载。

## 3. 代码结构

### 3.1 后端代码结构

```
happy8-backend/
├── app.py                 # Flask 应用入口，包含所有 API 路由
├── requirements.txt       # Python 依赖列表
└── bets/                  # 投注记录保存目录（自动创建）
```

### 3.2 前端代码结构

```
happy8-vue/
├── src/
│   ├── App.vue            # 主应用组件
│   ├── main.js            # 应用入口文件
│   ├── components/        # Vue 组件（目前未使用，所有功能在 App.vue 中）
│   ├── assets/            # 静态资源
│   └── style.css          # 全局样式
├── public/
│   ├── index.html         # HTML 模板
│   └── favicon.ico        # 网站图标
├── package.json           # npm 依赖和脚本
├── vite.config.js         # Vite 配置
└── .gitignore             # Git 忽略文件
```

## 4. 核心功能模块

### 4.1 后端核心模块

#### 4.1.1 数据获取模块

- **功能**：从官方 API 获取历史中奖数据
- **核心函数**：`getData(pageSize)`
- **位置**：`happy8-backend/app.py`

#### 4.1.2 号码预测模块

- **功能**：基于历史数据预测未来号码
- **核心函数**：`predict_high_probability_numbers(listData, future_periods=5, top_n=40)`
- **位置**：`happy8-backend/app.py`

#### 4.1.3 组合统计模块

- **功能**：统计二数组合和多号码组合的出现次数和概率
- **核心函数**：`pair_probabilities(data, top_n=None)`, `multi_num_combination_stats(data, listData, combo_size, top_n=20, min_count=1, sort_by='recent_probability')`
- **位置**：`happy8-backend/app.py`

#### 4.1.4 推荐号码模块

- **功能**：推荐高频和低频号码
- **核心函数**：`getNextNums(countNums)`
- **位置**：`happy8-backend/app.py`

### 4.2 前端核心模块

#### 4.2.1 主应用组件

- **功能**：实现所有前端功能，包括号码选择、投注管理、结果展示等
- **位置**：`happy8-vue/src/App.vue`

#### 4.2.2 状态管理

- **功能**：管理应用状态，包括号码选择、投注记录等
- **实现方式**：使用 Vue 3 Composition API 的 `ref` 和 `computed`
- **位置**：`happy8-vue/src/App.vue`

#### 4.2.3 API 调用

- **功能**：与后端 API 交互
- **实现方式**：使用 JavaScript `fetch` API
- **位置**：`happy8-vue/src/App.vue`

## 5. 开发流程

### 5.1 代码规范

#### 5.1.1 Python 代码规范

- 遵循 PEP8 规范
- 使用 4 个空格进行缩进
- 变量名使用下划线命名法（snake_case）
- 函数名使用下划线命名法（snake_case）
- 类名使用驼峰命名法（PascalCase）
- 为关键函数添加文档字符串

#### 5.1.2 JavaScript/Vue 代码规范

- 使用 2 个空格进行缩进
- 变量名和函数名使用驼峰命名法（camelCase）
- 组件名使用 PascalCase
- 为关键代码添加注释
- 遵循 Vue 3 Composition API 最佳实践

### 5.2 开发工作流

1. **创建分支**：
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **开发代码**：
   - 遵循代码规范
   - 编写清晰的注释
   - 确保功能完整

3. **测试**：
   - 运行后端服务：`python app.py`
   - 运行前端服务：`npm run dev`
   - 在浏览器中测试功能

4. **提交代码**：
   ```bash
   git add .
   git commit -m "Add feature: your feature description"
   ```

5. **推送分支**：
   ```bash
   git push origin feature/your-feature-name
   ```

6. **创建 Pull Request**：
   - 前往 Gitee 仓库
   - 点击 "New Pull Request"
   - 选择源分支和目标分支
   - 填写 Pull Request 描述
   - 提交 Pull Request

### 5.3 代码审查

- 确保代码符合规范
- 检查功能是否完整
- 测试是否通过
- 代码是否有潜在的性能问题
- 是否有安全漏洞

## 6. API 开发指南

### 6.1 后端 API 设计原则

- 采用 RESTful API 设计风格
- 使用 JSON 格式进行数据交互
- 合理的状态码：200（成功）、400（请求错误）、500（服务器错误）
- 清晰的 API 文档

### 6.2 添加新 API 端点

在 `app.py` 中添加新的路由装饰器和处理函数：

```python
@app.route('/api/new_endpoint', methods=['GET', 'POST'])
def api_new_endpoint():
    # 获取请求参数
    # 处理业务逻辑
    # 返回响应
    return jsonify({"success": True, "data": result})
```

### 6.3 API 文档更新

添加新 API 后，需要更新 `API_DOCS.md` 文件，包括：
- API 描述
- 请求参数
- 响应示例
- 错误码

## 7. 测试指南

### 7.1 单元测试

#### 7.1.1 后端单元测试

使用 Python 内置的 `unittest` 模块编写单元测试：

```python
import unittest
from app import app

class TestAPI(unittest.TestCase):
    def setUp(self):
        app.testing = True
        self.client = app.test_client()
    
    def test_recommend_numbers(self):
        response = self.client.get('/api/recommend_numbers')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('recommended_numbers', data)

if __name__ == '__main__':
    unittest.main()
```

运行测试：

```bash
python -m unittest test_app.py
```

#### 7.1.2 前端单元测试

使用 Vue Test Utils 和 Jest 编写前端单元测试：

```javascript
import { mount } from '@vue/test-utils'
import App from './App.vue'

describe('App.vue', () => {
  test('renders correctly', () => {
    const wrapper = mount(App)
    expect(wrapper.text()).toContain('Happy8 彩票预测系统')
  })
})
```

运行测试：

```bash
npm run test
```

### 7.2 集成测试

手动测试前端和后端的集成：

1. 启动后端服务：`python app.py`
2. 启动前端服务：`npm run dev`
3. 在浏览器中访问 `http://localhost:5174`
4. 测试各项功能是否正常

## 8. 性能优化

### 8.1 后端性能优化

- 使用缓存减少重复计算
- 优化数据库查询（如果有）
- 使用异步处理提高并发能力
- 合理设置超时时间

### 8.2 前端性能优化

- 减少不必要的 API 请求
- 使用防抖和节流优化用户交互
- 优化组件渲染性能
- 使用 CDN 加载第三方库

## 9. 安全注意事项

### 9.1 后端安全

- 验证所有输入参数
- 防止 SQL 注入（如果有数据库）
- 防止 XSS 攻击
- 使用 HTTPS 协议
- 合理设置 CORS 策略

### 9.2 前端安全

- 验证用户输入
- 防止 XSS 攻击
- 防止 CSRF 攻击
- 安全存储敏感数据

## 10. 贡献指南

### 10.1 贡献方式

1. **报告问题**：通过 Gitee Issues 提交 bug 报告或功能建议
2. **提交代码**：
   - Fork 仓库
   - 创建分支
   - 提交更改
   - 推送分支
   - 创建 Pull Request
3. **改进文档**：更新 README.md、API_DOCS.md 等

### 10.2 提交规范

- 提交信息清晰简洁
- 使用英文或中文描述
- 包含问题编号（如果有）
- 示例：`Fix: #123 修复预测算法中的计算错误`

### 10.3 Pull Request 规范

- 描述清晰，包含功能说明和修改内容
- 确保测试通过
- 遵循代码规范
- 关联相关的 Issues

## 11. 版本管理

### 11.1 版本号规则

使用语义化版本号（Semantic Versioning）：

- **主版本号（Major）**：不兼容的 API 更改
- **次版本号（Minor）**：向下兼容的功能性新增
- **修订号（Patch）**：向下兼容的问题修正

### 11.2 发布流程

1. 更新 CHANGELOG.md 文件
2. 提交版本更新：
   ```bash
   git add CHANGELOG.md
   git commit -m "Release v1.1.0"
   ```
3. 创建标签：
   ```bash
   git tag v1.1.0
   ```
4. 推送标签：
   ```bash
   git push origin v1.1.0
   ```

## 12. 常见问题

### 12.1 开发环境问题

- **问题**：无法安装依赖
  **解决方案**：检查网络连接，使用国内镜像源

- **问题**：端口被占用
  **解决方案**：修改配置文件中的端口号

### 12.2 代码问题

- **问题**：后端服务无法启动
  **解决方案**：检查错误日志，确保依赖安装正确

- **问题**：前端页面空白
  **解决方案**：检查浏览器控制台错误，确保后端服务正常运行

### 12.3 API 问题

- **问题**：API 返回错误
  **解决方案**：检查请求参数，查看后端日志

- **问题**：前端无法访问后端 API
  **解决方案**：检查 CORS 配置，确保 API 地址正确

## 13. 联系方式

- Gitee Issues：https://gitee.com/chenlin556666/happy8-lottery-prediction/issues
- 作者：小鲁班

---

**最后更新时间**：2026-01-21
**文档版本**：1.0