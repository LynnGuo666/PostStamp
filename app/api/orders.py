from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, Order, OrderItem, Postcard, Address, DeliveryItem
from app.schemas import OrderCreate, OrderUpdate, Order as OrderSchema
from app.auth import get_current_user, get_current_admin_user

router = APIRouter()

@router.post("/", response_model=OrderSchema)
def create_order(order_data: OrderCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # 验证地址存在且属于当前用户或者是公开地址
    address = db.query(Address).filter(Address.id == order_data.address_id).first()
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found"
        )
    
    # 创建订单
    db_order = Order(
        user_id=current_user.id,
        need_registration=order_data.need_registration,
        notes=order_data.notes
    )
    db.add(db_order)
    db.flush()  # 获取订单ID但不提交事务
    
    total_items = 0
    
    # 创建订单项目
    for item_data in order_data.order_items:
        # 验证明信片存在和库存
        postcard = db.query(Postcard).filter(Postcard.id == item_data.postcard_id).first()
        if not postcard:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Postcard with id {item_data.postcard_id} not found"
            )
        
        if postcard.stock_quantity < item_data.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock for postcard {postcard.title}"
            )
        
        # 创建订单项目
        order_item = OrderItem(
            order_id=db_order.id,
            postcard_id=item_data.postcard_id,
            quantity=item_data.quantity
        )
        db.add(order_item)
        
        # 减少库存
        postcard.stock_quantity -= item_data.quantity
        total_items += item_data.quantity
    
    # 更新总项目数
    db_order.total_items = total_items
    
    # 创建投递项目
    delivery_item = DeliveryItem(
        order_id=db_order.id,
        address_id=order_data.address_id
    )
    db.add(delivery_item)
    
    db.commit()
    db.refresh(db_order)
    
    return db_order

@router.get("/", response_model=List[OrderSchema])
def get_user_orders(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    orders = db.query(Order).filter(Order.user_id == current_user.id).all()
    return orders

@router.get("/admin", response_model=List[OrderSchema])
def get_all_orders(admin_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    orders = db.query(Order).all()
    return orders

@router.get("/{order_id}", response_model=OrderSchema)
def get_order(order_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # 只允许订单所有者或管理员查看
    if order.user_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this order"
        )
    
    return order

@router.put("/{order_id}", response_model=OrderSchema)
def update_order(order_id: int, order_update: OrderUpdate, admin_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # 更新订单字段
    update_data = order_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(order, field, value)
    
    db.commit()
    db.refresh(order)
    
    return order