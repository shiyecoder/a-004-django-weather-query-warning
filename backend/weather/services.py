import requests
import json
from datetime import datetime, timedelta
from django.conf import settings
from django.utils import timezone
from .models import City, WeatherData, Forecast, WeatherWarning


class HeFengWeatherService:
    """和风天气API服务"""
    
    # 根据和风天气官方文档：https://dev.qweather.com/docs/api/geoapi/
    # 使用GeoAPI v2版本
    BASE_URLS = [
        "https://devapi.qweather.com",  # 开发环境
        "https://api.qweather.com",      # 生产环境
    ]
    
    def __init__(self):
        self.api_key = settings.HEFENG_API_KEY
        # 如果配置了自定义API Host，使用自定义Host
        custom_host = getattr(settings, 'HEFENG_API_HOST', None)
        if custom_host:
            host = custom_host.strip().rstrip('/')
            # 自动补全 scheme，避免 Invalid URL 错误
            if not host.startswith(('http://', 'https://')):
                host = 'https://' + host
            self.base_url = host
        else:
            self.base_url = self.BASE_URLS[0]  # 默认使用开发环境
    
    def _request(self, endpoint, params=None, retry=True):
        """
        发送API请求
        根据和风天气文档和Postman测试验证，统一使用key参数方式传递API KEY
        格式：key=your-api-key
        """
        if params is None:
            params = {}
        
        base_url = self.base_url
        headers = {}
        
        # 统一使用key参数方式（已验证：Postman测试通过）
        params['key'] = self.api_key
        
        url = f"{base_url}/{endpoint}"
        
        try:
            # 发送请求
            response = requests.get(url, params=params, headers=headers, timeout=10)
            
            # 注意：免费版/开发版 API KEY 仅在 devapi.qweather.com 有效，
            # 切换到 api.qweather.com 反而会返回 403。这里不再做自动切换。
            
            response.raise_for_status()
            data = response.json()
            
            # 检查API返回的错误码
            if data.get('code') != '200':
                error_msg = data.get('msg', '未知错误')
                raise Exception(f"API返回错误: {error_msg} (code: {data.get('code')})")
            
            return data
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 403:
                # 403错误通常是认证问题
                error_detail = ""
                try:
                    error_data = e.response.json()
                    error_detail = error_data.get('msg', '')
                except:
                    pass
                # 构建完整的请求URL用于调试
                full_url = f"{url}?key={self.api_key}"
                if params:
                    other_params = {k: v for k, v in params.items() if k != 'key'}
                    if other_params:
                        param_str = '&'.join([f"{k}={v}" for k, v in other_params.items()])
                        full_url = f"{full_url}&{param_str}"
                raise Exception(f"API认证失败(403)，使用key参数方式。完整URL: {full_url}，错误详情: {error_detail}")
            elif e.response.status_code == 404:
                # 构建完整的请求URL用于调试
                full_url = f"{url}?key={self.api_key}"
                if params:
                    other_params = {k: v for k, v in params.items() if k != 'key'}
                    if other_params:
                        param_str = '&'.join([f"{k}={v}" for k, v in other_params.items()])
                        full_url = f"{full_url}&{param_str}"
                raise Exception(f"API端点不存在，请检查API密钥是否有效或端点是否正确。完整URL: {full_url}")
            raise Exception(f"HTTP错误 {e.response.status_code}: {str(e)}")
        except requests.exceptions.RequestException as e:
            raise Exception(f"API请求失败: {str(e)}")
    
    def search_city(self, location):
        """
        搜索城市
        使用GeoAPI v2版本：/geo/v2/city/lookup
        参考文档：https://dev.qweather.com/docs/api/geoapi/city-lookup/
        """
        endpoint = "geo/v2/city/lookup"
        params = {
            'location': location,
            'number': 20,  # 返回结果数量，取值范围1-20，默认10
            'lang': 'zh',  # 多语言设置，中文
        }
        
        try:
            data = self._request(endpoint, params, retry=True)
            
            # 解析城市数据
            if data.get('code') == '200' and data.get('location'):
                cities = []
                for item in data['location']:
                    # 确保必要字段存在
                    if not item.get('id') or not item.get('name'):
                        continue
                    cities.append({
                        'city_name': item.get('name', ''),
                        'city_code': item.get('id', ''),
                        'province': item.get('adm1', ''),  # 一级行政区域
                        'adm2': item.get('adm2', ''),  # 二级行政区域
                        'country': item.get('country', '中国'),
                        'longitude': float(item.get('lon', 0)),
                        'latitude': float(item.get('lat', 0)),
                        'rank': item.get('rank', ''),
                        'type': item.get('type', ''),
                    })
                return cities
            elif data.get('code') != '200':
                # API返回了错误码
                error_msg = data.get('msg', '未知错误')
                raise Exception(f"和风天气API错误: {error_msg} (code: {data.get('code')})")
            return []
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"搜索城市失败: {e}, location: {location}")
            raise
    
    def get_real_time_weather(self, city_code):
        """
        获取实时天气
        使用v7版本API
        参考文档：https://dev.qweather.com/docs/api/weather/weather-now/
        """
        endpoint = "v7/weather/now"
        params = {
            'location': city_code,
            'lang': 'zh',
        }
        data = self._request(endpoint, params)
        
        if data.get('code') == '200' and data.get('now'):
            now = data['now']
            obs_time = now.get('obsTime', '')
            if obs_time:
                try:
                    # 处理时间格式
                    if 'T' in obs_time:
                        if obs_time.endswith('Z'):
                            obs_time = obs_time.replace('Z', '+00:00')
                        data_time = datetime.fromisoformat(obs_time)
                    else:
                        data_time = datetime.strptime(obs_time, '%Y-%m-%d %H:%M')
                except:
                    data_time = timezone.now()
            else:
                data_time = timezone.now()
            
            return {
                'temperature': float(now.get('temp', 0)),
                'humidity': int(now.get('humidity', 0)),
                'wind_speed': float(now.get('windSpeed', 0)),
                'wind_direction': now.get('windDir', ''),
                'pressure': float(now.get('pressure', 0)),
                'weather_condition': now.get('text', ''),
                'visibility': float(now.get('vis', 0)),
                'data_time': data_time,
            }
        return None
    
    def get_forecast_weather(self, city_code, days=7):
        """
        获取天气预报
        使用v7版本API
        参考文档：https://dev.qweather.com/docs/api/weather/weather-forecast-7d/
        """
        endpoint = "v7/weather/7d"
        params = {
            'location': city_code,
            'lang': 'zh',
        }
        data = self._request(endpoint, params)
        
        if data.get('code') == '200' and data.get('daily'):
            forecasts = []
            for item in data['daily']:
                try:
                    forecast_date = datetime.strptime(item['fxDate'], '%Y-%m-%d').date()
                except:
                    continue

                # 兼容API：风速优先使用windSpeedDay，若为0则按风力等级估算
                try:
                    wind_speed = float(item.get('windSpeedDay', 0) or 0)
                except (TypeError, ValueError):
                    wind_speed = 0.0
                if wind_speed <= 0:
                    try:
                        scale = int(item.get('windScaleDay', 0) or 0)
                        # 蒲福风级中位风速估算
                        scale_to_speed = {0: 0.2, 1: 1.0, 2: 2.5, 3: 4.5, 4: 7.0,
                                          5: 9.5, 6: 12.5, 7: 15.5, 8: 19.0, 9: 23.0,
                                          10: 27.0, 11: 31.0, 12: 35.0}
                        wind_speed = scale_to_speed.get(scale, 0.0)
                    except (TypeError, ValueError):
                        pass

                # 湿度：和风7d接口返回 humidity 字段（百分比），若缺失则置为None
                try:
                    humidity = int(item.get('humidity', 0) or 0)
                except (TypeError, ValueError):
                    humidity = 0

                forecasts.append({
                    'forecast_date': forecast_date,
                    'max_temp': float(item.get('tempMax', 0)),
                    'min_temp': float(item.get('tempMin', 0)),
                    'weather_condition': item.get('textDay', ''),
                    'precipitation_prob': int(item.get('pop', 0) or 0),
                    'wind_speed': wind_speed,
                    'wind_direction': item.get('windDirDay', ''),
                    'humidity': humidity,
                })
            return forecasts[:days]
        return []
    
    def get_weather_warnings(self, city_code):
        """
        获取天气预警
        使用v7版本API
        参考文档：https://dev.qweather.com/docs/api/warning/weather-warning/
        """
        endpoint = "v7/warning/now"
        params = {
            'location': city_code,
            'lang': 'zh',
        }
        data = self._request(endpoint, params)
        
        warnings = []
        if data.get('code') == '200' and data.get('warning'):
            for item in data['warning']:
                level_map = {
                    '1': 'blue',
                    '2': 'yellow',
                    '3': 'orange',
                    '4': 'red',
                }
                
                try:
                    pub_time = item.get('pubTime', '')
                    expire_time = item.get('expireTime', '')
                    
                    if pub_time:
                        if 'T' in pub_time:
                            if pub_time.endswith('Z'):
                                pub_time = pub_time.replace('Z', '+00:00')
                            issue_time = datetime.fromisoformat(pub_time)
                        else:
                            issue_time = datetime.strptime(pub_time, '%Y-%m-%d %H:%M')
                    else:
                        issue_time = timezone.now()
                    
                    if expire_time:
                        if 'T' in expire_time:
                            if expire_time.endswith('Z'):
                                expire_time = expire_time.replace('Z', '+00:00')
                            expire_time_dt = datetime.fromisoformat(expire_time)
                        else:
                            expire_time_dt = datetime.strptime(expire_time, '%Y-%m-%d %H:%M')
                    else:
                        expire_time_dt = issue_time + timedelta(days=1)
                    
                    warnings.append({
                        'warning_type': item.get('typeName', ''),
                        'warning_level': level_map.get(item.get('severity', '1'), 'blue'),
                        'warning_content': item.get('text', ''),
                        'issue_time': issue_time,
                        'expire_time': expire_time_dt,
                    })
                except Exception as e:
                    continue
        return warnings
    
    def get_air_quality(self, city_code):
        """
        获取空气质量
        使用v7版本API
        参考文档：https://dev.qweather.com/docs/api/air/air-now/
        """
        endpoint = "v7/air/now"
        params = {
            'location': city_code,
            'lang': 'zh',
        }
        data = self._request(endpoint, params)
        
        if data.get('code') == '200' and data.get('now'):
            now = data['now']
            def _to_int(v):
                try:
                    return int(float(v))
                except (TypeError, ValueError):
                    return 0
            return {
                'aqi': _to_int(now.get('aqi', 0)),
                'level': now.get('level', ''),
                'category': now.get('category', ''),
                'primary': now.get('primary', ''),
                'pm2p5': _to_int(now.get('pm2p5', 0)),
                'pm10': _to_int(now.get('pm10', 0)),
                'no2': _to_int(now.get('no2', 0)),
                'so2': _to_int(now.get('so2', 0)),
                'co': now.get('co', '0'),
                'o3': _to_int(now.get('o3', 0)),
                'pub_time': now.get('pubTime', ''),
            }
        return None
    
    def get_weather_detail(self, city_code):
        """
        获取详细天气信息（包含日出日落等）
        使用v7版本API
        参考文档：
        - https://dev.qweather.com/docs/api/weather/weather-forecast-24h/
        - https://dev.qweather.com/docs/api/astronomy/sun-moon/
        """
        endpoint = "v7/weather/24h"
        params = {
            'location': city_code,
            'lang': 'zh',
        }
        hourly_data = self._request(endpoint, params)
        
        endpoint2 = "v7/astronomy/sun"
        params2 = {
            'location': city_code,
            'date': datetime.now().strftime('%Y%m%d'),
            'lang': 'zh',
        }
        sun_data = self._request(endpoint2, params2)
        
        result = {}
        if hourly_data.get('code') == '200':
            result['hourly'] = hourly_data.get('hourly', [])
        
        if sun_data.get('code') == '200' and sun_data.get('sun'):
            result['sun'] = sun_data['sun']
        
        return result


