from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, FavoriteCity


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    password_confirm = serializers.CharField(write_only=True, min_length=6)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password_confirm')
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("两次密码输入不一致")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user


class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')
        
        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError('用户名或密码错误')
            if not user.is_active:
                raise serializers.ValidationError('用户账户已被禁用')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('必须提供用户名和密码')
        return attrs


class UserSerializer(serializers.ModelSerializer):
    """前台通用用户序列化器（只读角色字段）"""
    avatar = serializers.ImageField(required=False, allow_null=True)
    
    class Meta:
        model = User
        fields = (
            'id',
            'username',
            'email',
            'avatar',
            'default_city',
            'temperature_unit',
            'warning_notification',
            'create_time',
            # 角色相关字段，前台只读，用于区分管理员/普通用户
            'is_staff',
            'is_superuser',
            'is_active',
        )
        read_only_fields = ('id', 'create_time', 'is_staff', 'is_superuser', 'is_active')
    
    def to_representation(self, instance):
        """自定义序列化输出，确保avatar字段正确处理"""
        representation = super().to_representation(instance)
        # 处理头像URL，返回完整路径
        avatar = representation.get('avatar')
        if avatar:
            # 如果已经是完整URL，直接返回
            if avatar.startswith('http'):
                representation['avatar'] = avatar
            else:
                # 否则拼接 /media/ 前缀
                if not avatar.startswith('/'):
                    avatar = '/' + avatar
                if not avatar.startswith('/media/'):
                    representation['avatar'] = f'/media/{avatar}'
                else:
                    representation['avatar'] = avatar
        else:
            representation['avatar'] = None
        return representation


class AdminUserSerializer(serializers.ModelSerializer):
    """后台管理使用的用户序列化器，允许管理员修改部分状态字段"""
    
    class Meta:
        model = User
        fields = (
            'id',
            'username',
            'email',
            'avatar',
            'default_city',
            'temperature_unit',
            'warning_notification',
            'create_time',
            'is_staff',
            'is_superuser',
            'is_active',
        )
        read_only_fields = ('id', 'create_time', 'is_superuser')
    
    def validate(self, attrs):
        """验证：禁止修改超级管理员的任何字段"""
        instance = self.instance
        if instance and instance.is_superuser:
            raise serializers.ValidationError('超级管理员用户不可编辑')
        return attrs


class UserSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('default_city', 'temperature_unit', 'warning_notification')


class FavoriteCitySerializer(serializers.ModelSerializer):
    class Meta:
        model = FavoriteCity
        fields = ('id', 'city_name', 'city_code', 'province', 'longitude', 'latitude', 'create_time')
        read_only_fields = ('id', 'create_time')


class FavoriteCityCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FavoriteCity
        fields = ('city_name', 'city_code', 'province', 'longitude', 'latitude')


