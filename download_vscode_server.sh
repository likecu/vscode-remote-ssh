#!/bin/bash
# 下载 VS Code Server 离线包
# 适配 UOS 系统（x64 + arm64 双架构）
#
# 参数: 无
# 输出: vscode-server/ 目录下的 .tar.gz 文件

set -e

DOWNLOAD_DIR="./vscode-server"
mkdir -p "$DOWNLOAD_DIR"

# VS Code 1.95.x 各子版本
VERSIONS_95=(
    "1.95.3"
    "1.95.2"
    "1.95.1"
    "1.95.0"
)

# VS Code 1.104.x（如果也需要的话）
VERSIONS_104=(
    "1.104.2"
    "1.104.1"
    "1.104.0"
)

# 架构列表（UOS 可能是 x64 或 arm64）
ARCHS=(
    "server-linux-x64"
    "server-linux-arm64"
)

BASE_URL="https://update.code.visualstudio.com"

echo "========================================="
echo " VS Code Server 离线包下载器"
echo " 目标系统: UOS (x64 + arm64)"
echo "========================================="
echo ""

SUCCESS=0
FAIL=0

download_server() {
    local VERSION=$1
    local ARCH=$2
    local FILENAME="vscode-${ARCH}-${VERSION}.tar.gz"
    local FILEPATH="${DOWNLOAD_DIR}/${FILENAME}"

    if [ -f "$FILEPATH" ]; then
        echo "[跳过] ${FILENAME} (已存在)"
        SUCCESS=$((SUCCESS + 1))
        return
    fi

    echo -n "[下载] ${VERSION} ${ARCH} ... "
    HTTP_CODE=$(curl -s -o "$FILEPATH" -w "%{http_code}" -L --retry 2 --retry-delay 2 \
        "${BASE_URL}/${VERSION}/${ARCH}/stable")

    if [ "$HTTP_CODE" = "200" ]; then
        SIZE=$(ls -lh "$FILEPATH" | awk '{print $5}')
        echo "成功 (${SIZE})"
        SUCCESS=$((SUCCESS + 1))
    else
        echo "失败 (HTTP ${HTTP_CODE})"
        rm -f "$FILEPATH"
        FAIL=$((FAIL + 1))
    fi
    sleep 1
}

echo "--- VS Code 1.95.x ---"
for VER in "${VERSIONS_95[@]}"; do
    for ARCH in "${ARCHS[@]}"; do
        download_server "$VER" "$ARCH"
    done
done

echo ""
echo "--- VS Code 1.104.x ---"
for VER in "${VERSIONS_104[@]}"; do
    for ARCH in "${ARCHS[@]}"; do
        download_server "$VER" "$ARCH"
    done
done

echo ""
echo "========================================="
echo " 完成: 成功 ${SUCCESS}, 失败 ${FAIL}"
echo "========================================="
ls -lh "$DOWNLOAD_DIR/"
echo ""
echo "总大小:"
du -sh "$DOWNLOAD_DIR/"
