#!/bin/bash
# 街头对决 APK 打包脚本
# 用法: bash build_apk.sh
# 需要: Docker (推荐) 或 Linux + buildozer

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
echo "=============================================="
echo "  🎮 街头对决 Street Duel - APK打包工具"
echo "=============================================="
echo ""

# 检测环境
check_env() {
    echo "[1/4] 检测环境..."

    if command -v docker &>/dev/null; then
        echo "  ✅ Docker 已安装"
        BUILD_MODE="docker"
    elif command -v buildozer &>/dev/null; then
        echo "  ✅ buildozer 已安装"
        BUILD_MODE="local"
    else
        echo "  ❌ 未检测到 Docker 或 buildozer"
        echo ""
        echo "  请选择一种方式继续:"
        echo "  1. 安装 Docker Desktop (推荐, Windows/Mac/Linux)"
        echo "  2. 在 Linux 上安装 buildozer"
        echo ""
        echo "  Docker安装: https://docs.docker.com/get-docker/"
        echo "  buildozer安装: pip install buildozer"
        exit 1
    fi
}

# 准备资源
prepare() {
    echo ""
    echo "[2/4] 检查项目文件..."
    
    cd "$SCRIPT_DIR"
    
    # 检查关键文件
    for f in main.py buildozer.spec icon.png presplash.png; do
        if [ ! -f "$f" ]; then
            echo "  ❌ 缺少文件: $f"
            exit 1
        fi
    done
    echo "  ✅ 所有文件就绪"
    
    # 确保目录存在
    mkdir -p bin
}

# Docker 打包 (推荐 - 无需安装Android SDK)
build_docker() {
    echo ""
    echo "[3/4] 使用 Docker 打包 APK..."
    echo "  (这需要下载约 2GB 的构建镜像，请确保网络畅通)"
    echo ""
    
    cd "$SCRIPT_DIR"
    
    # 使用开源 kivy/buildozer Docker 镜像
    docker run --rm \
        -v "$(pwd)":/home/user/hostcwd \
        -v "$(pwd)/bin":/home/user/hostcwd/bin \
        kivy/buildozer \
        -v android debug
    
    echo ""
    if [ -f bin/*.apk ]; then
        echo "  ✅ APK 打包完成!"
    else
        echo "  ❌ APK 打包失败，请检查错误信息"
        exit 1
    fi
}

# 本地打包 (Linux only)
build_local() {
    echo ""
    echo "[3/4] 使用本地 buildozer 打包 APK..."
    echo "  (首次运行会下载 Android SDK/NDK，约 2-3GB)"
    echo ""
    
    cd "$SCRIPT_DIR"
    buildozer android debug
    
    if [ -f bin/*.apk ]; then
        echo "  ✅ APK 打包完成!"
    else
        echo "  ❌ APK 打包失败"
        exit 1
    fi
}

# 完成
finish() {
    echo ""
    echo "[4/4] 查找 APK 文件..."
    echo ""
    
    cd "$SCRIPT_DIR"
    APK=$(ls -t bin/*.apk 2>/dev/null | head -1)
    if [ -n "$APK" ]; then
        SIZE=$(ls -lh "$APK" | awk '{print $5}')
        echo "  📦 APK: $(basename "$APK")"
        echo "  大小: $SIZE"
        echo ""
        echo "=============================================="
        echo "  🎉 打包成功!"
        echo ""
        echo "  传输到手机:"
        echo "  1. 用数据线连接手机，复制 APK 到手机"
        echo "  2. 或用微信/AirDrop 传送"
        echo "  3. 在手机上打开APK安装"
        echo ""
        echo "  注意: 安装前请在手机设置中开启"
        echo "   \"允许安装未知来源应用\""
        echo "=============================================="
    else
        echo "  ⚠️ 未找到 APK 文件"
        echo "  请检查 bin/ 目录或查看 buildozer 输出"
    fi
}

# 执行
check_env
prepare

if [ "$BUILD_MODE" = "docker" ]; then
    build_docker
else
    build_local
fi

finish
