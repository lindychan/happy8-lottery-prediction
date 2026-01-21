# Happy8 彩票预测系统部署指南

## 1. 环境要求

### 1.1 基础环境

| 环境 | 版本要求 | 说明 |
|------|----------|------|
| Python | 3.8+ | 后端开发语言 |
| Node.js | 14+ | 前端开发环境 |
| npm | 6+ | Node.js 包管理工具 |
| Git | 2.0+ | 版本控制工具 |
| 浏览器 | Chrome 90+ 或 Firefox 88+ | 前端页面访问 |

### 1.2 可选环境

| 环境 | 版本要求 | 说明 |
|------|----------|------|
| Docker | 20.10+ | 容器化部署 |
| Docker Compose | 1.29+ | 多容器编排 |

## 2. 安装部署

### 2.1 克隆项目

```bash
git clone https://gitee.com/chenlin556666/happy8-lottery-prediction.git
cd happy8-lottery-prediction
```

### 2.2 后端部署

#### 2.2.1 安装依赖

```bash
cd happy8-backend
# 创建虚拟环境（推荐）
python -m venv .venv
# 激活虚拟环境
# Windows
.venv\Scripts\activate
# Linux/Mac
# source .venv/bin/activate
# 安装依赖
pip install -r requirements.txt
```

#### 2.2.2 配置文件

后端服务默认使用以下配置：

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| 服务端口 | 5000 | Flask 服务监听端口 |
| 调试模式 | True | 开发模式下启用调试 |
| CORS | 允许所有跨域请求 | 前端访问支持 |

如需修改配置，可以在 `app.py` 文件中直接修改：

```python
# 修改端口号
if __name__ == '__main__':
    app.run(debug=True, port=5001)  # 修改 port 参数
```

#### 2.2.3 启动后端服务

```bash
# 在 happy8-backend 目录下
python app.py
# 或使用虚拟环境
.venv\Scripts\python.exe app.py
```

启动成功后，后端服务将在 `http://localhost:5000` 运行。

### 2.3 前端部署

#### 2.3.1 安装依赖

```bash
cd ../happy8-vue
npm install
```

#### 2.3.2 配置文件

前端服务默认使用以下配置：

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| 开发服务器端口 | 5174 | Vite 开发服务器端口 |
| 后端 API 地址 | http://localhost:5000/api | 后端 API 基础 URL |

如需修改后端 API 地址，可以在前端代码中修改：

```javascript
// 在 happy8-vue/src/App.vue 中
// 修改 API 请求的基础 URL
const apiBaseUrl = ref('http://localhost:5000/api');
```

#### 2.3.3 启动前端服务

```bash
# 在 happy8-vue 目录下
npm run dev
```

启动成功后，前端服务将在 `http://localhost:5174` 运行。

#### 2.3.4 构建生产版本

```bash
# 在 happy8-vue 目录下
npm run build
```

构建成功后，生产版本将生成在 `happy8-vue/dist` 目录下。

## 3. Docker 部署

### 3.1 准备 Docker 环境

确保已安装 Docker 和 Docker Compose：

```bash
docker --version
docker-compose --version
```

### 3.2 创建 Docker Compose 文件

在项目根目录创建 `docker-compose.yml` 文件：

```yaml
version: '3.8'

services:
  backend:
    build:
      context: ./happy8-backend
      dockerfile: Dockerfile
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=development
    volumes:
      - ./happy8-backend:/app
    networks:
      - app-network

  frontend:
    build:
      context: ./happy8-vue
      dockerfile: Dockerfile
    ports:
      - "5174:5174"
    depends_on:
      - backend
    volumes:
      - ./happy8-vue:/app
    networks:
      - app-network

networks:
  app-network:
    driver: bridge
```

### 3.3 创建 Dockerfile

#### 3.3.1 后端 Dockerfile

在 `happy8-backend` 目录创建 `Dockerfile`：

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
```

#### 3.3.2 前端 Dockerfile

在 `happy8-vue` 目录创建 `Dockerfile`：

```dockerfile
FROM node:16-alpine

