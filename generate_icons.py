from PIL import Image, ImageDraw, ImageFont
import os

# 创建应用图标 (512x512 PNG)
size = 512
img = Image.new('RGBA', (size, size), (15, 15, 35, 255))
draw = ImageDraw.Draw(img)

# 渐变背景
for y in range(size):
    r = int(15 + y/size * 20)
    g = int(15 + y/size * 10)
    b = int(35 + y/size * 30)
    for x in range(size):
        dist = ((x-size/2)**2 + (y-size/2)**2)**0.5
        if dist < size/2:
            alpha = 255
        else:
            alpha = 0
        if alpha:
            draw.point((x, y), (r, g, b, alpha))

# 圆形
draw.ellipse([20, 20, size-20, size-20], outline=(0, 210, 255, 200), width=8)

# 内部"SD"文字
try:
    font = ImageFont.truetype("arial.ttf", 200)
except:
    font = ImageFont.load_default()

# "S" 左侧蓝色
draw.text((size//2-130, size//2-80), "S", fill=(0, 210, 255, 255), font=font)
# "D" 右侧红色
draw.text((size//2+20, size//2-80), "D", fill=(255, 107, 107, 255), font=font)

# 火花装饰
import random
random.seed(42)
for _ in range(50):
    x = random.randint(40, size-40)
    y = random.randint(40, size-40)
    r = random.randint(2, 6)
    c = (255, random.randint(100, 255), 0, random.randint(100, 200))
    draw.ellipse([x-r, y-r, x+r, y+r], fill=c)

out_dir = os.path.dirname(__file__) or '.'
size = 512
img.save(os.path.join(out_dir, 'icon.png'))
print("✅ 图标已生成: icon.png")

# 同时生成 presplash
pre = Image.new('RGBA', (480, 800), (15, 15, 35, 255))
pre_draw = ImageDraw.Draw(pre)
pre_draw.text((120, 360), "街头对决", fill=(0, 210, 255, 200), font=font if font else ImageFont.load_default())
pre_draw.text((130, 440), "Street Duel", fill=(255, 107, 107, 200), font=font if font else ImageFont.load_default())
pre.save(os.path.join(out_dir, 'presplash.png'))
print("✅ 启动图已生成: presplash.png")
