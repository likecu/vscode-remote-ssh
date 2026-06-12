#!/bin/bash
# 下载适配 VS Code 1.104 的 Remote-SSH 插件各版本
# 引擎要求 ^1.96.0 的版本均兼容
# 
# 参数: 无
# 输出: vsix/ 目录下的 .vsix 文件

set -e

DOWNLOAD_DIR="./vsix"
mkdir -p "$DOWNLOAD_DIR"

# 适配 VS Code 1.104 的版本列表（每个主版本号取最新的稳定版）
# 引擎要求: ^1.96.0
VERSIONS=(
    "0.122.2025111815"   # 0.122 最新 (2025-11-18)
    "0.121.2025093015"   # 0.121 最新 (2025-09-30)
    "0.120.2025050815"   # 0.120 最新 (2025-05-08)
    "0.119.2025033120"   # 0.119 最新 (2025-03-31)
    "0.118.2025022515"   # 0.118 最新 (2025-02-25)
    "0.117.2025013120"   # 0.117 最新 (2025-01-31)
)

PUBLISHER="ms-vscode-remote"
EXTENSION="remote-ssh"
BASE_URL="https://marketplace.visualstudio.com/_apis/public/gallery/publishers/${PUBLISHER}/vsextensions/${EXTENSION}"

echo "========================================="
echo " Remote-SSH VSIX 下载器"
echo " 适配: VS Code ^1.96.0 (含 1.104)"
echo "========================================="
echo ""

SUCCESS=0
FAIL=0

for VERSION in "${VERSIONS[@]}"; do
    FILENAME="${PUBLISHER}.${EXTENSION}-${VERSION}.vsix"
    FILEPATH="${DOWNLOAD_DIR}/${FILENAME}"
    
    if [ -f "$FILEPATH" ]; then
        echo "[跳过] ${FILENAME} (已存在)"
        SUCCESS=$((SUCCESS + 1))
        continue
    fi
    
    URL="${BASE_URL}/${VERSION}/vspackage"
    echo -n "[下载] ${VERSION} ... "
    
    HTTP_CODE=$(curl -s -o "$FILEPATH" -w "%{http_code}" -L "$URL")
    
    if [ "$HTTP_CODE" = "200" ]; then
        SIZE=$(ls -lh "$FILEPATH" | awk '{print $5}')
        echo "成功 (${SIZE})"
        SUCCESS=$((SUCCESS + 1))
    else
        echo "失败 (HTTP ${HTTP_CODE})"
        rm -f "$FILEPATH"
        FAIL=$((FAIL + 1))
    fi
done

echo ""
echo "========================================="
echo " 完成: 成功 ${SUCCESS}, 失败 ${FAIL}"
echo " 文件位置: ${DOWNLOAD_DIR}/"
echo "========================================="
ls -lh "$DOWNLOAD_DIR/"
