from rest_framework import serializers
from .models import City, WeatherData, Forecast, WeatherWarning


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ('id', 'city_name', 'city_code', 'province', 'country', 'longitude', 'latitude')


class WeatherDataSerializer(serializers.ModelSerializer):
    city_name = serializers.CharField(source='city.city_name', read_only=True)
    
    class Meta:
        model = WeatherData
        fields = ('id', 'city', 'city_name', 'data_time', 'temperature', 'humidity',
                  'wind_speed', 'wind_direction', 'pressure', 'weather_condition', 'visibility', 'update_time')


class ForecastSerializer(serializers.ModelSerializer):
    city_name = serializers.CharField(source='city.city_name', read_only=True)
    
    class Meta:
        model = Forecast
        fields = ('id', 'city', 'city_name', 'forecast_date', 'max_temp', 'min_temp',
                  'weather_condition', 'precipitation_prob', 'wind_speed', 'wind_direction', 'humidity', 'update_time')


class WeatherWarningSerializer(serializers.ModelSerializer):
    city_name = serializers.CharField(source='city.city_name', read_only=True)
    
    class Meta:
        model = WeatherWarning
        fields = ('id', 'city', 'city_name', 'warning_type', 'warning_level',
                  'warning_content', 'issue_time', 'expire_time', 'is_active')







