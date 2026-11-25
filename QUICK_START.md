# 快速开始指南

## Windows 用户

### 1. 安装Python依赖（推荐使用脚本）

**双击运行：** `backend/install.bat`

**或手动执行：**
```cmd
cd backend
python -m pip install -r requirements.txt
```

如果提示"python 不是命令"，尝试：
```cmd
py -m pip install -r requirements.txt
```

### 2. 配置数据库

1. 创建MySQL数据库：
```sql
CREATE DATABASE weather_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. 创建 `backend/.env` 文件：
```env
DB_NAME=weather_system
DB_USER=root
DB_PASSWORD=你的密码
DB_HOST=localhost
DB_PORT=3306
```

### 3. 初始化数据库

**方式一：使用初始化脚本（推荐）**
```cmd
cd backend
init_db.bat
```

**方式二：手动执行**
```cmd
cd backend
python init_db.py
# 或
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 4. 安装前端依赖

```cmd
cd frontend
npm install
```

### 5. 启动服务

**方式一：使用启动脚本**
```cmd
start.bat
```

**方式二：手动启动**

打开两个命令行窗口：

**窗口1 - 后端：**
```cmd
cd backend
python manage.py runserver
```

**窗口2 - 前端：**
```cmd
cd frontend
npm run dev
```

### 6. 访问系统

打开浏览器访问：`http://localhost:5173`

---

## Linux/Mac 用户

### 1. 安装Python依赖

**使用脚本：**
```bash
cd backend
chmod +x install.sh
./install.sh
```

**或手动执行：**
```bash
cd backend
python3 -m pip install -r requirements.txt
```

### 2. 配置数据库

同Windows步骤2

### 3. 初始化数据库

**方式一：使用初始化脚本（推荐）**
```bash
cd backend
chmod +x init_db.sh
./init_db.sh
```

**方式二：手动执行**
```bash
cd backend
python3 init_db.py
# 或
python3 manage.py makemigrations
python3 manage.py migrate
python3 manage.py createsuperuser
```

### 4. 安装前端依赖

```bash
cd frontend
npm install
```

### 5. 启动服务

**方式一：使用启动脚本**
```bash
chmod +x start.sh
./start.sh
```

**方式二：手动启动**

打开两个终端：

**终端1 - 后端：**
```bash
cd backend
python3 manage.py runserver
```

**终端2 - 前端：**
```bash
cd frontend
npm run dev
```

### 6. 访问系统

打开浏览器访问：`http://localhost:5173`

---

## 常见问题快速解决

### ❌ "pip 不是命令"

**解决方案：**
```bash
# Windows
python -m pip install -r requirements.txt
# 或
py -m pip install -r requirements.txt

# Linux/Mac
python3 -m pip install -r requirements.txt
```

### ❌ "python 不是命令"

1. 确认已安装Python
2. Windows：安装时勾选"Add Python to PATH"
3. 或使用 `py` 命令（Windows）

### ❌ "mysqlclient 安装失败"

**Windows：**
- 下载安装 [MySQL Connector/C](https://dev.mysql.com/downloads/connector/c/)
- 或使用预编译版本：`pip install mysqlclient --only-binary :all:`

**Linux：**
```bash
sudo apt-get install python3-dev default-libmysqlclient-dev
```

**Mac：**
```bash
brew install mysql
```

### ❌ "npm 不是命令"

1. 安装Node.js：https://nodejs.org/
2. 重启命令行窗口

---

## 需要帮助？

查看详细文档：
- `INSTALL.md` - 完整安装指南
- `README.md` - 项目说明

