# 数据库表结构说明

## 应该创建的所有表（共约20+张表）

### 1. Django 系统表（10张）

这些表由Django框架自动创建：

1. **django_migrations** - 记录所有迁移历史
2. **django_content_type** - 内容类型表
3. **django_session** - 会话表
4. **django_admin_log** - 管理后台操作日志

### 2. Django Auth 认证表（6张）

这些表由 `django.contrib.auth` 创建：

5. **auth_group** - 用户组表
6. **auth_group_permissions** - 用户组权限关联表
7. **auth_permission** - 权限表
8. **auth_user_groups** - 用户和组关联表（如果使用默认User模型）
9. **auth_user_user_permissions** - 用户权限关联表（如果使用默认User模型）

**注意：** 由于我们使用了自定义User模型（`users.User`），所以不会创建 `auth_user` 表，而是创建 `users` 表。

### 3. 用户相关表（2张）

由 `users` 应用创建：

10. **users** - 用户表（自定义User模型）
    - id, username, email, password, avatar, default_city, temperature_unit, warning_notification, create_time 等字段
    - 继承自 AbstractUser，包含所有Django用户字段

11. **favorite_cities** - 收藏城市表
    - id, user_id, city_name, city_code, province, longitude, latitude, create_time

### 4. 天气相关表（4张）

由 `weather` 应用创建：

12. **cities** - 城市表
    - id, city_name, city_code, province, country, longitude, latitude

13. **weather_data** - 天气数据表
    - id, city_id, data_time, temperature, humidity, wind_speed, wind_direction, pressure, weather_condition, visibility, update_time

14. **forecasts** - 天气预报表
    - id, city_id, forecast_date, max_temp, min_temp, weather_condition, precipitation_prob, wind_speed, wind_direction, update_time

15. **warnings** - 天气预警表
    - id, city_id, warning_type, warning_level, warning_content, issue_time, expire_time, is_active

## 总计：约 22 张表

## 如果只创建了3张表，可能的原因：

1. **迁移文件未创建**
   - 需要先运行 `python manage.py makemigrations`
   - 这会为 `users` 和 `weather` 应用创建迁移文件

2. **迁移未执行**
   - 需要运行 `python manage.py migrate`
   - 这会执行所有迁移，创建所有表

3. **应用未正确注册**
   - 检查 `settings.py` 中的 `INSTALLED_APPS` 是否包含 `users` 和 `weather`

4. **自定义User模型配置问题**
   - 确保 `AUTH_USER_MODEL = 'users.User'` 在第一次迁移之前设置

## 解决步骤：

### 步骤1：创建迁移文件

```bash
cd backend
python manage.py makemigrations users
python manage.py makemigrations weather
```

### 步骤2：执行迁移

```bash
python manage.py migrate
```

### 步骤3：验证表是否创建

```bash
python manage.py dbshell
```

然后在MySQL中执行：
```sql
SHOW TABLES;
```

应该看到约22张表。

### 步骤4：使用初始化脚本（推荐）

```bash
cd backend
python init_db.py
```

或使用批处理文件：
```bash
init_db.bat  # Windows
./init_db.sh  # Linux/Mac
```

## 检查当前表的方法

### 方法1：使用Django shell

```bash
python manage.py shell
```

```python
from django.db import connection
cursor = connection.cursor()
cursor.execute("SHOW TABLES")
tables = [row[0] for row in cursor.fetchall()]
print(f"共有 {len(tables)} 张表：")
for table in sorted(tables):
    print(f"  - {table}")
```

### 方法2：直接查询MySQL

```sql
USE weather_system;
SHOW TABLES;
SELECT COUNT(*) as table_count FROM information_schema.tables 
WHERE table_schema = 'weather_system';
```

## 常见问题

### Q: 为什么只有3张表？

A: 通常是因为：
- 只执行了 `migrate` 但没有先执行 `makemigrations`
- 或者迁移文件创建失败
- 或者应用没有正确注册

### Q: 如何重新创建所有表？

A: 
1. 删除所有迁移文件（保留 `__init__.py`）
2. 删除数据库中的所有表
3. 重新运行 `makemigrations` 和 `migrate`

**警告：** 这会删除所有数据！

### Q: 迁移文件应该在哪里？

A: 
- `backend/users/migrations/` - 用户应用的迁移文件
- `backend/weather/migrations/` - 天气应用的迁移文件

每个应用都应该有一个 `migrations` 目录，里面至少有一个 `__init__.py` 文件。







