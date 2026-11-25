"""
自定义中间件，用于处理API请求的CSRF豁免
"""
from django.utils.deprecation import MiddlewareMixin


class DisableCSRFForAPI(MiddlewareMixin):
    """
    为API请求禁用CSRF检查
    仅用于开发环境
    """
    def process_request(self, request):
        # 如果请求路径以/api/开头，设置csrf_exempt标志
        if request.path.startswith('/api/'):
            setattr(request, '_dont_enforce_csrf_checks', True)
        return None







