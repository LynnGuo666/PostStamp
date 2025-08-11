#!/usr/bin/env python3
"""
初始化脚本：创建管理员用户
"""
import sys
from sqlalchemy.orm import Session
from app.database import engine, get_db
from app.models import User, UserRole, Base
from app.auth import get_password_hash

def create_admin_user():
    """创建初始管理员用户"""
    # 创建数据库表
    Base.metadata.create_all(bind=engine)
    
    # 获取数据库会话
    db = next(get_db())
    
    try:
        # 检查是否已存在管理员用户
        admin_user = db.query(User).filter(User.role == UserRole.ADMIN).first()
        if admin_user:
            print(f"管理员用户已存在: {admin_user.username}")
            return
        
        # 创建管理员用户
        admin_username = "admin"
        admin_email = "admin@poststamp.com"
        admin_password = "admin123"  # 在生产环境中应该使用强密码
        
        hashed_password = get_password_hash(admin_password)
        
        admin_user = User(
            username=admin_username,
            email=admin_email,
            hashed_password=hashed_password,
            role=UserRole.ADMIN
        )
        
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        print(f"成功创建管理员用户:")
        print(f"用户名: {admin_username}")
        print(f"邮箱: {admin_email}")
        print(f"密码: {admin_password}")
        print("请在生产环境中立即更改密码!")
        
    except Exception as e:
        print(f"创建管理员用户时出错: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_admin_user()