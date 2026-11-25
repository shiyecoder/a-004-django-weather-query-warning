from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, AllowAny, IsAdminUser
from django.utils import timezone
from datetime import datetime, timedelta
from .models import City, WeatherData, Forecast, WeatherWarning
from .serializers import CitySerializer, WeatherDataSerializer, ForecastSerializer, WeatherWarningSerializer
from .services import HeFengWeatherService, AmapService


def extract_city_fields(city_data):
    """从API返回的城市数据中提取City模型中存在的字段"""
    return {
        'city_name': city_data.get('city_name', ''),
        'city_code': city_data.get('city_code', ''),
        'province': city_data.get('province', ''),
        'country': city_data.get('country', '中国'),
        'longitude': city_data.get('longitude', 0),
        'latitude': city_data.get('latitude', 0),
    }


class CityViewSet(viewsets.ReadOnlyModelViewSet):
    """城市视图集"""
    queryset = City.objects.all()
    serializer_class = CitySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """搜索城市"""
        keyword = request.query_params.get('keyword', '').strip()
        if not keyword:
            return Response({'error': '请输入搜索关键词'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            service = HeFengWeatherService()
            cities = service.search_city(keyword)
            
            if not cities:
                return Response(
                    {'error': '未找到匹配的城市，请尝试其他关键词'}, 
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # 保存或更新城市到数据库
            saved_cities = []
            for city_data in cities:
                try:
                    if not city_data.get('city_code'):
                        continue
                    # 只使用City模型中存在的字段
                    city_fields = {
                        'city_name': city_data.get('city_name', ''),
                        'city_code': city_data.get('city_code', ''),
                        'province': city_data.get('province', ''),
                        'country': city_data.get('country', '中国'),
                        'longitude': city_data.get('longitude', 0),
                        'latitude': city_data.get('latitude', 0),
                    }
                    city, created = City.objects.get_or_create(
                        city_code=city_fields['city_code'],
                        defaults=city_fields
                    )
                    if not created:
                        # 更新城市信息
                        for key, value in city_fields.items():
                            setattr(city, key, value)
                        city.save()
                    saved_cities.append(CitySerializer(city).data)
                except Exception as e:
                    # 如果数据库操作失败，仍然返回API数据
                    import logging
                    logger = logging.getLogger(__name__)
                    logger.warning(f"保存城市失败: {e}, 城市数据: {city_data}")
                    saved_cities.append(city_data)
            
            return Response(saved_cities)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"搜索城市失败: {e}, keyword: {keyword}")
            
            error_msg = str(e)
            # 提供更友好的错误信息
            if '404' in error_msg or '端点不存在' in error_msg:
                error_msg = 'API服务暂时不可用，请检查API密钥配置或稍后重试'
            elif 'API返回错误' in error_msg:
                error_msg = f'和风天气API错误: {error_msg}'
            
            return Response(
                {'error': error_msg}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class WeatherViewSet(viewsets.ViewSet):
    """天气视图集"""
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.weather_service = HeFengWeatherService()
    
    @action(detail=False, methods=['get'])
    def real_time(self, request):
        """获取实时天气"""
        city_code = request.query_params.get('city_code')
        if not city_code:
            return Response({'error': '请提供城市编码'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 尝试从数据库获取城市，如果不存在则尝试从API获取并保存
        try:
            city = City.objects.get(city_code=city_code)
        except City.DoesNotExist:
            # 城市不存在于数据库，尝试从API获取城市信息
            try:
                # 使用城市编码作为location参数查询城市信息
                cities = self.weather_service.search_city(city_code)
                if not cities:
                    # 如果API也找不到，返回错误
                    return Response({'error': '城市不存在'}, status=status.HTTP_404_NOT_FOUND)
                
                # 使用第一个匹配的城市
                city_data = cities[0]
                if city_data.get('city_code') != city_code:
                    # 如果返回的城市编码不匹配，尝试查找匹配的
                    matched_city = next((c for c in cities if c.get('city_code') == city_code), None)
                    if matched_city:
                        city_data = matched_city
                    else:
                        # 使用第一个结果，更新城市编码
                        city_data['city_code'] = city_code
                
                # 只使用City模型中存在的字段
                city_fields = {
                    'city_name': city_data.get('city_name', ''),
                    'city_code': city_data.get('city_code', ''),
                    'province': city_data.get('province', ''),
                    'country': city_data.get('country', '中国'),
                    'longitude': city_data.get('longitude', 0),
                    'latitude': city_data.get('latitude', 0),
                }
                
                # 保存到数据库
                city, created = City.objects.get_or_create(
                    city_code=city_code,
                    defaults=city_fields
                )
                if not created:
                    # 更新城市信息
                    for key, value in city_fields.items():
                        setattr(city, key, value)
                    city.save()
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"从API获取城市信息失败: {e}, city_code: {city_code}")
                return Response({'error': '城市不存在或无法获取城市信息'}, status=status.HTTP_404_NOT_FOUND)
        
        # 从API获取实时天气
        weather_data = self.weather_service.get_real_time_weather(city_code)
        if not weather_data:
            return Response({'error': '获取天气数据失败'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # 保存到数据库（以 city + data_time 为唯一键累积历史记录，便于后续历史查询）
        WeatherData.objects.update_or_create(
            city=city,
            data_time=weather_data['data_time'],
            defaults={k: v for k, v in weather_data.items() if k != 'data_time'},
        )
        
        # 获取空气质量（可选，失败不影响主要数据返回）
        air_quality = None
        try:
            air_quality = self.weather_service.get_air_quality(city_code)
        except Exception as e:
            # 空气质量接口失败不影响实时天气数据返回
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"获取空气质量失败（不影响实时天气数据）: {e}, city_code: {city_code}")

        # 尝试获取当天最高/最低气温（从预报中取，若未缓存则调用API）
        today = timezone.now().date()
        today_forecast = None
        try:
            forecast_obj = Forecast.objects.filter(city=city, forecast_date=today).first()
            if not forecast_obj:
                # 未缓存，调用API取一次并保存
                forecasts_data = self.weather_service.get_forecast_weather(city_code, days=3)
                for fd in forecasts_data:
                    Forecast.objects.update_or_create(
                        city=city,
                        forecast_date=fd['forecast_date'],
                        defaults=fd,
                    )
                forecast_obj = Forecast.objects.filter(city=city, forecast_date=today).first()
            if forecast_obj:
                today_forecast = {
                    'max_temp': float(forecast_obj.max_temp),
                    'min_temp': float(forecast_obj.min_temp),
                }
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"获取当天最高/最低气温失败: {e}, city_code: {city_code}")

        if today_forecast:
            weather_data['max_temp'] = today_forecast['max_temp']
            weather_data['min_temp'] = today_forecast['min_temp']

        result = {
            'city': CitySerializer(city).data,
            'weather': weather_data,
            'air_quality': air_quality,
            'today_forecast': today_forecast,
        }
        
        return Response(result)
    
    @action(detail=False, methods=['get'])
    def forecast(self, request):
        """获取天气预报"""
        city_code = request.query_params.get('city_code')
        days = int(request.query_params.get('days', 7))
        
        if not city_code:
            return Response({'error': '请提供城市编码'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 尝试从数据库获取城市，如果不存在则尝试从API获取并保存
        try:
            city = City.objects.get(city_code=city_code)
        except City.DoesNotExist:
            # 城市不存在于数据库，尝试从API获取城市信息
            try:
                cities = self.weather_service.search_city(city_code)
                if not cities:
                    return Response({'error': '城市不存在'}, status=status.HTTP_404_NOT_FOUND)
                
                city_data = cities[0]
                if city_data.get('city_code') != city_code:
                    matched_city = next((c for c in cities if c.get('city_code') == city_code), None)
                    if matched_city:
                        city_data = matched_city
                    else:
                        city_data['city_code'] = city_code
                
                # 只使用City模型中存在的字段
                city_fields = extract_city_fields(city_data)
                
                city, created = City.objects.get_or_create(
                    city_code=city_code,
                    defaults=city_fields
                )
                if not created:
                    for key, value in city_fields.items():
                        setattr(city, key, value)
                    city.save()
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"从API获取城市信息失败: {e}, city_code: {city_code}")
                return Response({'error': '城市不存在或无法获取城市信息'}, status=status.HTTP_404_NOT_FOUND)
        
        # 从API获取天气预报
        forecasts_data = self.weather_service.get_forecast_weather(city_code, days)
        if not forecasts_data:
            return Response({'error': '获取天气预报失败'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # 保存到数据库
        for forecast_data in forecasts_data:
            Forecast.objects.update_or_create(
                city=city,
                forecast_date=forecast_data['forecast_date'],
                defaults=forecast_data
            )
        
        # 从数据库读取
        forecasts = Forecast.objects.filter(
            city=city,
            forecast_date__gte=timezone.now().date()
        ).order_by('forecast_date')[:days]
        
        return Response({
            'city': CitySerializer(city).data,
            'forecasts': ForecastSerializer(forecasts, many=True).data,
        })
    
    @action(detail=False, methods=['get'])
    def warnings(self, request):
        """获取天气预警"""
        city_code = request.query_params.get('city_code')
        
        if not city_code:
            return Response({'error': '请提供城市编码'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 尝试从数据库获取城市，如果不存在则尝试从API获取并保存
        try:
            city = City.objects.get(city_code=city_code)
        except City.DoesNotExist:
            # 城市不存在于数据库，尝试从API获取城市信息
            try:
                cities = self.weather_service.search_city(city_code)
                if not cities:
                    return Response({'error': '城市不存在'}, status=status.HTTP_404_NOT_FOUND)
                
                city_data = cities[0]
                if city_data.get('city_code') != city_code:
                    matched_city = next((c for c in cities if c.get('city_code') == city_code), None)
                    if matched_city:
                        city_data = matched_city
                    else:
                        city_data['city_code'] = city_code
                
                # 只使用City模型中存在的字段
                city_fields = extract_city_fields(city_data)
                
                city, created = City.objects.get_or_create(
                    city_code=city_code,
                    defaults=city_fields
                )
                if not created:
                    for key, value in city_fields.items():
                        setattr(city, key, value)
                    city.save()
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"从API获取城市信息失败: {e}, city_code: {city_code}")
                return Response({'error': '城市不存在或无法获取城市信息'}, status=status.HTTP_404_NOT_FOUND)
        
        # 从API获取预警
        warnings_data = self.weather_service.get_weather_warnings(city_code)
        
        # 更新数据库中的预警状态
        WeatherWarning.objects.filter(city=city).update(is_active=False)
        
        # 保存新预警
        active_warnings = []
        for warning_data in warnings_data:
            warning, created = WeatherWarning.objects.update_or_create(
                city=city,
                warning_type=warning_data['warning_type'],
                issue_time=warning_data['issue_time'],
                defaults={
                    **warning_data,
                    'is_active': warning_data['expire_time'] > timezone.now(),
                }
            )
            if warning.is_active:
                active_warnings.append(WeatherWarningSerializer(warning).data)
        
        return Response({
            'city': CitySerializer(city).data,
            'warnings': active_warnings,
        })
    
    @action(detail=False, methods=['get'])
    def detail(self, request):
        """获取详细天气信息"""
        city_code = request.query_params.get('city_code')
        
        if not city_code:
            return Response({'error': '请提供城市编码'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 尝试从数据库获取城市，如果不存在则尝试从API获取并保存
        try:
            city = City.objects.get(city_code=city_code)
        except City.DoesNotExist:
            # 城市不存在于数据库，尝试从API获取城市信息
            try:
                cities = self.weather_service.search_city(city_code)
                if not cities:
                    return Response({'error': '城市不存在'}, status=status.HTTP_404_NOT_FOUND)
                
                city_data = cities[0]
                if city_data.get('city_code') != city_code:
                    matched_city = next((c for c in cities if c.get('city_code') == city_code), None)
                    if matched_city:
                        city_data = matched_city
                    else:
                        city_data['city_code'] = city_code
                
                # 只使用City模型中存在的字段
                city_fields = extract_city_fields(city_data)
                
                city, created = City.objects.get_or_create(
                    city_code=city_code,
                    defaults=city_fields
                )
                if not created:
                    for key, value in city_fields.items():
                        setattr(city, key, value)
                    city.save()
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"从API获取城市信息失败: {e}, city_code: {city_code}")
                return Response({'error': '城市不存在或无法获取城市信息'}, status=status.HTTP_404_NOT_FOUND)
        
        # 获取详细天气信息
        detail_data = self.weather_service.get_weather_detail(city_code)
        
        return Response({
            'city': CitySerializer(city).data,
            'detail': detail_data,
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAdminUser])
    def stats(self, request):
        """提供后台仪表盘使用的全局统计信息"""
        data = {
            'city_count': City.objects.count(),
            'weather_data_count': WeatherData.objects.count(),
            'forecast_count': Forecast.objects.count(),
            'active_warning_count': WeatherWarning.objects.filter(is_active=True).count(),
        }
        return Response(data)

    # 用于地图气象色块叠加的预设主要城市（覆盖各省/直辖市）
    GRID_PRESET_CITIES = [
        {'city_code': '101010100', 'city_name': '北京', 'longitude': 116.405285, 'latitude': 39.904989},
        {'city_code': '101030100', 'city_name': '天津', 'longitude': 117.190182, 'latitude': 39.125596},
        {'city_code': '101020100', 'city_name': '上海', 'longitude': 121.472644, 'latitude': 31.231706},
        {'city_code': '101040100', 'city_name': '重庆', 'longitude': 106.504962, 'latitude': 29.533155},
        {'city_code': '101050101', 'city_name': '哈尔滨', 'longitude': 126.642464, 'latitude': 45.756967},
        {'city_code': '101060101', 'city_name': '长春', 'longitude': 125.323544, 'latitude': 43.817071},
        {'city_code': '101070101', 'city_name': '沈阳', 'longitude': 123.429096, 'latitude': 41.796767},
        {'city_code': '101080101', 'city_name': '呼和浩特', 'longitude': 111.670801, 'latitude': 40.818311},
        {'city_code': '101090101', 'city_name': '石家庄', 'longitude': 114.502461, 'latitude': 38.045474},
        {'city_code': '101100101', 'city_name': '太原', 'longitude': 112.549248, 'latitude': 37.857014},
        {'city_code': '101110101', 'city_name': '西安', 'longitude': 108.948024, 'latitude': 34.263161},
        {'city_code': '101120101', 'city_name': '济南', 'longitude': 117.000923, 'latitude': 36.675807},
        {'city_code': '101130101', 'city_name': '乌鲁木齐', 'longitude': 87.617733, 'latitude': 43.792818},
        {'city_code': '101140101', 'city_name': '拉萨', 'longitude': 91.132212, 'latitude': 29.660361},
        {'city_code': '101150101', 'city_name': '西宁', 'longitude': 101.778916, 'latitude': 36.623178},
        {'city_code': '101160101', 'city_name': '兰州', 'longitude': 103.823557, 'latitude': 36.058039},
        {'city_code': '101170101', 'city_name': '银川', 'longitude': 106.278179, 'latitude': 38.46637},
        {'city_code': '101180101', 'city_name': '郑州', 'longitude': 113.665412, 'latitude': 34.757975},
        {'city_code': '101190101', 'city_name': '南京', 'longitude': 118.767413, 'latitude': 32.041544},
        {'city_code': '101200101', 'city_name': '武汉', 'longitude': 114.298572, 'latitude': 30.584355},
        {'city_code': '101210101', 'city_name': '杭州', 'longitude': 120.153576, 'latitude': 30.287459},
        {'city_code': '101220101', 'city_name': '合肥', 'longitude': 117.283042, 'latitude': 31.86119},
        {'city_code': '101230101', 'city_name': '福州', 'longitude': 119.306239, 'latitude': 26.075302},
        {'city_code': '101240101', 'city_name': '南昌', 'longitude': 115.892151, 'latitude': 28.676493},
        {'city_code': '101250101', 'city_name': '长沙', 'longitude': 112.982279, 'latitude': 28.19409},
        {'city_code': '101260101', 'city_name': '贵阳', 'longitude': 106.713478, 'latitude': 26.578343},
        {'city_code': '101270101', 'city_name': '成都', 'longitude': 104.065735, 'latitude': 30.659462},
        {'city_code': '101280101', 'city_name': '广州', 'longitude': 113.280637, 'latitude': 23.125178},
        {'city_code': '101280601', 'city_name': '深圳', 'longitude': 114.085947, 'latitude': 22.547},
        {'city_code': '101290101', 'city_name': '昆明', 'longitude': 102.712251, 'latitude': 25.040609},
        {'city_code': '101300101', 'city_name': '南宁', 'longitude': 108.320004, 'latitude': 22.82402},
        {'city_code': '101310101', 'city_name': '海口', 'longitude': 110.33119, 'latitude': 20.031971},
        {'city_code': '101320101', 'city_name': '香港', 'longitude': 114.173355, 'latitude': 22.320048},
        {'city_code': '101330101', 'city_name': '澳门', 'longitude': 113.54909, 'latitude': 22.198951},
        {'city_code': '101340101', 'city_name': '台北', 'longitude': 121.565418, 'latitude': 25.032969},
        # —— 加密站点：地级市，用于插值更平滑 ——
        {'city_code': '101010300', 'city_name': '密云', 'longitude': 116.843352, 'latitude': 40.376834},
        {'city_code': '101050201', 'city_name': '齐齐哈尔', 'longitude': 123.95792, 'latitude': 47.342081},
        {'city_code': '101050301', 'city_name': '牡丹江', 'longitude': 129.633168, 'latitude': 44.551653},
        {'city_code': '101060301', 'city_name': '延吉', 'longitude': 129.513228, 'latitude': 42.904823},
        {'city_code': '101070201', 'city_name': '大连', 'longitude': 121.618622, 'latitude': 38.91459},
        {'city_code': '101070301', 'city_name': '鞍山', 'longitude': 122.995632, 'latitude': 41.110626},
        {'city_code': '101080601', 'city_name': '通辽', 'longitude': 122.263119, 'latitude': 43.617429},
        {'city_code': '101081000', 'city_name': '赤峰', 'longitude': 118.956806, 'latitude': 42.275317},
        {'city_code': '101090201', 'city_name': '保定', 'longitude': 115.482331, 'latitude': 38.867657},
        {'city_code': '101090501', 'city_name': '邯郸', 'longitude': 114.490686, 'latitude': 36.612273},
        {'city_code': '101100201', 'city_name': '大同', 'longitude': 113.300129, 'latitude': 40.076763},
        {'city_code': '101110200', 'city_name': '延安', 'longitude': 109.49081, 'latitude': 36.596537},
        {'city_code': '101110701', 'city_name': '汉中', 'longitude': 107.028621, 'latitude': 33.077668},
        {'city_code': '101120201', 'city_name': '青岛', 'longitude': 120.355173, 'latitude': 36.082982},
        {'city_code': '101120501', 'city_name': '烟台', 'longitude': 121.391382, 'latitude': 37.539297},
        {'city_code': '101130301', 'city_name': '喀什', 'longitude': 75.989138, 'latitude': 39.467664},
        {'city_code': '101131701', 'city_name': '阿克苏', 'longitude': 80.265068, 'latitude': 41.170712},
        {'city_code': '101130801', 'city_name': '吐鲁番', 'longitude': 89.184078, 'latitude': 42.947613},
        {'city_code': '101160201', 'city_name': '酒泉', 'longitude': 98.510795, 'latitude': 39.744023},
        {'city_code': '101180601', 'city_name': '洛阳', 'longitude': 112.453175, 'latitude': 34.620202},
        {'city_code': '101181101', 'city_name': '南阳', 'longitude': 112.540918, 'latitude': 32.999082},
        {'city_code': '101190401', 'city_name': '苏州', 'longitude': 120.619585, 'latitude': 31.299379},
        {'city_code': '101190801', 'city_name': '徐州', 'longitude': 117.184811, 'latitude': 34.261792},
        {'city_code': '101200401', 'city_name': '宜昌', 'longitude': 111.290843, 'latitude': 30.702636},
        {'city_code': '101210401', 'city_name': '宁波', 'longitude': 121.549792, 'latitude': 29.868388},
        {'city_code': '101210701', 'city_name': '温州', 'longitude': 120.672111, 'latitude': 28.000575},
        {'city_code': '101230201', 'city_name': '厦门', 'longitude': 118.11022, 'latitude': 24.490474},
        {'city_code': '101240601', 'city_name': '赣州', 'longitude': 114.940278, 'latitude': 25.85097},
        {'city_code': '101250601', 'city_name': '怀化', 'longitude': 109.97824, 'latitude': 27.550082},
        {'city_code': '101260201', 'city_name': '遵义', 'longitude': 106.937265, 'latitude': 27.706626},
        {'city_code': '101271401', 'city_name': '西昌', 'longitude': 102.258746, 'latitude': 27.886762},
        {'city_code': '101280701', 'city_name': '湛江', 'longitude': 110.359377, 'latitude': 21.270708},
        {'city_code': '101290501', 'city_name': '大理', 'longitude': 100.240037, 'latitude': 25.592765},
        {'city_code': '101290701', 'city_name': '丽江', 'longitude': 100.233026, 'latitude': 26.872108},
        {'city_code': '101300501', 'city_name': '桂林', 'longitude': 110.299121, 'latitude': 25.274215},
        {'city_code': '101310201', 'city_name': '三亚', 'longitude': 109.508268, 'latitude': 18.247872},
    ]

    # 简单进程内缓存，避免短时间内重复打和风API
    _grid_cache = {'time': None, 'data': None}

    @action(detail=False, methods=['get'])
    def grid_overlay(self, request):
        """
        批量获取主要城市的当前温度与今日降水，用于地图色块叠加图层。
        返回: [{city_code, city_name, longitude, latitude, temperature, precip, weather_text}]
        """
        from concurrent.futures import ThreadPoolExecutor
        import logging
        logger = logging.getLogger(__name__)

        # 5 分钟内复用缓存
        cache = WeatherViewSet._grid_cache
        now_ts = timezone.now()
        if cache['data'] and cache['time'] and (now_ts - cache['time']).total_seconds() < 300:
            return Response(cache['data'])

        service = self.weather_service

        def fetch(city):
            try:
                now_data = service._request('v7/weather/now', {'location': city['city_code'], 'lang': 'zh'})
                daily_data = service._request('v7/weather/7d', {'location': city['city_code'], 'lang': 'zh'})
                now = (now_data or {}).get('now') or {}
                daily_list = (daily_data or {}).get('daily') or []
                today = daily_list[0] if daily_list else {}

                def _to_float(v, default=0.0):
                    try:
                        return float(v)
                    except (TypeError, ValueError):
                        return default

                # 当日降水量(mm)：取白天 + 夜间累计
                precip_day = _to_float(today.get('precip', 0))
                # 部分接口返回 precipDay/precipNight，做一下兼容
                if 'precipDay' in today or 'precipNight' in today:
                    precip_day = _to_float(today.get('precipDay', 0)) + _to_float(today.get('precipNight', 0))

                return {
                    **city,
                    'temperature': _to_float(now.get('temp', 0)),
                    'precip': precip_day,
                    'weather_text': now.get('text', ''),
                }
            except Exception as e:
                logger.warning(f"grid_overlay fetch failed for {city.get('city_name')}: {e}")
                return None

        with ThreadPoolExecutor(max_workers=10) as pool:
            results = list(pool.map(fetch, self.GRID_PRESET_CITIES))

        results = [r for r in results if r is not None]
        WeatherViewSet._grid_cache = {'time': now_ts, 'data': results}
        return Response(results)
    
    @action(detail=False, methods=['get'])
    def history(self, request):
        """获取历史天气数据"""
        city_code = request.query_params.get('city_code')
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if not city_code:
            return Response({'error': '请提供城市编码'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 尝试从数据库获取城市，如果不存在则尝试从API获取并保存
        try:
            city = City.objects.get(city_code=city_code)
        except City.DoesNotExist:
            # 城市不存在于数据库，尝试从API获取城市信息
            try:
                cities = self.weather_service.search_city(city_code)
                if not cities:
                    return Response({'error': '城市不存在'}, status=status.HTTP_404_NOT_FOUND)
                
                city_data = cities[0]
                if city_data.get('city_code') != city_code:
                    matched_city = next((c for c in cities if c.get('city_code') == city_code), None)
                    if matched_city:
                        city_data = matched_city
                    else:
                        city_data['city_code'] = city_code
                
                # 只使用City模型中存在的字段
                city_fields = extract_city_fields(city_data)
                
                city, created = City.objects.get_or_create(
                    city_code=city_code,
                    defaults=city_fields
                )
                if not created:
                    for key, value in city_fields.items():
                        setattr(city, key, value)
                    city.save()
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"从API获取城市信息失败: {e}, city_code: {city_code}")
                return Response({'error': '城市不存在或无法获取城市信息'}, status=status.HTTP_404_NOT_FOUND)
        
        queryset = WeatherData.objects.filter(city=city)
        
        if start_date:
            try:
                start_dt = datetime.strptime(start_date, '%Y-%m-%d')
                queryset = queryset.filter(data_time__gte=start_dt)
            except ValueError:
                pass
        
        if end_date:
            try:
                end_dt = datetime.strptime(end_date, '%Y-%m-%d')
                end_dt = end_dt + timedelta(days=1)
                queryset = queryset.filter(data_time__lt=end_dt)
            except ValueError:
                pass
        
        queryset = queryset.order_by('-data_time')
        
        serializer = WeatherDataSerializer(queryset, many=True)
        return Response(serializer.data)


class AmapViewSet(viewsets.ViewSet):
    """高德地图视图集"""
    permission_classes = [AllowAny]  # IP定位需要允许未认证用户访问
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.amap_service = AmapService()
    
    @action(detail=False, methods=['get'])
    def search_place(self, request):
        """搜索地点"""
        keywords = request.query_params.get('keywords', '')
        city = request.query_params.get('city')
        
        if not keywords:
            return Response({'error': '请输入搜索关键词'}, status=status.HTTP_400_BAD_REQUEST)
        
        places = self.amap_service.search_place(keywords, city)
        return Response(places)
    
    @action(detail=False, methods=['get'])
    def geocode(self, request):
        """地理编码"""
        address = request.query_params.get('address', '')
        
        if not address:
            return Response({'error': '请输入地址'}, status=status.HTTP_400_BAD_REQUEST)
        
        result = self.amap_service.geocode(address)
        if result:
            return Response(result)
        return Response({'error': '地理编码失败'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['get'])
    def reverse_geocode(self, request):
        """逆地理编码"""
        longitude = request.query_params.get('longitude')
        latitude = request.query_params.get('latitude')
        
        if not longitude or not latitude:
            return Response({'error': '请提供经纬度'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            longitude = float(longitude)
            latitude = float(latitude)
        except ValueError:
            return Response({'error': '经纬度格式错误'}, status=status.HTTP_400_BAD_REQUEST)
        
        result = self.amap_service.reverse_geocode(longitude, latitude)
        if result:
            return Response(result)
        return Response({'error': '逆地理编码失败'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['get'])
    def get_ip(self, request):
        """获取客户端公网IP地址"""
        import requests
        
        try:
            # 使用httpbin.org获取公网IP地址
            response = requests.get("http://httpbin.org/ip", timeout=5)
            response.raise_for_status()
            data = response.json()
            public_ip = data.get('origin', '').split(',')[0].strip()
            
            # 同时获取客户端IP（用于对比）
            def get_client_ip(request):
                """获取客户端IP地址"""
                x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
                if x_forwarded_for:
                    ip = x_forwarded_for.split(',')[0].strip()
                else:
                    ip = request.META.get('REMOTE_ADDR', '')
                return ip
            
            client_ip = get_client_ip(request)
            
            # 判断是否为公网IP
            is_public = not (
                public_ip.startswith('127.') or 
                public_ip.startswith('192.168.') or 
                public_ip.startswith('10.') or 
                public_ip.startswith('172.16.') or
                public_ip == 'localhost' or
                public_ip == '::1' or
                not public_ip
            )
            
            return Response({
                'ip': public_ip,
                'client_ip': client_ip,  # 客户端IP（可能是内网IP）
                'is_public': is_public,
                'source': 'httpbin.org'
            })
        except requests.exceptions.RequestException as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"获取公网IP失败: {e}")
            
            # 如果第三方API失败，回退到获取客户端IP
            def get_client_ip(request):
                x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
                if x_forwarded_for:
                    ip = x_forwarded_for.split(',')[0].strip()
                else:
                    ip = request.META.get('REMOTE_ADDR', '')
                return ip
            
            client_ip = get_client_ip(request)
            is_public = not (
                client_ip.startswith('127.') or 
                client_ip.startswith('192.168.') or 
                client_ip.startswith('10.') or 
                client_ip.startswith('172.16.') or
                client_ip == 'localhost' or
                client_ip == '::1'
            )
            
            return Response({
                'ip': client_ip,
                'client_ip': client_ip,
                'is_public': is_public,
                'source': 'request_header',
                'note': '第三方API获取失败，使用请求头IP'
            }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def ip_location(self, request):
        """IP定位，获取当前城市"""
        ip = request.query_params.get('ip')

        # 默认回退城市（北京），避免错误定位到大凉山等偏远地区
        DEFAULT_FALLBACK = {
            'province': '北京市',
            'city': '北京市',
            'city_info': {
                'city_name': '北京',
                'city_code': '101010100',
                'province': '北京市',
                'country': '中国',
                'longitude': 116.405285,
                'latitude': 39.904989,
            },
            'fallback': True,
        }

        # 如果传入的 IP 为内网/本地 IP，直接返回默认城市，不请求高德接口
        if not ip or ip.startswith(('127.', '192.168.', '10.', '172.16.', '172.17.',
                                    '172.18.', '172.19.', '172.2', '172.30.', '172.31.')) \
                or ip in ('localhost', '::1'):
            return Response(DEFAULT_FALLBACK)

        try:
            result = self.amap_service.ip_location(ip)
        except Exception as e:
            import logging
            logging.getLogger(__name__).warning(f"IP定位异常，使用默认城市: {e}")
            return Response(DEFAULT_FALLBACK)

        # 高德接口在无法定位时也会返回 status=1 但字段为空或为列表，避免被错误归类到偏远区域
        if not result or not result.get('province') or not result.get('city'):
            return Response(DEFAULT_FALLBACK)
        if isinstance(result.get('city'), list) or isinstance(result.get('province'), list):
            return Response(DEFAULT_FALLBACK)

        # 尝试根据城市名称搜索城市编码
        city_name = result.get('city', '').replace('市', '').replace('县', '').replace('区', '')
        if city_name:
            try:
                weather_service = HeFengWeatherService()
                cities = weather_service.search_city(city_name)
                if cities and len(cities) > 0:
                    # 优先匹配省份相同的城市
                    matched_city = next(
                        (c for c in cities if result.get('province', '') in c.get('province', '')),
                        cities[0]
                    )
                    result['city_info'] = matched_city
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"根据IP定位结果搜索城市失败: {e}")

        # 如果未能匹配到城市编码，同样使用默认城市，避免前端被误导
        if not result.get('city_info') or not result['city_info'].get('city_code'):
            return Response(DEFAULT_FALLBACK)

        return Response(result)
