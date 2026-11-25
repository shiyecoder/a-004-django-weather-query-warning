from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from django.contrib.auth import login, logout
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from .models import User, FavoriteCity
from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserSerializer,
    AdminUserSerializer,
    UserSettingsSerializer,
    FavoriteCitySerializer,
    FavoriteCityCreateSerializer,
)


class AuthViewSet(viewsets.ViewSet):
    """认证视图集"""
    permission_classes = [AllowAny]
    
    @method_decorator(csrf_exempt)
    @action(detail=False, methods=['post'])
    def register(self, request):
        """用户注册"""
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            login(request, user)
            return Response({
                'message': '注册成功',
                'user': UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @method_decorator(csrf_exempt)
    @action(detail=False, methods=['post'])
    def login(self, request):
        """用户登录"""
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"登录请求，数据: {request.data}, Content-Type: {request.content_type}")
        
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            login(request, user)
            logger.info(f"用户 {user.username} 登录成功")
            return Response({
                'message': '登录成功',
                'user': UserSerializer(user).data
            })
        
        logger.warning(f"登录失败，验证错误: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @method_decorator(csrf_exempt)
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def logout(self, request):
        """用户登出"""
        logout(request)
        return Response({'message': '登出成功'})


class UserViewSet(viewsets.ModelViewSet):
    """用户视图集"""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return User.objects.filter(id=self.request.user.id)
    
    def get_object(self):
        return self.request.user
    
    @action(detail=False, methods=['get', 'put'])
    def profile(self, request):
        """获取或更新用户信息"""
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            # 检查用户是否已认证
            if not request.user or not request.user.is_authenticated:
                logger.error(f"Profile请求失败: 用户未认证, user={request.user}")
                return Response(
                    {'error': '用户未认证'}, 
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            if request.method == 'GET':
                try:
                    serializer = self.get_serializer(request.user)
                    return Response(serializer.data)
                except Exception as e:
                    logger.error(f"序列化用户信息失败: {e}, user_id={request.user.id}, user={request.user}")
                    import traceback
                    logger.error(traceback.format_exc())
                    return Response(
                        {'error': f'序列化用户信息失败: {str(e)}'}, 
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR
                    )
            else:
                serializer = self.get_serializer(request.user, data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    return Response(serializer.data)
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Profile接口异常: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return Response(
                {'error': f'服务器错误: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get', 'put'], url_path='settings')
    def user_settings(self, request):
        """获取或更新用户设置"""
        if request.method == 'GET':
            serializer = UserSettingsSerializer(request.user)
            return Response(serializer.data)
        else:
            serializer = UserSettingsSerializer(request.user, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FavoriteCityViewSet(viewsets.ModelViewSet):
    """收藏城市视图集"""
    serializer_class = FavoriteCitySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return FavoriteCity.objects.filter(user=self.request.user).order_by('-create_time')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return FavoriteCityCreateSerializer
        return FavoriteCitySerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class AdminUserViewSet(viewsets.ModelViewSet):
    """
    后台用户管理视图集
    仅管理员可访问，用于在前端后台管理界面中管理用户
    """
    queryset = User.objects.all().order_by('-date_joined')
    serializer_class = AdminUserSerializer
    permission_classes = [IsAdminUser]
    
    def update(self, request, *args, **kwargs):
        """更新用户信息，禁止编辑超级管理员"""
        instance = self.get_object()
        if instance.is_superuser:
            return Response(
                {'error': '超级管理员用户不可编辑'},
                status=status.HTTP_400_BAD_REQUEST
            )
        # 对于 PUT 请求，也允许部分更新（只更新提供的字段）
        # 这样可以避免需要提供所有字段的问题
        partial = kwargs.pop('partial', True)  # 默认为 True，允许部分更新
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    
    def partial_update(self, request, *args, **kwargs):
        """部分更新用户信息，禁止编辑超级管理员"""
        instance = self.get_object()
        if instance.is_superuser:
            return Response(
                {'error': '超级管理员用户不可编辑'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().partial_update(request, *args, **kwargs)

