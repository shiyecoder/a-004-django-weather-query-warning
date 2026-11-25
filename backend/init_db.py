"""
数据库初始化脚本
自动创建所有数据库表和迁移文件
"""
import os
import sys
import django
from django.core.management import call_command
from django.db import connection

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'weather_system.settings')
django.setup()

from django.apps import apps
from users.models import User
from weather.models import City, WeatherData, Forecast, WeatherWarning
from users.models import FavoriteCity


def check_database_connection():
    """检查数据库连接"""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        print("✓ 数据库连接成功")
        return True
    except Exception as e:
        print(f"✗ 数据库连接失败: {e}")
        print("\n请检查：")
        print("1. MySQL服务是否启动")
        print("2. 数据库是否已创建")
        print("3. backend/.env 文件中的数据库配置是否正确")
        return False


def create_migrations():
    """创建迁移文件"""
    print("\n[1/3] 创建迁移文件...")
    try:
        call_command('makemigrations', verbosity=1, interactive=False)
        print("✓ 迁移文件创建成功")
        return True
    except Exception as e:
        print(f"✗ 创建迁移文件失败: {e}")
        return False


def run_migrations():
    """执行数据库迁移"""
    print("\n[2/3] 执行数据库迁移...")
    try:
        call_command('migrate', verbosity=1, interactive=False)
        print("✓ 数据库迁移成功")
        return True
    except Exception as e:
        print(f"✗ 数据库迁移失败: {e}")
        return False


def list_tables():
    """列出所有已创建的表"""
    print("\n[3/3] 检查数据库表...")
    try:
        with connection.cursor() as cursor:
            # MySQL查询所有表
            cursor.execute("SHOW TABLES")
            tables = [row[0] for row in cursor.fetchall()]
            
            # 预期的表列表
            expected_tables = [
                'django_migrations',
                'django_content_type',
                'django_session',
                'auth_group',
                'auth_group_permissions',
                'auth_permission',
                'users',  # 自定义用户表
                'favorite_cities',
                'cities',
                'weather_data',
                'forecasts',
                'warnings',
            ]
            
            print(f"\n已创建的表 ({len(tables)} 个):")
            for table in sorted(tables):
                status = "✓" if table in expected_tables else "?"
                print(f"  {status} {table}")
            
            # 检查缺失的表
            missing_tables = [t for t in expected_tables if t not in tables]
            if missing_tables:
                print(f"\n⚠ 缺失的表 ({len(missing_tables)} 个):")
                for table in missing_tables:
                    print(f"  ✗ {table}")
                return False
            else:
                print("\n✓ 所有预期的表都已创建")
                return True
                
    except Exception as e:
        print(f"✗ 检查表失败: {e}")
        return False


def verify_models():
    """验证模型是否正确"""
    print("\n验证模型...")
    try:
        # 检查所有模型
        models = [
            ('User', User),
            ('FavoriteCity', FavoriteCity),
            ('City', City),
            ('WeatherData', WeatherData),
            ('Forecast', Forecast),
            ('WeatherWarning', WeatherWarning),
        ]
        
        for name, model in models:
            try:
                # 尝试获取表名
                table_name = model._meta.db_table
                print(f"  ✓ {name} -> {table_name}")
            except Exception as e:
                print(f"  ✗ {name}: {e}")
                return False
        
        return True
    except Exception as e:
        print(f"✗ 验证模型失败: {e}")
        return False


def init_data():
    """初始化数据库"""
    print("=" * 60)
    print("数据库初始化脚本")
    print("=" * 60)
    
    # 检查数据库连接
    if not check_database_connection():
        sys.exit(1)
    
    # 验证模型
    if not verify_models():
        print("\n⚠ 模型验证失败，但继续执行迁移...")
    
    # 创建迁移文件
    if not create_migrations():
        print("\n⚠ 创建迁移文件时出现问题，继续执行...")
    
    # 执行迁移
    if not run_migrations():
        print("\n✗ 数据库迁移失败，请检查错误信息")
        sys.exit(1)
    
    # 列出所有表
    if not list_tables():
        print("\n⚠ 部分表可能未创建，请检查错误信息")
    
    print("\n" + "=" * 60)
    print("数据库初始化完成！")
    print("=" * 60)
    print("\n下一步：")
    print("1. 创建超级用户: python manage.py createsuperuser")
    print("2. 启动服务器: python manage.py runserver")
    print("\n")


if __name__ == '__main__':
    try:
        init_data()
    except KeyboardInterrupt:
        print("\n\n用户中断操作")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

