from django.contrib import admin
from .models import City, WeatherData, Forecast, WeatherWarning


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ('city_name', 'province', 'city_code', 'longitude', 'latitude')
    list_filter = ('province', 'country')
    search_fields = ('city_name', 'city_code', 'province')


@admin.register(WeatherData)
class WeatherDataAdmin(admin.ModelAdmin):
    list_display = ('city', 'data_time', 'temperature', 'weather_condition', 'humidity', 'wind_speed')
    list_filter = ('weather_condition', 'data_time')
    search_fields = ('city__city_name',)
    date_hierarchy = 'data_time'


@admin.register(Forecast)
class ForecastAdmin(admin.ModelAdmin):
    list_display = ('city', 'forecast_date', 'max_temp', 'min_temp', 'weather_condition', 'precipitation_prob')
    list_filter = ('weather_condition', 'forecast_date')
    search_fields = ('city__city_name',)
    date_hierarchy = 'forecast_date'


@admin.register(WeatherWarning)
class WeatherWarningAdmin(admin.ModelAdmin):
    list_display = ('city', 'warning_type', 'warning_level', 'issue_time', 'expire_time', 'is_active')
    list_filter = ('warning_type', 'warning_level', 'is_active', 'issue_time')
    search_fields = ('city__city_name', 'warning_content')
    date_hierarchy = 'issue_time'







