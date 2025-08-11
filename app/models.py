from sqlalchemy import Column, Integer, String, DateTime, Text, Float, ForeignKey, Boolean, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import random
import string
import enum

Base = declarative_base()

class UserRole(enum.Enum):
    USER = "user"
    ADMIN = "admin"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(200), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.USER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    orders = relationship("Order", back_populates="user")

class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    total_items = Column(Integer, default=0)
    need_registration = Column(Boolean, default=False)  # 是否需要挂号服务
    status = Column(String(20), default="pending")  # pending, confirmed, shipped, delivered, cancelled
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    user = relationship("User", back_populates="orders")
    order_items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    delivery_item = relationship("DeliveryItem", back_populates="order", uselist=False)

class OrderItem(Base):
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    postcard_id = Column(Integer, ForeignKey("postcards.id"), nullable=False)
    quantity = Column(Integer, default=1)
    
    # 关系
    order = relationship("Order", back_populates="order_items")
    postcard = relationship("Postcard")

class Postcard(Base):
    __tablename__ = "postcards"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    image_url = Column(String(500))
    stock_quantity = Column(Integer, default=0)
    category = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    delivery_items = relationship("DeliveryItem", back_populates="postcard")

class Stamp(Base):
    __tablename__ = "stamps"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    denomination = Column(Float, nullable=False)  # 面值
    country = Column(String(100))
    issue_year = Column(Integer)
    description = Column(Text)
    image_url = Column(String(500))
    stock_quantity = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    delivery_items = relationship("DeliveryItem", back_populates="stamp")

class Address(Base):
    __tablename__ = "addresses"
    
    id = Column(Integer, primary_key=True, index=True)
    recipient_name = Column(String(200), nullable=False)
    street_address = Column(String(500), nullable=False)
    city = Column(String(100), nullable=False)
    state_province = Column(String(100))
    postal_code = Column(String(20), nullable=False)
    country = Column(String(100), nullable=False)
    phone = Column(String(50))
    email = Column(String(200))
    notes = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    delivery_items = relationship("DeliveryItem", back_populates="address")

class DeliveryItem(Base):
    __tablename__ = "delivery_items"
    
    id = Column(Integer, primary_key=True, index=True)
    tracking_code = Column(String(6), unique=True, nullable=False, index=True)  # 追踪码（管理用）
    delivery_confirmation_code = Column(String(6), unique=True, nullable=True, index=True)  # 收货确认码（收件人用）
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=True)  # 关联订单
    postcard_id = Column(Integer, ForeignKey("postcards.id"))
    stamp_id = Column(Integer, ForeignKey("stamps.id"))
    address_id = Column(Integer, ForeignKey("addresses.id"), nullable=False)
    
    # 状态: pending(待发送), sent(已发送), delivered(已送达), confirmed(已确认收货), lost(丢失)
    status = Column(String(20), default="pending")
    
    message = Column(Text)  # 用户留言
    sender_name = Column(String(200))
    sent_date = Column(DateTime)  # 发送日期（此时生成收货确认码）
    delivered_date = Column(DateTime)  # 投递日期
    confirmed_date = Column(DateTime)  # 收货确认日期（收件人使用收货确认码确认）
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    order = relationship("Order", back_populates="delivery_item")
    postcard = relationship("Postcard", back_populates="delivery_items")
    stamp = relationship("Stamp", back_populates="delivery_items")
    address = relationship("Address", back_populates="delivery_items")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.tracking_code:
            self.tracking_code = self.generate_tracking_code()
    
    @staticmethod
    def generate_tracking_code():
        """生成6位追踪代码（管理用）"""
        return ''.join(random.choices(string.digits + string.ascii_uppercase, k=6))
    
    @staticmethod
    def generate_delivery_confirmation_code():
        """生成6位收货确认码（收件人用）"""
        return ''.join(random.choices(string.digits + string.ascii_uppercase, k=6))
    
    def mark_as_sent(self):
        """标记为已发送，并生成收货确认码"""
        if not self.delivery_confirmation_code:
            self.delivery_confirmation_code = self.generate_delivery_confirmation_code()
        self.status = "sent"
        self.sent_date = datetime.utcnow()
    
    @staticmethod
    def generate_tracking_code():
        """生成6位追踪代码"""
        return ''.join(random.choices(string.digits + string.ascii_uppercase, k=6))