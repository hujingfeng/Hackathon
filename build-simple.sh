#!/bin/bash
# 简单的Docker x86镜像构建脚本（不使用buildx）
# 适用于x86服务器，使用国内镜像源

set -e

IMAGE_NAME="hub.bilibili.co/hujingfeng/hackathon-agent-server"
VERSION="${1:-latest}"

echo "==========================================="
echo "🚀 构建 Docker 镜像（简化版）"
echo "==========================================="
echo "镜像: ${IMAGE_NAME}:${VERSION}"
echo "==========================================="
echo ""

# 1. 检查机器架构
echo "📌 步骤1: 检查机器架构..."
ARCH=$(uname -m)
echo "   当前架构: $ARCH"

if [ "$ARCH" != "x86_64" ]; then
    echo "   ❌ 错误: 当前机器不是x86架构，请使用build.sh脚本"
    exit 1
fi
echo ""

# 2. 清理缓存（可选）
echo "📌 步骤2: 构建准备..."
read -p "   是否清理Docker缓存？(y/N): " CLEAN_CACHE
if [[ "$CLEAN_CACHE" =~ ^[Yy]$ ]]; then
    echo "   清理缓存..."
    docker system prune -af
fi
echo ""

# 3. 构建镜像
echo "📌 步骤3: 开始构建镜像..."
echo "   使用阿里云镜像源加速..."
echo ""

docker build \
    --no-cache \
    -t ${IMAGE_NAME}:${VERSION} \
    .

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ 构建失败！"
    exit 1
fi

echo ""
echo "✅ 构建成功！"
echo ""

# 4. 验证镜像
echo "📌 步骤4: 验证镜像..."
docker images ${IMAGE_NAME}:${VERSION}
echo ""

# 5. 推送镜像
echo "📌 步骤5: 推送镜像到仓库..."
docker push ${IMAGE_NAME}:${VERSION}

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ 推送失败！请检查是否已登录镜像仓库"
    echo "   执行: docker login hub.bilibili.co"
    exit 1
fi

echo ""
echo "==========================================="
echo "✅ 完成！"
echo "==========================================="
echo "镜像: ${IMAGE_NAME}:${VERSION}"
echo "状态: 已推送到仓库"
echo "==========================================="
echo ""
echo "📝 后续步骤："
echo "1. 更新k8s yaml文件中的镜像版本"
echo "2. 部署: kubectl apply -f k8s-pod-xxx.yaml"
echo ""
