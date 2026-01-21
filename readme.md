# Happy8 彩票号码分析预测系统

一个基于Python Flask和Vue.js开发的Happy8彩票号码分析预测系统，提供号码预测、组合统计、推荐号码等功能。

## 🖼️ 系统界面

<img src="八号引擎.png" alt="八号引擎系统界面" width="800">

## 📋 功能特点

- **号码预测**：基于历史数据预测下一期可能出现的号码
- **多号码统计**：统计2-10号码组合的出现概率和规律
- **推荐号码**：智能推荐高频和低频号码
- **未来5期预测**：预测未来5期的高概率号码
- **投注管理**：支持号码选择、投注记录保存和管理
- **实时数据**：从官方API获取最新中奖数据
- **友好界面**：基于Vue 3开发的现代化前端界面

## 🚀 快速开始

### 环境要求

- Python 3.8+
- Node.js 14+
- npm 6+

### 安装步骤

#### 1. 克隆项目

```bash
git clone https://gitee.com/chenlin556666/happy8-lottery-prediction.git
cd happy8-lottery-prediction
```

#### 2. 安装后端依赖

```bash
cd happy8-backend
pip install -r requirements.txt
```

#### 3. 安装前端依赖

```bash
cd ../happy8-vue
npm install
```

#### 4. 启动服务

**启动后端服务**：
```bash
cd ../happy8-backend
python app.py
```

**启动前端服务**：
```bash
cd ../happy8-vue
npm run dev
```

#### 5. 访问应用

- 前端应用：http://localhost:5174
- 后端API：http://127.0.0.1:5000

## 📦 项目结构

```
happy8-lottery-prediction/
├── happy8-backend/        # 后端服务
│   ├── app.py             # Flask应用入口
│   ├── requirements.txt   # Python依赖
│   └── ...
├── happy8-vue/            # 前端应用
│   ├── src/               # Vue源代码
│   ├── public/            # 静态资源
│   ├── package.json       # npm依赖
│   └── ...
├── fetchhappy8.py         # 独立的数据获取和预测工具
├── LICENSE                # 开源许可证
├── README.md              # 项目说明
└── .gitignore            # Git忽略文件
```

## 🛠️ 技术栈

### 后端
- Python 3.8+
- Flask - Web框架
- Flask-CORS - 跨域支持
- requests - HTTP请求

### 前端
- Vue 3 - JavaScript框架
- Vite - 构建工具

## 🔧 核心API

| 接口 | 方法 | 功能 |
|------|------|------|
| `/api/predict` | POST | 预测下一期号码 |
| `/api/combo_stats` | POST | 统计多号码组合概率 |
| `/api/recommend_numbers` | GET | 获取推荐号码 |
| `/api/future_probability` | GET | 预测未来5期号码 |
| `/api/latest_winning_numbers` | GET | 获取最新中奖号码 |

## 📊 算法说明

### 预测算法

1. **高频低频分析**：统计历史数据中的高频和低频号码
2. **间隔分析**：基于号码出现的间隔时间预测
3. **综合概率**：结合基础概率和间隔因素计算综合概率
4. **冷热转换**：检测冷号升温迹象

### 推荐策略

- 合并高频和低频号码形成候选池
- 随机生成多组组合
- 统计号码出现频率
- 选择出现次数最多的号码作为推荐

## 📄 许可证

本项目采用 [MIT License](LICENSE) 开源协议。

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

1. Fork本项目
2. 创建新分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -am 'Add some feature'`
4. 推送到分支：`git push origin feature/your-feature`
5. 提交Pull Request

## 📞 联系方式

如有问题或建议，欢迎通过以下方式联系：

- Gitee Issues：https://gitee.com/chenlin556666/happy8-lottery-prediction/issues

## 📝 免责声明

本项目仅用于学习和研究目的，不构成任何彩票投注建议。彩票中奖具有随机性，请勿过度依赖预测结果。

## 📈 未来计划

- [ ] 添加更多预测算法
- [ ] 支持更多彩票类型
- [ ] 增加数据分析可视化
- [ ] 添加用户认证和个性化设置
- [ ] 支持移动端适配

---

**Happy8彩票号码分析预测系统** - 基于数据科学的智能预测工具

**作者**：小鲁班  
**最后更新**：2026-01-21