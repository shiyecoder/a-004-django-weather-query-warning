from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    """用户模型"""
    email = models.EmailField(unique=True, verbose_name='邮箱')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, verbose_name='头像')
    default_city = models.CharField(max_length=100, null=True, blank=True, verbose_name='默认城市')
    temperature_unit = models.CharField(max_length=10, default='C', choices=[('C', '摄氏度'), ('F', '华氏度')], verbose_name='温度单位')
    warning_notification = models.BooleanField(default=True, verbose_name='接收预警通知')
    create_time = models.DateTimeField(default=timezone.now, verbose_name='创建时间')
    
    class Meta:
        verbose_name = '用户'
        verbose_name_plural = '用户'
        db_table = 'users'


class FavoriteCity(models.Model):
    """收藏城市"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorite_cities', verbose_name='用户')
    city_name = models.CharField(max_length=100, verbose_name='城市名称')
    city_code = models.CharField(max_length=50, verbose_name='城市编码')
    province = models.CharField(max_length=100, null=True, blank=True, verbose_name='省份')
    longitude = models.DecimalField(max_digits=10, decimal_places=6, verbose_name='经度')
    latitude = models.DecimalField(max_digits=10, decimal_places=6, verbose_name='纬度')
    create_time = models.DateTimeField(default=timezone.now, verbose_name='收藏时间')
    
    class Meta:
        verbose_name = '收藏城市'
        verbose_name_plural = '收藏城市'
        db_table = 'favorite_cities'
        unique_together = ['user', 'city_code']







