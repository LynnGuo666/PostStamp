from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Stamp as StampModel
from app.schemas import Stamp, StampCreate, StampUpdate, StockResponse

router = APIRouter()

@router.post("/", response_model=Stamp)
async def create_stamp(stamp: StampCreate, db: Session = Depends(get_db)):
    """创建新邮票"""
    db_stamp = StampModel(**stamp.dict())
    db.add(db_stamp)
    db.commit()
    db.refresh(db_stamp)
    return db_stamp

@router.get("/", response_model=List[Stamp])
async def get_stamps(
    skip: int = Query(0, ge=0, description="跳过的记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回的记录数"),
    country: Optional[str] = Query(None, description="按国家筛选"),
    min_denomination: Optional[float] = Query(None, ge=0, description="最小面值"),
    max_denomination: Optional[float] = Query(None, ge=0, description="最大面值"),
    db: Session = Depends(get_db)
):
    """获取邮票列表"""
    query = db.query(StampModel)
    
    if country:
        query = query.filter(StampModel.country == country)
    if min_denomination is not None:
        query = query.filter(StampModel.denomination >= min_denomination)
    if max_denomination is not None:
        query = query.filter(StampModel.denomination <= max_denomination)
    
    stamps = query.offset(skip).limit(limit).all()
    return stamps

@router.get("/{stamp_id}", response_model=Stamp)
async def get_stamp(stamp_id: int, db: Session = Depends(get_db)):
    """获取特定邮票"""
    stamp = db.query(StampModel).filter(StampModel.id == stamp_id).first()
    if not stamp:
        raise HTTPException(status_code=404, detail="邮票不存在")
    return stamp

@router.put("/{stamp_id}", response_model=Stamp)
async def update_stamp(
    stamp_id: int, 
    stamp_update: StampUpdate, 
    db: Session = Depends(get_db)
):
    """更新邮票信息"""
    db_stamp = db.query(StampModel).filter(StampModel.id == stamp_id).first()
    if not db_stamp:
        raise HTTPException(status_code=404, detail="邮票不存在")
    
    update_data = stamp_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_stamp, field, value)
    
    db.commit()
    db.refresh(db_stamp)
    return db_stamp

@router.delete("/{stamp_id}")
async def delete_stamp(stamp_id: int, db: Session = Depends(get_db)):
    """删除邮票"""
    db_stamp = db.query(StampModel).filter(StampModel.id == stamp_id).first()
    if not db_stamp:
        raise HTTPException(status_code=404, detail="邮票不存在")
    
    db.delete(db_stamp)
    db.commit()
    return {"message": "邮票已删除"}

@router.post("/{stamp_id}/stock", response_model=StockResponse)
async def update_stamp_stock(
    stamp_id: int, 
    quantity: int = Query(..., description="库存变化数量，正数为增加，负数为减少"),
    db: Session = Depends(get_db)
):
    """更新邮票库存"""
    db_stamp = db.query(StampModel).filter(StampModel.id == stamp_id).first()
    if not db_stamp:
        raise HTTPException(status_code=404, detail="邮票不存在")
    
    new_stock = db_stamp.stock_quantity + quantity
    if new_stock < 0:
        raise HTTPException(status_code=400, detail="库存不足")
    
    db_stamp.stock_quantity = new_stock
    db.commit()
    
    return StockResponse(
        item_type="stamp",
        item_id=stamp_id,
        current_stock=new_stock,
        message=f"邮票库存已更新至 {new_stock}"
    )

@router.get("/{stamp_id}/stock")
async def get_stamp_stock(stamp_id: int, db: Session = Depends(get_db)):
    """查询邮票库存"""
    db_stamp = db.query(StampModel).filter(StampModel.id == stamp_id).first()
    if not db_stamp:
        raise HTTPException(status_code=404, detail="邮票不存在")
    
    return {
        "stamp_id": stamp_id,
        "name": db_stamp.name,
        "denomination": db_stamp.denomination,
        "stock_quantity": db_stamp.stock_quantity
    }