class AmapService:
    """高德地图API服务"""
    
    BASE_URL = "https://restapi.amap.com/v3"
    
    def __init__(self):
        self.api_key = settings.AMAP_API_KEY
    
    def _request(self, endpoint, params=None):
        """发送API请求"""
        url = f"{self.BASE_URL}/{endpoint}"
        if params is None:
            params = {}
        params['key'] = self.api_key
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"API请求失败: {str(e)}")
    
    def search_place(self, keywords, city=None):
        """搜索地点"""
        endpoint = "place/text"
        params = {
            'keywords': keywords,
            'types': '190000',  # 城市
        }
        if city:
            params['city'] = city
        
        data = self._request(endpoint, params)
        
        places = []
        if data.get('status') == '1' and data.get('pois'):
            for poi in data['pois']:
                location = poi.get('location', '').split(',')
                if len(location) == 2:
                    places.append({
                        'name': poi['name'],
                        'address': poi.get('address', ''),
                        'province': poi.get('pname', ''),
                        'city': poi.get('cityname', ''),
                        'longitude': float(location[0]),
                        'latitude': float(location[1]),
                    })
        return places
    
    def geocode(self, address):
        """地理编码"""
        endpoint = "geocode/geo"
        params = {'address': address}
        data = self._request(endpoint, params)
        
        if data.get('status') == '1' and data.get('geocodes'):
            geocode = data['geocodes'][0]
            location = geocode.get('location', '').split(',')
            if len(location) == 2:
                return {
                    'longitude': float(location[0]),
                    'latitude': float(location[1]),
                    'formatted_address': geocode.get('formatted_address', ''),
                }
        return None
    
    def reverse_geocode(self, longitude, latitude):
        """逆地理编码"""
        endpoint = "geocode/regeo"
        params = {
            'location': f"{longitude},{latitude}",
        }
        data = self._request(endpoint, params)
        
        if data.get('status') == '1' and data.get('regeocode'):
            regeocode = data['regeocode']
            address_component = regeocode.get('addressComponent', {})
            return {
                'formatted_address': regeocode.get('formatted_address', ''),
                'province': address_component.get('province', ''),
                'city': address_component.get('city', ''),
                'district': address_component.get('district', ''),
            }
        return None
    
    def ip_location(self, ip=None):
        """
        IP定位
        参考文档：https://lbs.amap.com/api/webservice/guide/api/ipconfig
        """
        endpoint = "ip"
        params = {}
        if ip:
            params['ip'] = ip
        
        data = self._request(endpoint, params)
        
        if data.get('status') == '1' and data.get('province'):
            return {
                'province': data.get('province', ''),
                'city': data.get('city', ''),
                'adcode': data.get('adcode', ''),
                'rectangle': data.get('rectangle', ''),
            }
        return None
