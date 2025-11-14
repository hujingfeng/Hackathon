#!/bin/bash
# 配置Docker使用国内镜像源

echo "配置Docker使用国内镜像源..."

# 备份原配置
if [ -f /etc/docker/daemon.json ]; then
    cp /etc/docker/daemon.json /etc/docker/daemon.json.bak
    echo "已备份原配置到 /etc/docker/daemon.json.bak"
fi

# 写入新配置
cat > /etc/docker/daemon.json <<EOF
{
  "registry-mirrors": [
    "https://docker.mirrors.ustc.edu.cn",
    "https://mirror.ccs.tencentyun.com",
    "https://registry.docker-cn.com"
  ],
  "insecure-registries": [],
  "debug": false,
  "experimental": false
}
EOF

echo "Docker镜像源配置已更新："
cat /etc/docker/daemon.json

# 重启Docker
echo ""
echo "重启Docker服务..."
systemctl daemon-reload
systemctl restart docker

echo ""
echo "✅ Docker配置完成！"
echo ""
echo "验证Docker状态："
systemctl status docker --no-pager | head -10
