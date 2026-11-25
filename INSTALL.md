# 安装指南

## 系统要求

- Python 3.9 或更高版本
- Node.js 16 或更高版本
- MySQL 5.7 或更高版本
- Git

## 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd 基于\ Python\ 的天气查询与预警提示系统设计
```

### 2. 数据库设置

#### 2.1 创建数据库

登录 MySQL，执行以下命令：

```sql
CREATE DATABASE weather_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

#### 2.2 配置数据库连接

编辑 `backend/.env` 文件（如果不存在，复制 `.env.example`）：

```env
DB_NAME=weather_system
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=3306
```

### 3. 后端设置

#### 3.1 创建虚拟环境

**Windows:**
```bash
cd backend
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
```

#### 3.2 安装Python依赖

**如果 `pip` 命令不可用，请尝试以下方式：**

**方式一：使用 python -m pip（推荐）**
```bash
python -m pip install -r requirements.txt
```

**方式二：使用 pip3**
```bash
pip3 install -r requirements.txt
```

**方式三：Windows 系统**
```bash
py -m pip install -r requirements.txt
```

**方式四：检查Python是否安装**
```bash
# 检查Python版本
python --version
# 或
python3 --version
# Windows
py --version
```

如果提示"不是内部或外部命令"，请：
1. 确认已安装Python（从 [python.org](https://www.python.org/downloads/) 下载）
2. 安装时勾选"Add Python to PATH"
3. 或手动添加Python到系统PATH环境变量

**注意：** 如果安装 `mysqlclient` 失败，请先安装 MySQL 开发库：

**Windows:**
- 下载并安装 [MySQL Connector/C](https://dev.mysql.com/downloads/connector/c/)
- 或使用 `pip install mysqlclient --no-cache-dir`

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install python3-dev default-libmysqlclient-dev build-essential
```

**Mac:**
```bash
brew install mysql
export PATH="/usr/local/opt/mysql/bin:$PATH"
```

#### 3.3 初始化数据库

**方式一：使用初始化脚本（推荐）**

**Windows:**
```bash
cd backend
init_db.bat
```

**Linux/Mac:**
```bash
cd backend
chmod +x init_db.sh
./init_db.sh
```

**方式二：手动执行**
```bash
cd backend
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

初始化脚本会自动：
- 检查数据库连接
- 创建所有迁移文件
- 执行数据库迁移
- 验证所有表是否创建成功
- 显示创建的表列表

#### 3.4 创建超级用户

如果使用初始化脚本，请单独执行：
```bash
python manage.py createsuperuser
```

按提示输入用户名、邮箱和密码。

### 4. 前端设置

#### 4.1 安装Node.js依赖

```bash
cd frontend
npm install
```

如果安装速度慢，可以使用国内镜像：

```bash
npm install --registry=https://registry.npmmirror.com
```

### 5. 配置API密钥

API密钥已预配置在 `backend/weather_system/settings.py` 中：

- 和风天气API密钥：`abdf382c76c3494dab9746e61b022d96`
- 高德地图API密钥：`a332a4b81eec4f51b34c55e076795119`

如需修改，请编辑 `backend/.env` 文件。

### 6. 启动服务

#### 方式一：使用启动脚本

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

#### 方式二：手动启动

**启动后端：**
```bash
cd backend
python manage.py runserver
```

后端将在 `http://localhost:8000` 启动。

**启动前端：**
```bash
cd frontend
npm run dev
```

前端将在 `http://localhost:5173` 启动。

### 7. 访问系统

打开浏览器访问：`http://localhost:5173`

## 常见问题

### 1. MySQL连接失败

- 检查MySQL服务是否启动
- 确认数据库用户名和密码正确
- 确认数据库已创建

### 2. pip 不是命令

**问题：** 提示"pip 不是内部或外部命令"或"command not found"

**解决方案：**

1. **使用 python -m pip（推荐）**
   ```bash
   python -m pip install -r requirements.txt
   ```

2. **Windows系统使用 py 命令**
   ```bash
   py -m pip install -r requirements.txt
   ```

3. **检查Python是否安装**
   ```bash
   python --version
   ```
   如果提示错误，请：
   - 从 [python.org](https://www.python.org/downloads/) 下载安装Python
   - 安装时务必勾选"Add Python to PATH"
   - 重启命令行窗口

4. **手动添加Python到PATH（Windows）**
   - 找到Python安装目录（通常在 `C:\Python39\` 或 `C:\Users\用户名\AppData\Local\Programs\Python\`）
   - 右键"此电脑" → "属性" → "高级系统设置" → "环境变量"
   - 在"系统变量"中找到"Path"，点击"编辑"
   - 添加Python安装目录和Scripts目录（如 `C:\Python39\` 和 `C:\Python39\Scripts\`）
   - 重启命令行窗口

5. **Linux/Mac系统**
   ```bash
   # 使用pip3
   pip3 install -r requirements.txt
   # 或安装pip
   sudo apt-get install python3-pip  # Ubuntu/Debian
   brew install python3              # Mac
   ```

### 3. mysqlclient安装失败

参考上述安装MySQL开发库的步骤。

### 4. 前端依赖安装失败

尝试清除缓存后重新安装：

```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### 5. API请求失败

- 检查网络连接
- 确认API密钥有效
- 查看浏览器控制台和Django日志

### 6. CORS错误

确保后端CORS配置正确，允许前端域名访问。

## 开发模式

### Django管理后台

访问：`http://localhost:8000/admin`

使用创建的超级用户登录。

### 调试模式

Django默认开启DEBUG模式，生产环境请关闭：

编辑 `backend/.env`：
```env
DEBUG=False
SECRET_KEY=your-secret-key-here
```

## 生产部署

### 后端部署

1. 使用 Gunicorn 或 uWSGI
2. 配置 Nginx 反向代理
3. 设置静态文件服务
4. 配置HTTPS

### 前端部署

1. 构建生产版本：
```bash
cd frontend
npm run build
```

2. 将 `dist` 目录部署到静态文件服务器或CDN

## 技术支持

如遇问题，请查看：
- README.md - 项目说明
- 功能设计文档.txt - 功能设计文档
- Django和Vue官方文档

