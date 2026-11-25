# 和风天气API认证配置指南

根据和风天气官方文档：https://dev.qweather.com/docs/configuration/authentication/

## 认证方式

和风天气支持两种认证方式：

### 1. API KEY（推荐用于开发）

API KEY是最简单的认证方式，支持两种使用方式：

#### 方式一：请求标头（推荐）
```
X-QW-Api-Key: your-api-key
```

#### 方式二：请求参数
```
key=your-api-key
```

### 2. JWT Token（推荐用于生产）

JWT Token提供更高的安全性，需要：
1. 生成Ed25519密钥对
2. 上传公钥到和风天气控制台
3. 使用私钥签名生成JWT Token

## 当前配置

系统当前使用 **API KEY** 认证方式：

- **GeoAPI v2** (`/geo/v2/city/lookup`): 使用请求标头 `X-QW-Api-Key`
- **WeatherAPI v7** (`/v7/*`): 使用请求参数 `key`

## 获取API KEY

1. 登录和风天气控制台：https://dev.qweather.com/
2. 进入"项目管理"
3. 选择项目或创建新项目
4. 点击"创建凭据"
5. 选择"API KEY"认证方式
6. 输入凭据名称
7. 复制生成的API KEY

## 配置API KEY

在 `backend/.env` 文件中配置：

```env
HEFENG_API_KEY=your-api-key-here
```

或在 `backend/weather_system/settings.py` 中直接设置：

```python
HEFENG_API_KEY = 'your-api-key-here'
```

## 兼容性

根据和风天气文档：

| API版本 | JWT | API KEY |
|---------|-----|---------|
| API v7 | ✅ | ✅ |
| GeoAPI v2 | ✅ | ✅ |
| GeoAPI v3 | ✅ | ✅ |

## 常见问题

### Q: 403错误怎么办？

A: 检查以下几点：
1. API KEY是否正确
2. API KEY是否有权限访问对应的API
3. 是否在控制台正确配置了凭据
4. 检查API KEY是否过期或被禁用

### Q: 如何切换到JWT认证？

A: 
1. 生成Ed25519密钥对
2. 上传公钥到控制台
3. 使用私钥生成JWT Token
4. 修改代码使用Bearer token认证

### Q: API KEY和JWT有什么区别？

A:
- **API KEY**: 简单易用，适合开发和测试
- **JWT**: 更安全，适合生产环境，需要密钥管理

## 参考文档

- 身份认证文档：https://dev.qweather.com/docs/configuration/authentication/
- GeoAPI文档：https://dev.qweather.com/docs/api/geoapi/







