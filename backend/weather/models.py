from django.db import models
from django.utils import timezone
from users.models import User


class City(models.Model):
    """城市模型"""
    city_name = models.CharField(max_length=100, verbose_name='城市名称')
    city_code = models.CharField(max_length=50, unique=True, verbose_name='城市编码')
    province = models.CharField(max_length=100, verbose_name='省份')
    country = models.CharField(max_length=100, default='中国', verbose_name='国家')
    longitude = models.DecimalField(max_digits=10, decimal_places=6, verbose_name='经度')
    latitude = models.DecimalField(max_digits=10, decimal_places=6, verbose_name='纬度')
    
    class Meta:
        verbose_name = '城市'
        verbose_name_plural = '城市'
        db_table = 'cities'
    
    def __str__(self):
        return f"{self.city_name} ({self.province})"


class WeatherData(models.Model):
    """天气数据模型"""
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='weather_data', verbose_name='城市')
    data_time = models.DateTimeField(verbose_name='数据时间')
    temperature = models.DecimalField(max_digits=5, decimal_places=2, verbose_name='温度（℃）')
    humidity = models.IntegerField(verbose_name='湿度（%）')
    wind_speed = models.DecimalField(max_digits=5, decimal_places=2, verbose_name='风速（m/s）')
    wind_direction = models.CharField(max_length=50, verbose_name='风向')
    pressure = models.DecimalField(max_digits=7, decimal_places=2, verbose_name='气压（hPa）')
    weather_condition = models.CharField(max_length=100, verbose_name='天气状况')
    visibility = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True, verbose_name='能见度（km）')
    update_time = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '天气数据'
        verbose_name_plural = '天气数据'
        db_table = 'weather_data'
        indexes = [
            models.Index(fields=['city', 'data_time']),
        ]


class Forecast(models.Model):
    """天气预报模型"""
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='forecasts', verbose_name='城市')
    forecast_date = models.DateField(verbose_name='预报日期')
    max_temp = models.DecimalField(max_digits=5, decimal_places=2, verbose_name='最高温度（℃）')
    min_temp = models.DecimalField(max_digits=5, decimal_places=2, verbose_name='最低温度（℃）')
    weather_condition = models.CharField(max_length=100, verbose_name='天气状况')
    precipitation_prob = models.IntegerField(default=0, verbose_name='降水概率（%）')
    wind_speed = models.DecimalField(max_digits=5, decimal_places=2, verbose_name='风速（m/s）')
    wind_direction = models.CharField(max_length=50, verbose_name='风向')
    humidity = models.IntegerField(default=0, verbose_name='相对湿度（%）')
    update_time = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '天气预报'
        verbose_name_plural = '天气预报'
        db_table = 'forecasts'
        unique_together = ['city', 'forecast_date']
        indexes = [
            models.Index(fields=['city', 'forecast_date']),
        ]


class WeatherWarning(models.Model):
    """天气预警模型"""
    WARNING_LEVELS = [
        ('red', '红色'),
        ('orange', '橙色'),
        ('yellow', '黄色'),
        ('blue', '蓝色'),
    ]
    
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='warnings', verbose_name='城市')
    warning_type = models.CharField(max_length=50, verbose_name='预警类型')
    warning_level = models.CharField(max_length=20, choices=WARNING_LEVELS, verbose_name='预警级别')
    warning_content = models.TextField(verbose_name='预警内容')
    issue_time = models.DateTimeField(verbose_name='发布时间')
    expire_time = models.DateTimeField(verbose_name='失效时间')
    is_active = models.BooleanField(default=True, verbose_name='是否有效')
    
    class Meta:
        verbose_name = '天气预警'
        verbose_name_plural = '天气预警'
        db_table = 'warnings'
        indexes = [
            models.Index(fields=['city', 'is_active', 'expire_time']),
        ]







