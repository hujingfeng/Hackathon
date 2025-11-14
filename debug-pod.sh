#!/bin/bash
# K8s Pod 排查脚本

echo "=========================================="
echo "1. 查看Pod状态"
echo "=========================================="
kubectl get pod hackathon-test-hjf-2 -n hackathon

echo ""
echo "=========================================="
echo "2. 查看Pod详细信息"
echo "=========================================="
kubectl describe pod hackathon-test-hjf-2 -n hackathon

echo ""
echo "=========================================="
echo "3. 查看当前容器日志"
echo "=========================================="
kubectl logs hackathon-test-hjf-2 -n hackathon --tail=50

echo ""
echo "=========================================="
echo "4. 查看上一次crash的日志（如果有）"
echo "=========================================="
kubectl logs hackathon-test-hjf-2 -n hackathon --previous --tail=50 2>/dev/null || echo "没有上一次的日志"

echo ""
echo "=========================================="
echo "5. 查看Events"
echo "=========================================="
kubectl get events -n hackathon --sort-by='.lastTimestamp' | grep hackathon-test-hjf-2 | tail -10
