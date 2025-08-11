#!/bin/bash

# 明信片管理系统启动脚本

echo "正在设置明信片管理系统..."

# 检查是否已有虚拟环境
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "安装依赖包..."
pip install -r requirements.txt

# 启动服务器
echo "启动明信片管理系统服务器..."
echo "访问 http://localhost:8000 查看API"
echo "访问 http://localhost:8000/docs 查看API文档"
echo ""
echo "按 Ctrl+C 停止服务器"
python main.py