from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum

# 枚举
class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"

class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"  
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

# 用户模式
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=100, description="用户名")
    email: EmailStr = Field(..., description="邮箱")

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="密码")

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=100)
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None

class User(UserBase):
    id: int
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")

class Token(BaseModel):
    access_token: str
    token_type: str
    user: User

# 订单相关模式
class OrderItemCreate(BaseModel):
    postcard_id: int = Field(..., description="明信片ID")
    quantity: int = Field(1, ge=1, description="数量")

class OrderItem(BaseModel):
    id: int
    postcard_id: int
    quantity: int
    postcard: Optional['Postcard'] = None
    
    class Config:
        from_attributes = True

class OrderCreate(BaseModel):
    address_id: int = Field(..., description="收货地址ID")
    order_items: List[OrderItemCreate] = Field(..., min_items=1, description="订单项目")
    need_registration: bool = Field(False, description="是否需要挂号服务")
    notes: Optional[str] = Field(None, description="备注")

class OrderUpdate(BaseModel):
    status: Optional[OrderStatus] = None
    need_registration: Optional[bool] = None
    notes: Optional[str] = None

class Order(BaseModel):
    id: int
    user_id: int
    total_items: int
    need_registration: bool
    status: str
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime
    order_items: List[OrderItem] = []
    user: Optional[User] = None
    
    class Config:
        from_attributes = True

# 投递项目模式
class DeliveryItemBase(BaseModel):
    postcard_id: Optional[int] = Field(None, description="明信片ID")
    stamp_id: Optional[int] = Field(None, description="邮票ID")
    address_id: int = Field(..., description="地址ID")
    message: Optional[str] = Field(None, description="留言")
    sender_name: Optional[str] = Field(None, description="发送人姓名")
    notes: Optional[str] = Field(None, description="备注")

class DeliveryItemCreate(DeliveryItemBase):
    pass

class DeliveryItemUpdate(BaseModel):
    postcard_id: Optional[int] = None
    stamp_id: Optional[int] = None
    address_id: Optional[int] = None
    status: Optional[str] = Field(None, description="状态")
    message: Optional[str] = None
    sender_name: Optional[str] = None
    notes: Optional[str] = None

class DeliveryItem(DeliveryItemBase):
    id: int
    tracking_code: str
    delivery_confirmation_code: Optional[str]
    status: str
    sent_date: Optional[datetime]
    delivered_date: Optional[datetime]
    confirmed_date: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# 收货确认相关
class DeliveryConfirmation(BaseModel):
    delivery_confirmation_code: str = Field(..., description="收货确认码")

class DeliveryConfirmationResponse(BaseModel):
    message: str
    delivery_item_id: int
    confirmed_date: datetime
    status: str

# 基础模式
class PostcardBase(BaseModel):
    title: str = Field(..., description="明信片标题")
    description: Optional[str] = Field(None, description="明信片描述")
    image_url: Optional[str] = Field(None, description="图片URL")
    stock_quantity: int = Field(0, ge=0, description="库存数量")
    category: Optional[str] = Field(None, description="分类")

class PostcardCreate(PostcardBase):
    pass

class PostcardUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    stock_quantity: Optional[int] = Field(None, ge=0)
    category: Optional[str] = None

class Postcard(PostcardBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# 邮票模式
class StampBase(BaseModel):
    name: str = Field(..., description="邮票名称")
    denomination: float = Field(..., gt=0, description="面值")
    country: Optional[str] = Field(None, description="发行国家")
    issue_year: Optional[int] = Field(None, description="发行年份")
    description: Optional[str] = Field(None, description="描述")
    image_url: Optional[str] = Field(None, description="图片URL")
    stock_quantity: int = Field(0, ge=0, description="库存数量")

class StampCreate(StampBase):
    pass

class StampUpdate(BaseModel):
    name: Optional[str] = None
    denomination: Optional[float] = Field(None, gt=0)
    country: Optional[str] = None
    issue_year: Optional[int] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    stock_quantity: Optional[int] = Field(None, ge=0)

class Stamp(StampBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# 地址模式
class AddressBase(BaseModel):
    recipient_name: str = Field(..., description="收件人姓名")
    street_address: str = Field(..., description="街道地址")
    city: str = Field(..., description="城市")
    state_province: Optional[str] = Field(None, description="省/州")
    postal_code: str = Field(..., description="邮政编码")
    country: str = Field(..., description="国家")
    phone: Optional[str] = Field(None, description="电话")
    email: Optional[str] = Field(None, description="邮箱")
    notes: Optional[str] = Field(None, description="备注")
    is_active: bool = Field(True, description="是否激活")

class AddressCreate(AddressBase):
    pass

class AddressUpdate(BaseModel):
    recipient_name: Optional[str] = None
    street_address: Optional[str] = None
    city: Optional[str] = None
    state_province: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None

class Address(AddressBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# 响应模式
class TrackingResponse(BaseModel):
    tracking_code: str
    status: str
    message: str

class StockResponse(BaseModel):
    item_type: str  # "postcard" 或 "stamp"
    item_id: int
    current_stock: int
    message: str