from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, FavoriteCity


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'default_city', 'temperature_unit', 'create_time')
    list_filter = ('temperature_unit', 'warning_notification', 'create_time')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('额外信息', {'fields': ('avatar', 'default_city', 'temperature_unit', 'warning_notification')}),
    )


@admin.register(FavoriteCity)
class FavoriteCityAdmin(admin.ModelAdmin):
    list_display = ('user', 'city_name', 'province', 'create_time')
    list_filter = ('province', 'create_time')
    search_fields = ('city_name', 'user__username')







