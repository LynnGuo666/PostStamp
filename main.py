from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import postcards, stamps, addresses, delivery, auth, orders
from app.database import engine
from app.models import Base

app = FastAPI(
    title="明信片管理系统",
    description="一个用于管理明信片、邮票库存和投递状态的后端系统",
    version="1.0.0"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 注册路由
app.include_router(auth.router, prefix="/api/v1/auth", tags=["authentication"])
app.include_router(orders.router, prefix="/api/v1/orders", tags=["orders"])
app.include_router(postcards.router, prefix="/api/v1/postcards", tags=["postcards"])
app.include_router(stamps.router, prefix="/api/v1/stamps", tags=["stamps"])
app.include_router(addresses.router, prefix="/api/v1/addresses", tags=["addresses"])
app.include_router(delivery.router, prefix="/api/v1/delivery", tags=["delivery"])

@app.get("/")
async def root():
    return {"message": "明信片管理系统 API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)