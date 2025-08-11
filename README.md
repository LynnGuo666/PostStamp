# 明信片管理系统

一个用于管理明信片、邮票库存和投递状态的后端系统。

## 功能特性

- 📮 **明信片管理**: 创建、更新、删除明信片，管理库存
- 🏷️ **邮票管理**: 邮票信息管理和库存控制
- 📍 **地址收集**: 收集和管理投递地址信息
- 📦 **投递管理**: 管理明信片状态，支持六位代码收货确认
- 📊 **统计功能**: 查看投递统计信息和成功率

## 技术栈

- **FastAPI**: 现代、高性能的Web框架
- **SQLAlchemy**: 强大的ORM
- **Pydantic**: 数据验证和序列化
- **SQLite/PostgreSQL**: 数据库支持

## 安装和运行

1. 安装依赖:
```bash
pip install -r requirements.txt
```

2. 配置环境变量:
复制 `.env` 文件并根据需要修改配置。

3. 运行服务器:
```bash
python main.py
```
或使用uvicorn:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## API文档

启动服务器后，访问以下地址查看API文档：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API端点

### 明信片管理 (`/api/v1/postcards`)
- `POST /` - 创建明信片
- `GET /` - 获取明信片列表
- `GET /{id}` - 获取特定明信片
- `PUT /{id}` - 更新明信片
- `DELETE /{id}` - 删除明信片
- `POST /{id}/stock` - 更新库存
- `GET /{id}/stock` - 查询库存

### 邮票管理 (`/api/v1/stamps`)
- `POST /` - 创建邮票
- `GET /` - 获取邮票列表
- `GET /{id}` - 获取特定邮票
- `PUT /{id}` - 更新邮票
- `DELETE /{id}` - 删除邮票
- `POST /{id}/stock` - 更新库存
- `GET /{id}/stock` - 查询库存

### 地址管理 (`/api/v1/addresses`)
- `POST /` - 添加地址
- `GET /` - 获取地址列表
- `GET /{id}` - 获取特定地址
- `PUT /{id}` - 更新地址
- `DELETE /{id}` - 删除地址
- `POST /{id}/activate` - 启用地址
- `POST /{id}/deactivate` - 停用地址

### 投递管理 (`/api/v1/delivery`)
- `POST /` - 创建投递项目
- `GET /` - 获取投递列表
- `GET /{id}` - 获取特定投递项目
- `PUT /{id}` - 更新投递项目
- `POST /{id}/send` - 标记为已发送
- `POST /confirm/{tracking_code}` - 六位代码收货确认
- `GET /track/{tracking_code}` - 追踪投递状态
- `GET /statistics/summary` - 获取统计信息

## 数据库模型

### Postcard (明信片)
- id, title, description, image_url
- price, stock_quantity, category
- created_at, updated_at

### Stamp (邮票)
- id, name, denomination, country
- issue_year, description, image_url
- stock_quantity, created_at, updated_at

### Address (地址)
- id, recipient_name, street_address
- city, state_province, postal_code, country
- phone, email, notes, is_active
- created_at, updated_at

### DeliveryItem (投递项目)
- id, tracking_code, postcard_id, stamp_id, address_id
- status, message, sender_name
- sent_date, delivered_date, notes
- created_at, updated_at

## 状态说明

投递状态包括：
- `pending`: 待发送
- `sent`: 已发送
- `delivered`: 已送达
- `lost`: 丢失

## 六位代码系统

每个投递项目会自动生成一个6位的追踪代码，收件人可以通过这个代码确认收货。