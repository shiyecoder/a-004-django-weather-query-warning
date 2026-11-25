"""
检查数据库表的脚本
显示当前数据库中所有表的信息
"""
import os
import django
from django.db import connection

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'weather_system.settings')
django.setup()


def check_tables():
    """检查数据库中的所有表"""
    print("=" * 60)
    print("数据库表检查")
    print("=" * 60)
    
    try:
        with connection.cursor() as cursor:
            # 获取所有表
            cursor.execute("SHOW TABLES")
            tables = [row[0] for row in cursor.fetchall()]
            
            print(f"\n当前数据库中共有 {len(tables)} 张表：\n")
            
            # 分类显示
            django_tables = []
            auth_tables = []
            user_tables = []
            weather_tables = []
            other_tables = []
            
            for table in sorted(tables):
                if table.startswith('django_'):
                    django_tables.append(table)
                elif table.startswith('auth_'):
                    auth_tables.append(table)
                elif table in ['users', 'favorite_cities']:
                    user_tables.append(table)
                elif table in ['cities', 'weather_data', 'forecasts', 'warnings']:
                    weather_tables.append(table)
                else:
                    other_tables.append(table)
            
            # 显示Django系统表
            if django_tables:
                print("Django 系统表:")
                for table in django_tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    print(f"  ✓ {table:30} ({count} 条记录)")
                print()
            
            # 显示认证表
            if auth_tables:
                print("Django Auth 认证表:")
                for table in auth_tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    print(f"  ✓ {table:30} ({count} 条记录)")
                print()
            
            # 显示用户表
            if user_tables:
                print("用户相关表:")
                for table in user_tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    print(f"  ✓ {table:30} ({count} 条记录)")
                print()
            else:
                print("用户相关表:")
                print("  ✗ users (缺失)")
                print("  ✗ favorite_cities (缺失)")
                print()
            
            # 显示天气表
            if weather_tables:
                print("天气相关表:")
                for table in weather_tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    print(f"  ✓ {table:30} ({count} 条记录)")
                print()
            else:
                print("天气相关表:")
                print("  ✗ cities (缺失)")
                print("  ✗ weather_data (缺失)")
                print("  ✗ forecasts (缺失)")
                print("  ✗ warnings (缺失)")
                print()
            
            # 显示其他表
            if other_tables:
                print("其他表:")
                for table in other_tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    print(f"  ? {table:30} ({count} 条记录)")
                print()
            
            # 检查缺失的表
            expected_tables = {
                'Django系统表': ['django_migrations', 'django_content_type', 'django_session', 'django_admin_log'],
                '认证表': ['auth_group', 'auth_permission', 'auth_group_permissions'],
                '用户表': ['users', 'favorite_cities'],
                '天气表': ['cities', 'weather_data', 'forecasts', 'warnings'],
            }
            
            missing_tables = []
            for category, table_list in expected_tables.items():
                for table in table_list:
                    if table not in tables:
                        missing_tables.append((category, table))
            
            if missing_tables:
                print("=" * 60)
                print("缺失的表:")
                print("=" * 60)
                for category, table in missing_tables:
                    print(f"  ✗ {category}: {table}")
                print()
                print("解决方案:")
                print("  1. 运行: python manage.py makemigrations")
                print("  2. 运行: python manage.py migrate")
                print("  3. 或运行: python init_db.py")
            else:
                print("=" * 60)
                print("✓ 所有预期的表都已创建！")
                print("=" * 60)
            
            # 显示表结构示例
            if 'users' in tables:
                print("\n用户表结构示例:")
                cursor.execute("DESCRIBE users")
                columns = cursor.fetchall()
                print(f"{'字段名':<20} {'类型':<20} {'允许NULL':<10} {'键':<10}")
                print("-" * 60)
                for col in columns[:10]:  # 只显示前10个字段
                    print(f"{col[0]:<20} {col[1]:<20} {col[2]:<10} {col[3]:<10}")
                if len(columns) > 10:
                    print(f"... 还有 {len(columns) - 10} 个字段")
            
    except Exception as e:
        print(f"✗ 检查失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    check_tables()







