#!/bin/bash
# ARM服务器上构建x86镜像的完整脚本
# 包含镜像源配置

set -e

IMAGE_NAME="hub.bilibili.co/hujingfeng/hackathon-agent-server"
VERSION="${1:-0.0.10}"

echo "==========================================="
echo "🚀 ARM服务器构建x86镜像（完整版）"
echo "==========================================="
echo ""

# 1. 检查架构
ARCH=$(uname -m)
echo "📌 当前服务器架构: $ARCH"
if [ "$ARCH" != "aarch64" ] && [ "$ARCH" != "arm64" ]; then
    echo "   ⚠️  提示: 如果是x86服务器，可以用build-simple.sh更简单"
fi
echo ""

# 2. 配置Docker镜像源
echo "📌 步骤1: 配置Docker镜像源..."
if [ ! -f /etc/docker/daemon.json.bak ]; then
    if [ -f /etc/docker/daemon.json ]; then
        sudo cp /etc/docker/daemon.json /etc/docker/daemon.json.bak
        echo "   已备份原配置"
    fi
fi

sudo tee /etc/docker/daemon.json > /dev/null <<EOF
{
  "registry-mirrors": [
    "https://docker.mirrors.ustc.edu.cn",
    "https://mirror.ccs.tencentyun.com"
  ]
}
EOF

echo "   重启Docker..."
sudo systemctl daemon-reload
sudo systemctl restart docker
sleep 3
echo "   ✅ Docker镜像源配置完成"
echo ""

# 3. 拉取buildkit镜像
echo "📌 步骤2: 拉取buildkit镜像（使用国内源）..."
if ! docker images moby/buildkit:buildx-stable-1 | grep -q buildkit; then
    echo "   从中科大镜像拉取..."
    docker pull docker.mirrors.ustc.edu.cn/moby/buildkit:buildx-stable-1
    docker tag docker.mirrors.ustc.edu.cn/moby/buildkit:buildx-stable-1 moby/buildkit:buildx-stable-1
    echo "   ✅ buildkit镜像已就绪"
else
    echo "   buildkit镜像已存在"
fi
echo ""

# 4. 配置buildx
echo "📌 步骤3: 配置buildx..."

# 删除旧的builder
docker buildx rm x86builder 2>/dev/null || true

# 创建新builder
docker buildx create --name x86builder --driver docker-container --platform linux/amd64
docker buildx use x86builder
echo "   启动builder..."
docker buildx inspect --bootstrap
echo "   ✅ buildx配置完成"
echo ""

# 5. 构建镜像
echo "📌 步骤4: 开始构建x86镜像..."
echo "   镜像: ${IMAGE_NAME}:${VERSION}"
echo "   架构: linux/amd64"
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

# 6. 验证
echo "📌 步骤5: 验证镜像架构..."
docker buildx imagetools inspect ${IMAGE_NAME}:${VERSION} | grep -i platform
echo ""

echo "==========================================="
echo "✅ 完成！"
echo "==========================================="
echo "镜像: ${IMAGE_NAME}:${VERSION}"
echo "架构: linux/amd64 (x86_64)"
echo "==========================================="
echo ""
