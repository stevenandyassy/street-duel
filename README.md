# 街头对决 Street Duel — PVP格斗游戏

同屏双人实时对战格斗游戏，基于Kivy跨平台框架开发。

## 快速打包APK

### 方式一：GitHub Actions（推荐，最简单）

1. 在GitHub上创建一个新仓库
2. 上传所有文件：
```
git init
git add .
git commit -m "街头对决初始版本"
git remote add origin https://github.com/你的用户名/street-duel.git
git push -u origin main
```
3. 在GitHub仓库页面点击 **Actions** → **Build Android APK** → **Run workflow**
4. 等待约30-45分钟，下载APK

### 方式二：Docker（如果在Linux/Mac环境）

```bash
git clone <你的仓库>
cd street-duel
docker run --rm -v "$(pwd):/home/user/hostcwd" kivy/buildozer -v android debug
```

### 方式三：手动安装（Linux环境）

```bash
pip install buildozer cython
buildozer android debug
```

## 操作说明

| 操作 | 玩家1(蓝) | 玩家2(红) |
|------|-----------|-----------|
| 左移 | A | ← |
| 右移 | D | → |
| 跳跃 | W | ↑ |
| 拳击 | S | ↓ |
| 冲刺拳 | 移动+S | 移动+↓ |
| 踢击 | W+S | ↑+↓ |
| 必杀技 | A/S同时 + S | ←/→同时 + ↓ |

触屏版：手机左右两侧各有虚拟按钮
