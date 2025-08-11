from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models import DeliveryItem as DeliveryItemModel, Postcard as PostcardModel, Stamp as StampModel, User
from app.schemas import DeliveryItem, DeliveryItemCreate, DeliveryItemUpdate, TrackingResponse, DeliveryConfirmation, DeliveryConfirmationResponse
from app.auth import get_current_admin_user

router = APIRouter()

@router.post("/", response_model=DeliveryItem)
async def create_delivery_item(delivery_item: DeliveryItemCreate, admin_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    """创建新的投递项目（管理员权限）"""
    # 验证明信片和邮票库存
    if delivery_item.postcard_id:
        postcard = db.query(PostcardModel).filter(PostcardModel.id == delivery_item.postcard_id).first()
        if not postcard:
            raise HTTPException(status_code=404, detail="明信片不存在")
        if postcard.stock_quantity <= 0:
            raise HTTPException(status_code=400, detail="明信片库存不足")
        
        # 减少明信片库存
        postcard.stock_quantity -= 1
    
    if delivery_item.stamp_id:
        stamp = db.query(StampModel).filter(StampModel.id == delivery_item.stamp_id).first()
        if not stamp:
            raise HTTPException(status_code=404, detail="邮票不存在")
        if stamp.stock_quantity <= 0:
            raise HTTPException(status_code=400, detail="邮票库存不足")
        
        # 减少邮票库存
        stamp.stock_quantity -= 1
    
    db_delivery_item = DeliveryItemModel(**delivery_item.dict())
    db.add(db_delivery_item)
    db.commit()
    db.refresh(db_delivery_item)
    return db_delivery_item

@router.get("/", response_model=List[DeliveryItem])
async def get_delivery_items(
    skip: int = Query(0, ge=0, description="跳过的记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回的记录数"),
    status: Optional[str] = Query(None, description="按状态筛选"),
    admin_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """获取投递项目列表（管理员权限）"""
    query = db.query(DeliveryItemModel)
    
    if status:
        query = query.filter(DeliveryItemModel.status == status)
    
    items = query.offset(skip).limit(limit).all()
    return items

@router.get("/{item_id}", response_model=DeliveryItem)
async def get_delivery_item(item_id: int, admin_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    """获取特定投递项目（管理员权限）"""
    item = db.query(DeliveryItemModel).filter(DeliveryItemModel.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="投递项目不存在")
    return item

@router.put("/{item_id}", response_model=DeliveryItem)
async def update_delivery_item(
    item_id: int, 
    item_update: DeliveryItemUpdate, 
    admin_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """更新投递项目（管理员权限）"""
    db_item = db.query(DeliveryItemModel).filter(DeliveryItemModel.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="投递项目不存在")
    
    update_data = item_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)
    
    db.commit()
    db.refresh(db_item)
    return db_item

@router.post("/{item_id}/send")
async def mark_as_sent(item_id: int, admin_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    """标记为已发送，并生成收货确认码（管理员权限）"""
    db_item = db.query(DeliveryItemModel).filter(DeliveryItemModel.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="投递项目不存在")
    
    if db_item.status != "pending":
        raise HTTPException(status_code=400, detail="只能标记待发送状态的项目为已发送")
    
    # 使用模型方法标记为已发送并生成收货确认码
    db_item.mark_as_sent()
    db.commit()
    
    return {
        "message": f"投递项目已标记为已发送",
        "tracking_code": db_item.tracking_code,
        "delivery_confirmation_code": db_item.delivery_confirmation_code
    }

@router.post("/confirm-delivery", response_model=DeliveryConfirmationResponse)
async def confirm_delivery(confirmation: DeliveryConfirmation, db: Session = Depends(get_db)):
    """收件人使用收货确认码确认收到明信片（公开端点）"""
    if len(confirmation.delivery_confirmation_code) != 6:
        raise HTTPException(status_code=400, detail="收货确认码必须是6位字符")
    
    db_item = db.query(DeliveryItemModel).filter(
        DeliveryItemModel.delivery_confirmation_code == confirmation.delivery_confirmation_code.upper()
    ).first()
    
    if not db_item:
        raise HTTPException(
            status_code=404, 
            detail="收货确认码不存在，请检查输入是否正确"
        )
    
    if db_item.status == "confirmed":
        raise HTTPException(
            status_code=400, 
            detail="此明信片已经确认收货"
        )
    
    if db_item.status != "sent":
        raise HTTPException(
            status_code=400, 
            detail="此明信片尚未发送，无法确认收货"
        )
    
    # 标记为已确认收货
    db_item.status = "confirmed"
    db_item.confirmed_date = datetime.utcnow()
    db.commit()
    
    return DeliveryConfirmationResponse(
        message="收货确认成功！感谢您确认收到明信片。",
        delivery_item_id=db_item.id,
        confirmed_date=db_item.confirmed_date,
        status=db_item.status
    )

@router.get("/track/{tracking_code}")
async def track_delivery(tracking_code: str, db: Session = Depends(get_db)):
    """追踪明信片状态（使用管理追踪码）"""
    if len(tracking_code) != 6:
        raise HTTPException(status_code=400, detail="追踪码必须是6位字符")
    
    db_item = db.query(DeliveryItemModel).filter(
        DeliveryItemModel.tracking_code == tracking_code.upper()
    ).first()
    
    if not db_item:
        raise HTTPException(status_code=404, detail="追踪码不存在")
    
    status_map = {
        "pending": "待发送",
        "sent": "已发送",
        "delivered": "已送达",
        "confirmed": "已确认收货",
        "lost": "丢失"
    }
    
    return {
        "tracking_code": db_item.tracking_code,
        "status": db_item.status,
        "status_text": status_map.get(db_item.status, "未知状态"),
        "sender_name": db_item.sender_name,
        "sent_date": db_item.sent_date,
        "delivered_date": db_item.delivered_date,
        "confirmed_date": db_item.confirmed_date,
        "message": db_item.message
    }

@router.get("/statistics/summary")
async def get_delivery_statistics(admin_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    """获取投递统计信息（管理员权限）"""
    total = db.query(DeliveryItemModel).count()
    pending = db.query(DeliveryItemModel).filter(DeliveryItemModel.status == "pending").count()
    sent = db.query(DeliveryItemModel).filter(DeliveryItemModel.status == "sent").count()
    delivered = db.query(DeliveryItemModel).filter(DeliveryItemModel.status == "delivered").count()
    confirmed = db.query(DeliveryItemModel).filter(DeliveryItemModel.status == "confirmed").count()
    lost = db.query(DeliveryItemModel).filter(DeliveryItemModel.status == "lost").count()
    
    return {
        "total": total,
        "pending": pending,
        "sent": sent,
        "delivered": delivered,
        "confirmed": confirmed,
        "lost": lost,
        "confirmation_rate": round((confirmed / total * 100) if total > 0 else 0, 2)
    }