WORKDIR /app

COPY package*.json ./

RUN npm install

COPY . .

EXPOSE 5174

CMD ["npm", "run", "dev"]
```

### 3.4 启动 Docker 容器

```bash
# 在项目根目录下
docker-compose up -d
```

启动成功后，可以通过以下地址访问服务：
- 前端：http://localhost:5174
- 后端：http://localhost:5000

### 3.5 查看容器状态

```bash
docker-compose ps
```

### 3.6 停止容器

```bash
docker-compose down
```

## 4. 生产环境部署

### 4.1 后端生产环境配置

1. 修改 `app.py`，关闭调试模式：

```python
if __name__ == '__main__':
    app.run(debug=False, port=5000)
```

2. 使用 Gunicorn 或 uWSGI 作为 WSGI 服务器：

```bash
# 安装 Gunicorn
pip install gunicorn
# 启动服务
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 4.2 前端生产环境部署

1. 构建生产版本：

```bash
cd happy8-vue
npm run build
```

2. 使用 Nginx 部署：

创建 Nginx 配置文件 `happy8.conf`：

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        root /path/to/happy8-lottery-prediction/happy8-vue/dist;
        index index.html;
        try_files $uri $uri/ /index.html;
    }
    
    location /api {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

3. 重启 Nginx：

```bash
sudo nginx -s reload
```

## 5. 服务验证

### 5.1 后端服务验证

访问 `http://localhost:5000/api/recommend_numbers`，应该返回推荐号码的 JSON 数据：

```json
{
  "high_frequency": [(10, 5), (71, 4), ...],
  "low_frequency": [(5, 1), (15, 1), ...],
  "candidate_pool_size": 20,
  "recommended_numbers": [10, 71, 3, ...]
}
```

### 5.2 前端服务验证

打开浏览器，访问 `http://localhost:5174`，应该能看到 Happy8 预测系统的登录界面。

## 6. 常见问题

### 6.1 端口被占用

**问题**：启动服务时提示端口已被占用。

**解决方案**：
- 修改服务端口，如后端修改 `app.py` 中的 `port` 参数
- 前端修改 `vite.config.js` 中的端口配置
- 或关闭占用该端口的其他进程

### 6.2 依赖安装失败

**问题**：`pip install -r requirements.txt` 或 `npm install` 失败。

**解决方案**：
- 检查网络连接
- 更新包管理工具：`pip install --upgrade pip` 或 `npm install -g npm@latest`
- 使用国内镜像源：
  - Python：`pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`
  - Node.js：`npm install --registry=https://registry.npmmirror.com`

### 6.3 前端无法访问后端

**问题**：前端页面无法获取后端数据。

**解决方案**：
- 检查后端服务是否正常运行
- 检查 CORS 配置
- 检查前端 API 地址配置是否正确

### 6.4 Docker 启动失败

**问题**：`docker-compose up` 失败。

**解决方案**：
- 检查 Docker 和 Docker Compose 版本
- 检查 Dockerfile 和 docker-compose.yml 语法
- 查看详细日志：`docker-compose logs -f`

## 7. 监控与维护

### 7.1 日志查看

- 后端日志：直接在控制台查看或重定向到文件
  ```bash
  python app.py > app.log 2>&1
  ```
- 前端日志：在浏览器开发者工具中查看
- Docker 日志：
  ```bash
  docker-compose logs -f
  ```

### 7.2 定时更新

定期更新项目代码：

```bash
git pull origin main
# 更新后端依赖
cd happy8-backend
pip install -r requirements.txt
# 更新前端依赖
cd ../happy8-vue
npm install
```

### 7.3 备份数据

定期备份投注记录文件：

```bash
# 在 happy8-backend 目录下
cp -r bets/ /path/to/backup/$(date +%Y%m%d)
```

## 8. 联系方式

如有部署相关问题，欢迎通过以下方式联系：

- Gitee Issues：https://gitee.com/chenlin556666/happy8-lottery-prediction/issues
- 作者：小鲁班

---

**最后更新时间**：2026-01-21
**文档版本**：1.0