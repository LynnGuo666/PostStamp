from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Postcard as PostcardModel, User
from app.schemas import Postcard, PostcardCreate, PostcardUpdate, StockResponse
from app.auth import get_current_admin_user

router = APIRouter()

@router.post("/", response_model=Postcard)
async def create_postcard(postcard: PostcardCreate, admin_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    """创建新明信片"""
    db_postcard = PostcardModel(**postcard.dict())
    db.add(db_postcard)
    db.commit()
    db.refresh(db_postcard)
    return db_postcard

@router.get("/", response_model=List[Postcard])
async def get_postcards(
    skip: int = Query(0, ge=0, description="跳过的记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回的记录数"),
    category: Optional[str] = Query(None, description="按分类筛选"),
    db: Session = Depends(get_db)
):
    """获取明信片列表"""
    query = db.query(PostcardModel)
    
    if category:
        query = query.filter(PostcardModel.category == category)
    
    postcards = query.offset(skip).limit(limit).all()
    return postcards

@router.get("/{postcard_id}", response_model=Postcard)
async def get_postcard(postcard_id: int, db: Session = Depends(get_db)):
    """获取特定明信片"""
    postcard = db.query(PostcardModel).filter(PostcardModel.id == postcard_id).first()
    if not postcard:
        raise HTTPException(status_code=404, detail="明信片不存在")
    return postcard

@router.put("/{postcard_id}", response_model=Postcard)
async def update_postcard(
    postcard_id: int, 
    postcard_update: PostcardUpdate, 
    admin_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """更新明信片信息"""
    db_postcard = db.query(PostcardModel).filter(PostcardModel.id == postcard_id).first()
    if not db_postcard:
        raise HTTPException(status_code=404, detail="明信片不存在")
    
    update_data = postcard_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_postcard, field, value)
    
    db.commit()
    db.refresh(db_postcard)
    return db_postcard

@router.delete("/{postcard_id}")
async def delete_postcard(postcard_id: int, admin_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    """删除明信片"""
    db_postcard = db.query(PostcardModel).filter(PostcardModel.id == postcard_id).first()
    if not db_postcard:
        raise HTTPException(status_code=404, detail="明信片不存在")
    
    db.delete(db_postcard)
    db.commit()
    return {"message": "明信片已删除"}

@router.post("/{postcard_id}/stock", response_model=StockResponse)
async def update_postcard_stock(
    postcard_id: int, 
    quantity: int = Query(..., description="库存变化数量，正数为增加，负数为减少"),
    admin_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """更新明信片库存"""
    db_postcard = db.query(PostcardModel).filter(PostcardModel.id == postcard_id).first()
    if not db_postcard:
        raise HTTPException(status_code=404, detail="明信片不存在")
    
    new_stock = db_postcard.stock_quantity + quantity
    if new_stock < 0:
        raise HTTPException(status_code=400, detail="库存不足")
    
    db_postcard.stock_quantity = new_stock
    db.commit()
    
    return StockResponse(
        item_type="postcard",
        item_id=postcard_id,
        current_stock=new_stock,
        message=f"明信片库存已更新至 {new_stock}"
    )

@router.get("/{postcard_id}/stock")
async def get_postcard_stock(postcard_id: int, db: Session = Depends(get_db)):
    """查询明信片库存"""
    db_postcard = db.query(PostcardModel).filter(PostcardModel.id == postcard_id).first()
    if not db_postcard:
        raise HTTPException(status_code=404, detail="明信片不存在")
    
    return {
        "postcard_id": postcard_id,
        "title": db_postcard.title,
        "stock_quantity": db_postcard.stock_quantity
    }