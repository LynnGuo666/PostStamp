from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Address as AddressModel
from app.schemas import Address, AddressCreate, AddressUpdate

router = APIRouter()

@router.post("/", response_model=Address)
async def create_address(address: AddressCreate, db: Session = Depends(get_db)):
    """创建新地址"""
    db_address = AddressModel(**address.dict())
    db.add(db_address)
    db.commit()
    db.refresh(db_address)
    return db_address

@router.get("/", response_model=List[Address])
async def get_addresses(
    skip: int = Query(0, ge=0, description="跳过的记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回的记录数"),
    country: Optional[str] = Query(None, description="按国家筛选"),
    city: Optional[str] = Query(None, description="按城市筛选"),
    is_active: Optional[bool] = Query(None, description="按激活状态筛选"),
    db: Session = Depends(get_db)
):
    """获取地址列表"""
    query = db.query(AddressModel)
    
    if country:
        query = query.filter(AddressModel.country.ilike(f"%{country}%"))
    if city:
        query = query.filter(AddressModel.city.ilike(f"%{city}%"))
    if is_active is not None:
        query = query.filter(AddressModel.is_active == is_active)
    
    addresses = query.offset(skip).limit(limit).all()
    return addresses

@router.get("/{address_id}", response_model=Address)
async def get_address(address_id: int, db: Session = Depends(get_db)):
    """获取特定地址"""
    address = db.query(AddressModel).filter(AddressModel.id == address_id).first()
    if not address:
        raise HTTPException(status_code=404, detail="地址不存在")
    return address

@router.put("/{address_id}", response_model=Address)
async def update_address(
    address_id: int, 
    address_update: AddressUpdate, 
    db: Session = Depends(get_db)
):
    """更新地址信息"""
    db_address = db.query(AddressModel).filter(AddressModel.id == address_id).first()
    if not db_address:
        raise HTTPException(status_code=404, detail="地址不存在")
    
    update_data = address_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_address, field, value)
    
    db.commit()
    db.refresh(db_address)
    return db_address

@router.delete("/{address_id}")
async def delete_address(address_id: int, db: Session = Depends(get_db)):
    """删除地址"""
    db_address = db.query(AddressModel).filter(AddressModel.id == address_id).first()
    if not db_address:
        raise HTTPException(status_code=404, detail="地址不存在")
    
    db.delete(db_address)
    db.commit()
    return {"message": "地址已删除"}

@router.post("/{address_id}/deactivate")
async def deactivate_address(address_id: int, db: Session = Depends(get_db)):
    """停用地址"""
    db_address = db.query(AddressModel).filter(AddressModel.id == address_id).first()
    if not db_address:
        raise HTTPException(status_code=404, detail="地址不存在")
    
    db_address.is_active = False
    db.commit()
    return {"message": "地址已停用"}

@router.post("/{address_id}/activate")
async def activate_address(address_id: int, db: Session = Depends(get_db)):
    """启用地址"""
    db_address = db.query(AddressModel).filter(AddressModel.id == address_id).first()
    if not db_address:
        raise HTTPException(status_code=404, detail="地址不存在")
    
    db_address.is_active = True
    db.commit()
    return {"message": "地址已启用"}

@router.get("/search/recipient")
async def search_by_recipient(
    name: str = Query(..., description="收件人姓名关键词"),
    db: Session = Depends(get_db)
):
    """按收件人姓名搜索地址"""
    addresses = db.query(AddressModel).filter(
        AddressModel.recipient_name.ilike(f"%{name}%")
    ).all()
    return addresses