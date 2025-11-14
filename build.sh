#!/bin/bash
# Docker x86镜像构建脚本
# 使用国内镜像源加速，强制x86架构

set -e

IMAGE_NAME="hub.bilibili.co/hujingfeng/hackathon-agent-server"
VERSION="${1:-latest}"

echo "==========================================="
echo "🚀 构建 x86 Docker 镜像（使用国内镜像源）"
echo "==========================================="
echo "镜像: ${IMAGE_NAME}:${VERSION}"
echo "架构: linux/amd64 (x86_64)"
echo "==========================================="
echo ""

# 1. 检查当前机器架构
echo "📌 步骤1: 检查机器架构..."
ARCH=$(uname -m)
echo "   当前架构: $ARCH"
if [ "$ARCH" != "x86_64" ]; then
    echo "   ⚠️  注意: 当前机器是 $ARCH，将使用buildx跨平台构建"
fi
echo ""

# 2. 检查Docker版本
echo "📌 步骤2: 检查Docker版本..."
if ! command -v docker &> /dev/null; then
    echo "   ❌ 错误: 未安装Docker"
    exit 1
fi
DOCKER_VERSION=$(docker version --format '{{.Server.Version}}' 2>/dev/null || echo "unknown")
echo "   Docker版本: $DOCKER_VERSION"
echo ""

# 3. 检查并配置buildx
echo "📌 步骤3: 配置Docker buildx..."
if ! docker buildx version &> /dev/null; then
    echo "   ❌ 错误: buildx未安装，请先安装buildx"
    echo "   参考: https://docs.docker.com/buildx/working-with-buildx/"
    exit 1
fi

# 创建x86 builder（如果不存在）
if ! docker buildx ls | grep -q "x86builder"; then
    echo "   创建 x86builder..."
    docker buildx create --name x86builder --driver docker-container --platform linux/amd64
fi

# 使用x86 builder
echo "   使用 x86builder..."
docker buildx use x86builder

# 启动builder
echo "   启动 builder..."
docker buildx inspect --bootstrap
echo ""

# 4. 清理缓存（可选）
echo "📌 步骤4: 清理构建缓存..."
read -p "   是否清理Docker缓存以确保全新构建？(y/N): " CLEAN_CACHE
if [[ "$CLEAN_CACHE" =~ ^[Yy]$ ]]; then
    echo "   清理缓存..."
    docker buildx prune -af
    echo "   ✅ 缓存已清理"
else
    echo "   跳过清理缓存"
fi
echo ""

# 5. 构建x86镜像
echo "📌 步骤5: 开始构建 x86 镜像..."
echo "   - 架构: linux/amd64"
echo "   - 镜像: ${IMAGE_NAME}:${VERSION}"
echo "   - 使用阿里云镜像源加速"
echo ""

docker buildx build \
    --platform linux/amd64 \
    --progress=plain \
    --pull \
    -t ${IMAGE_NAME}:${VERSION} \
    --push \
    .

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ 构建失败！"
    exit 1
fi

echo ""
echo "✅ 构建成功！"
echo ""

# 6. 验证镜像架构
echo "📌 步骤6: 验证镜像架构..."
docker buildx imagetools inspect ${IMAGE_NAME}:${VERSION} | grep -i platform
echo ""

# 7. 显示镜像信息
echo "==========================================="
echo "✅ 构建完成！"
echo "==========================================="
echo "镜像名称: ${IMAGE_NAME}:${VERSION}"
echo "架构: linux/amd64 (x86_64)"
echo "状态: 已推送到仓库"
echo "==========================================="
echo ""
echo "📝 后续步骤："
echo "1. 更新k8s yaml文件中的镜像版本为: ${VERSION}"
echo "2. 部署到k8s: kubectl apply -f k8s-pod-xxx.yaml"
echo "3. 查看日志: kubectl logs -f <pod-name> -n hackathon"
echo ""
