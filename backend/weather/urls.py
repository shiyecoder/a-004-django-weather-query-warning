from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CityViewSet, WeatherViewSet, AmapViewSet

router = DefaultRouter()
router.register(r'cities', CityViewSet, basename='cities')
# 注意：amap 必须在空路径之前注册，否则会被空路径匹配拦截
router.register(r'amap', AmapViewSet, basename='amap')
# 注意：WeatherViewSet 直接注册为根路径，因为主URL已经包含了 /api/weather/
# 这样 real_time action 的路径就是 /api/weather/real_time/ 而不是 /api/weather/weather/real_time/
router.register(r'', WeatherViewSet, basename='weather')

urlpatterns = [
    path('', include(router.urls)),
]

