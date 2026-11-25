"""
测试和风天气API连接
直接使用requests库，在URL中拼接key参数
"""
import os
import django
import requests

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'weather_system.settings')
django.setup()

from django.conf import settings

def test_api():
    print("=" * 60)
    print("测试和风天气API")
    print("=" * 60)
    print("参考文档: https://dev.qweather.com/docs/api/geoapi/")
    print()
    
    api_key = settings.HEFENG_API_KEY
    # 使用自定义API HOST
    custom_host = getattr(settings, 'HEFENG_API_HOST', None)
    if custom_host:
        base_url = custom_host
    else:
        base_url = "https://devapi.qweather.com"  # 开发环境
        # base_url = "https://api.qweather.com"    # 生产环境
    
    print(f"API密钥: {api_key[:10]}...")
    print(f"API基础URL: {base_url}")
    print()
    
    # 测试搜索城市
    test_cities = ['北京', '上海', '郑州']
    
    for city in test_cities:
        print(f"测试搜索城市: {city}")
        
        # 直接拼接key参数到URL
        endpoint = "geo/v2/city/lookup"
        url = f"{base_url}/{endpoint}"
        params = {
            'location': city,
            'number': 20,
            'lang': 'zh',
            'key': api_key  # 直接拼接key参数
        }
        
        full_url = f"{url}?location={city}&number=20&lang=zh&key={api_key}"
        print(f"  请求URL: {full_url}")
        print(f"  使用GeoAPI v2版本，key参数方式")
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get('code') == '200' and data.get('location'):
                cities = []
                for item in data['location']:
                    if not item.get('id') or not item.get('name'):
                        continue
                    cities.append({
                        'city_name': item.get('name', ''),
                        'city_code': item.get('id', ''),
                        'province': item.get('adm1', ''),
                        'adm2': item.get('adm2', ''),
                        'country': item.get('country', '中国'),
                        'longitude': float(item.get('lon', 0)),
                        'latitude': float(item.get('lat', 0)),
                    })
                
                if cities:
                    print(f"  ✓ 成功找到 {len(cities)} 个结果")
                    for c in cities[:3]:  # 只显示前3个
                        print(f"    - {c['city_name']} ({c['province']}) - {c['city_code']}")
                else:
                    print(f"  ✗ 未找到结果")
            else:
                error_msg = data.get('msg', '未知错误')
                print(f"  ✗ API返回错误: {error_msg} (code: {data.get('code')})")
        except requests.exceptions.HTTPError as e:
            print(f"  ✗ HTTP错误 {e.response.status_code}: {str(e)}")
            try:
                error_data = e.response.json()
                print(f"    错误详情: {error_data}")
            except:
                pass
        except Exception as e:
            print(f"  ✗ 错误: {e}")
        print()

if __name__ == '__main__':
    test_api()

