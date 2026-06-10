"""
街头对决 (Street Duel) — 双人PVP格斗游戏
同屏对战，支持键盘/触屏
Android打包: buildozer android debug

操作说明:
  Player1(左): A/D=移动, W=跳跃, S=拳击, A+S=踢, W+S=必杀技
  Player2(右): ←/→=移动, ↑=跳跃, ↓=拳击, ←+↓=踢, ↑+↓=必杀技
  触屏: 屏幕左侧/右侧各有一组虚拟按键
"""
import kivy
kivy.require('2.0.0')
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, Ellipse, Line, PushMatrix, Translate, PopMatrix
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.utils import get_color_from_hex
from kivy.config import Config
import random
import math

# ========================= 窗口 & 平台检测 =========================
try:
    import android  # 在Android上自动全屏
    Config.set('graphics', 'fullscreen', 'auto')
    Config.set('graphics', 'resizable', False)
    Config.write()
except ImportError:
    Window.size = (400, 720)
    Window.top = 50
    Window.left = 50

# ========================= 颜色系统 =========================
COLORS = {
    'bg':        get_color_from_hex('#0f0f23'),
    'bg_mid':    get_color_from_hex('#1a1a3e'),
    'ground':    get_color_from_hex('#16213e'),
    'ground_top':get_color_from_hex('#00d4ff'),
    'accent':    get_color_from_hex('#e94560'),
    'p1':        get_color_from_hex('#00d2ff'),
    'p1_dim':    get_color_from_hex('#006688'),
    'p2':        get_color_from_hex('#ff6b6b'),
    'p2_dim':    get_color_from_hex('#883333'),
    'hp_green':  get_color_from_hex('#2ecc71'),
    'hp_yellow': get_color_from_hex('#f1c40f'),
    'hp_red':    get_color_from_hex('#e74c3c'),
    'white':     (1, 1, 1, 1),
    'gold':      get_color_from_hex('#f1c40f'),
    'shadow':    get_color_from_hex('#050510'),
    'transp':    (0, 0, 0, 0),
}

# ========================= 物理常量 =========================
GRAVITY = 0.55
FRICTION = 0.88
GROUND_Y = 90
P_W = 36
P_H = 56
WALL_LEFT = 5
WALL_RIGHT = lambda: Window.width - 5

HP_MAX = 100
EN_MAX = 100
EN_REGEN = 0.15
EN_PER_HIT = 12

# 攻击数据
ATK_DATA = {
    'punch':  {'damage': 7,  'range': 45, 'frames': 12, 'en_cost': 0,   'knockback': 6},
    'kick':   {'damage': 12, 'range': 55, 'frames': 18, 'en_cost': 12, 'knockback': 9},
    'special':{'damage': 20, 'range': 70, 'frames': 28, 'en_cost': 30, 'knockback': 14},
    'rush':   {'damage': 4,  'range': 40, 'frames': 6,  'en_cost': 0,  'knockback': 3},
}
HIT_ADVANCE_FRAME = 0.35  # 攻击判定开始的帧比例


class Fighter:
    """格斗者"""
    _id_counter = 0

    def __init__(self, x, y, color, name, side='left'):
        Fighter._id_counter += 1
        self.uid = Fighter._id_counter
        self.x = x
        self.y = y
        self.vx = 0.0
        self.vy = 0.0
        self.color = color
        self.name = name
        self.side = side
        self.facing = 1 if side == 'left' else -1
        
        self.hp = HP_MAX
        self.energy = EN_MAX
        self.on_ground = False
        
        # 攻击状态
        self.attacking = False
        self.atk_type = None
        self.atk_timer = 0
        self.atk_cd = 0
        self.has_hit = False
        
        # 受伤/硬直
        self.hit_flash = 0
        self.stun = 0
        self.blocking = False
        
        # 连击
        self.combo = 0
        self.combo_timer = 0
        
        # 动画
        self.walk_frame = 0
        self.walk_timer = 0

    def attack(self, atype):
        if self.attacking or self.stun > 0 or self.atk_cd > 0:
            return False
        cost = ATK_DATA[atype]['en_cost']
        if self.energy < cost:
            return False
        self.energy -= cost
        self.attacking = True
        self.atk_type = atype
        self.atk_timer = ATK_DATA[atype]['frames']
        self.has_hit = False
        return True

    def get_hitbox(self):
        if not self.attacking or not self.atk_type:
            return None
        ad = ATK_DATA[self.atk_type]
        progress = 1.0 - self.atk_timer / ad['frames']
        if progress < HIT_ADVANCE_FRAME:
            return None
        cx = self.x + P_W/2 + self.facing * (P_W/2 + ad['range']/2)
        cy = self.y + P_H * 0.5
        hw = ad['range'] * (0.6 + progress * 0.4)
        hh = P_H * 0.6
        return (cx - hw/2, cy - hh/2, hw, hh, ad['damage'], ad['knockback'], self.atk_type)

    def take_dmg(self, damage, knockback, from_x):
        if self.blocking and abs(from_x - self.x) < 150:
            dmg = max(1, int(damage * 0.2))
            self.vx = self.facing * 2
        else:
            dmg = damage
            self.vx = self.facing * knockback
            self.vy = 5
            self.stun = 12
            self.hit_flash = 10
        self.hp = max(0, self.hp - dmg)
        self.combo = 0
        self.combo_timer = 0
        return dmg

    def update(self):
        if not self.on_ground:
            self.vy -= GRAVITY
        self.vx *= FRICTION
        if abs(self.vx) < 0.3:
            self.vx = 0
        self.x += self.vx
        self.y += self.vy

        # 地面
        if self.y <= GROUND_Y:
            self.y = GROUND_Y
            self.vy = 0
            self.on_ground = True

        # 墙壁
        self.x = max(WALL_LEFT, min(WALL_RIGHT() - P_W, self.x))

        # 攻击计时
        if self.attacking:
            self.atk_timer -= 1
            if self.atk_timer <= 0:
                self.attacking = False
                self.atk_type = None
                self.atk_cd = 4
        if self.atk_cd > 0:
            self.atk_cd -= 1
        if self.stun > 0:
            self.stun -= 1
        if self.hit_flash > 0:
            self.hit_flash -= 1

        # 能量回复
        if self.energy < EN_MAX:
            self.energy = min(EN_MAX, self.energy + EN_REGEN)

        # 连击超时
        if self.combo_timer > 0:
            self.combo_timer -= 1
            if self.combo_timer == 0:
                self.combo = 0

    def draw(self, canvas):
        with canvas:
            # 阴影
            Color(*COLORS['shadow'], 0.5)
            Ellipse(pos=(self.x-4, self.y-4), size=(P_W+8, 10))

            # 身体主色
            if self.hit_flash > 0 and self.hit_flash % 2 == 0:
                Color(1, 1, 1, 1)
            elif self.blocking:
                Color(*COLORS['gold'], 0.9)
            else:
                Color(*self.color, 1)

            bx, by = self.x, self.y

            # 躯干
            rect_w = P_W
            rect_h = P_H - 18
            Rectangle(pos=(bx, by+18), size=(rect_w, rect_h))

            # 头部
            head_r = 10
            cx = bx + P_W/2
            cy = by + P_H - 5
            Ellipse(pos=(cx-head_r, cy-head_r), size=(head_r*2, head_r*2))

            # 眼睛
            Color(1, 1, 1, 1)
            if self.facing == 1:
                ex = cx + 3
            else:
                ex = cx - 5
            Ellipse(pos=(ex, cy-2), size=(3, 3))

            # 腿部（简单）
            Color(*self.color, 0.8)
            if abs(self.vx) > 0.5 and self.on_ground:
                self.walk_timer += 1
                if self.walk_timer > 6:
                    self.walk_timer = 0
                    self.walk_frame ^= 1
            leg_off = 4 if self.walk_frame else -4
            Rectangle(pos=(bx+5, by), size=(8, 18))
            Rectangle(pos=(bx+P_W-13, by), size=(8, 18))

            # 手臂（攻击时延伸）
            arm_x = bx + P_W/2 + self.facing * (8 if self.attacking else 5)
            arm_y = by + 30
            Color(*self.color, 0.7)
            Rectangle(pos=(arm_x-3, arm_y-12), size=(6, 14))

            # --- 攻击特效 ---
            if self.attacking:
                ad = ATK_DATA.get(self.atk_type, ATK_DATA['punch'])
                progress = 1 - self.atk_timer / ad['frames']
                fx = bx + P_W/2 + self.facing * (P_W/2 + progress * ad['range'])

                if self.atk_type == 'punch':
                    Color(*COLORS['accent'], 0.8)
                    Ellipse(pos=(fx-5, by+25), size=(10, 10))
                    Color(1,1,1,0.3)
                    Line(circle=(fx+self.facing*4, by+30, 12), width=1.5)

                elif self.atk_type == 'kick':
                    Color(*COLORS['gold'], 0.8)
                    Rectangle(pos=(fx-6, by+8), size=(18, 8))
                    Color(1,1,1,0.3)
                    Line(circle=(fx+self.facing*6, by+12, 14), width=1.5)

                elif self.atk_type == 'special':
                    wave_dist = (progress - HIT_ADVANCE_FRAME) * 180
                    wx = bx + P_W/2 + self.facing * (P_W/2 + wave_dist)
                    ws = 15 + progress * 25
                    alpha = max(0.0, 1 - progress * 1.3)
                    Color(1, 0.3, 0.3, alpha*0.6)
                    Line(circle=(wx, by+P_H/2, ws), width=3)
                    Color(1, 0.8, 0.2, alpha*0.4)
                    Line(circle=(wx, by+P_H/2, ws*0.6), width=2)

            # 格挡光环
            if self.blocking:
                Color(0.3, 0.8, 1, 0.15)
                Line(circle=(cx, by+P_H/2, 36), width=2)
                Line(circle=(cx, by+P_H/2, 32), width=1)

            # 连击显示
            if self.combo >= 2:
                Color(*COLORS['gold'], 0.6)
                Line(circle=(cx, by+P_H+8, 6 + self.combo*2), width=1.5)


class Particle:
    def __init__(self, x, y, r, g, b, vx, vy, size, life):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.color = (r, g, b)
        self.size = size
        self.life = life
        self.max_life = life

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy -= 0.15
        self.life -= 1
        return self.life > 0

    def draw(self, canvas):
        a = self.life / self.max_life
        with canvas:
            Color(*self.color, a)
            Ellipse(pos=(self.x-self.size/2, self.y-self.size/2), size=(self.size, self.size))


class GameWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.p1 = Fighter(60, GROUND_Y, COLORS['p1'], "玩家1", 'left')
        self.p2 = Fighter(Window.width-96, GROUND_Y, COLORS['p2'], "玩家2", 'right')
        self.particles = []
        self.shake = 0
        self.state = 'playing'  # playing | ko | restart
        self.winner = None
        self.ko_timer = 0
        self.round = 1
        self.keys = set()

        # 触屏状态
        self.touch = {}  # {touch_id: {side, action...}}

        # 文本标签
        self.p1_label = Label(text='P1', font_size=12, color=COLORS['p1'],
                              pos=(20, Window.height-60), size_hint=(None,None), size=(40,20))
        self.p2_label = Label(text='P2', font_size=12, color=COLORS['p2'],
                              pos=(Window.width-60, Window.height-60), size_hint=(None,None), size=(40,20))
        self.ko_label = Label(text='', font_size=72, bold=True,
                              pos=(Window.width/2-150, Window.height/2-50), size_hint=(None,None), size=(300,100))
        self.add_widget(self.p1_label)
        self.add_widget(self.p2_label)
        self.add_widget(self.ko_label)

        Clock.schedule_interval(self.update, 1/60.0)

    def spawn(self, x, y, r, g, b, count=12, spread=3):
        for _ in range(count):
            vx = random.uniform(-spread, spread)
            vy = random.uniform(-spread, spread)
            s = random.uniform(2, 5)
            life = random.randint(8, 20)
            self.particles.append(Particle(x, y, r, g, b, vx, vy, s, life))

    def check_hit(self, attacker, defender):
        if attacker.has_hit:
            return
        hb = attacker.get_hitbox()
        if hb is None:
            return
        hx, hy, hw, hh, dmg, kb, atk = hb
        dx, dy = defender.x, defender.y
        if (hx < dx + P_W and hx + hw > dx and
            hy < dy + P_H and hy + hh > dy):
            attacker.has_hit = True

            # 暴击加成
            if attacker.combo >= 3:
                dmg = int(dmg * 1.4)

            real_dmg = defender.take_dmg(dmg, kb, attacker.x)
            attacker.combo += 1
            attacker.combo_timer = 45

            # 特效
            hit_x = attacker.x + P_W/2 + attacker.facing * P_W/2
            hit_y = defender.y + P_H/2
            if atk == 'special':
                self.spawn(hit_x, hit_y, 1, 0.3, 0.3, 22, 5)
                self.spawn(hit_x, hit_y, 1, 0.8, 0.2, 12, 3)
                self.shake = 8
            elif atk == 'kick':
                self.spawn(hit_x, hit_y, 1, 0.8, 0, 10, 4)
                self.shake = 4
            else:
                self.spawn(hit_x, hit_y, 1, 1, 1, 6, 3)
                self.shake = 3

            attacker.energy = min(EN_MAX, attacker.energy + EN_PER_HIT)

            if defender.hp <= 0:
                self.state = 'ko'
                self.winner = attacker
                self.ko_timer = 150
                self.spawn(defender.x+P_W/2, defender.y+P_H/2, 1, 0.7, 0, 35, 6)
                self.spawn(defender.x+P_W/2, defender.y+P_H/2, 1, 0.2, 0.2, 25, 4)

    def update(self, dt):
        if self.state == 'ko':
            self.ko_timer -= 1
            if self.ko_timer <= 0:
                self.state = 'restart'
                self.ko_label.text = '按R重新开局'
                self.ko_label.font_size = 28
                self.ko_label.color = COLORS['gold']
                self.ko_label.pos = (Window.width/2-120, Window.height/2-20)
            # 继续更新粒子
            self.particles = [p for p in self.particles if p.update()]
            self.p1.update()
            self.p2.update()
            return

        # 自动面向对手
        if self.p1.x < self.p2.x:
            self.p1.facing = 1
            self.p2.facing = -1
        else:
            self.p1.facing = -1
            self.p2.facing = 1

        # ---- 键盘控制 ----
        # P1: A/D 移动, W 跳跃, S 拳, A+S=踢, W+S=必杀
        if 'a' in self.keys:
            self.p1.vx = max(self.p1.vx - 2.5, -7)
        if 'd' in self.keys:
            self.p1.vx = min(self.p1.vx + 2.5, 7)
        if 'w' in self.keys and self.p1.on_ground and self.p1.stun == 0:
            self.p1.vy = 13
            self.p1.on_ground = False
        # P1 攻击
        if 's' in self.keys and self.p1.stun == 0:
            if 'a' in self.keys or 'd' in self.keys:
                self.p1.attack('rush')
            elif 'w' in self.keys:
                self.p1.attack('special')
            else:
                self.p1.attack('punch')

        # P2: 方向键
        if 'left' in self.keys:
            self.p2.vx = max(self.p2.vx - 2.5, -7)
        if 'right' in self.keys:
            self.p2.vx = min(self.p2.vx + 2.5, 7)
        if 'up' in self.keys and self.p2.on_ground and self.p2.stun == 0:
            self.p2.vy = 13
            self.p2.on_ground = False
        if 'down' in self.keys and self.p2.stun == 0:
            if 'left' in self.keys or 'right' in self.keys:
                self.p2.attack('rush')
            elif 'up' in self.keys:
                self.p2.attack('special')
            else:
                self.p2.attack('punch')

        # ---- 触屏控制 ----
        for tid, t in self.touch.items():
            if t['side'] == 'left':
                if t.get('move_left'):
                    self.p1.vx = max(self.p1.vx - 2.5, -7)
                if t.get('move_right'):
                    self.p1.vx = min(self.p1.vx + 2.5, 7)
                if t.get('jump') and self.p1.on_ground and self.p1.stun == 0:
                    self.p1.vy = 13
                    self.p1.on_ground = False
                if t.get('atk') and self.p1.stun == 0:
                    self.p1.attack('punch')
                if t.get('kick') and self.p1.stun == 0:
                    self.p1.attack('kick')
                if t.get('special') and self.p1.stun == 0:
                    self.p1.attack('special')
                if t.get('block'):
                    self.p1.blocking = True
                else:
                    self.p1.blocking = False

            elif t['side'] == 'right':
                if t.get('move_left'):
                    self.p2.vx = max(self.p2.vx - 2.5, -7)
                if t.get('move_right'):
                    self.p2.vx = min(self.p2.vx + 2.5, 7)
                if t.get('jump') and self.p2.on_ground and self.p2.stun == 0:
                    self.p2.vy = 13
                    self.p2.on_ground = False
                if t.get('atk') and self.p2.stun == 0:
                    self.p2.attack('punch')
                if t.get('kick') and self.p2.stun == 0:
                    self.p2.attack('kick')
                if t.get('special') and self.p2.stun == 0:
                    self.p2.attack('special')
                if t.get('block'):
                    self.p2.blocking = True
                else:
                    self.p2.blocking = False

        # 碰撞（防止重叠）
        if (self.p1.x < self.p2.x + P_W and
            self.p1.x + P_W > self.p2.x):
            if self.p1.x <= self.p2.x:
                self.p1.x = self.p2.x - P_W
            else:
                self.p2.x = self.p1.x + P_W

        # 更新
        self.p1.update()
        self.p2.update()

        # 攻击判定
        self.check_hit(self.p1, self.p2)
        self.check_hit(self.p2, self.p1)

        # 粒子
        self.particles = [p for p in self.particles if p.update()]

        if self.shake > 0:
            self.shake -= 1

    def draw_bg(self, canvas):
        with canvas:
            # 深色渐变背景
            Color(*COLORS['bg'], 1)
            Rectangle(pos=(0, 0), size=(Window.width, Window.height))

            # 装饰线
            Color(0.1, 0.1, 0.25, 0.5)
            for i in range(0, Window.width, 40):
                h = random.randint(15, 60) if i < 40 else 0
                Rectangle(pos=(i, GROUND_Y - h), size=(20, h))

            # 地面
            Color(*COLORS['ground'], 1)
            Rectangle(pos=(0, 0), size=(Window.width, GROUND_Y))

            # 地面顶部高光
            Color(*COLORS['ground_top'], 0.15)
            Rectangle(pos=(0, GROUND_Y-2), size=(Window.width, 2))

            # 网格线
            Color(0.15, 0.15, 0.3, 0.15)
            for x in range(0, Window.width, 50):
                Line(points=[x, 0, x, GROUND_Y], width=0.5)

            # 场地标签
            Color(*COLORS['white'], 0.08)
            Label(text='=== STREET DUEL ===', font_size=10,
                  pos=(Window.width/2-80, GROUND_Y/2-8),
                  color=(1,1,1,0.15), size_hint=(None,None), size=(160,16))

    def draw_hud(self, canvas):
        with canvas:
            # ---- P1 血条 (左上) ----
            hx1, hy1 = 8, 12
            hw, hh = 155, 14
            Color(0.15, 0.15, 0.2, 0.9)
            Rectangle(pos=(hx1, hy1), size=(hw, hh))
            Color(0.3, 0.3, 0.4, 0.5)
            Line(rectangle=(hx1, hy1, hw, hh), width=1)

            ratio1 = self.p1.hp / HP_MAX
            if ratio1 > 0.5:
                c = COLORS['p1']
            elif ratio1 > 0.25:
                c = COLORS['gold']
            else:
                c = COLORS['hp_red']
            Color(*c, 1)
            Rectangle(pos=(hx1, hy1), size=(hw * ratio1, hh))

            # ---- P2 血条 (右上) ----
            hx2 = Window.width - 8 - hw
            Color(0.15, 0.15, 0.2, 0.9)
            Rectangle(pos=(hx2, hy1), size=(hw, hh))
            Color(0.3, 0.3, 0.4, 0.5)
            Line(rectangle=(hx2, hy1, hw, hh), width=1)

            ratio2 = self.p2.hp / HP_MAX
            if ratio2 > 0.5:
                c = COLORS['p2']
            elif ratio2 > 0.25:
                c = COLORS['gold']
            else:
                c = COLORS['hp_red']
            Color(*c, 1)
            Rectangle(pos=(hx2 + hw * (1 - ratio2), hy1), size=(hw * ratio2, hh))

            # 中心VS
            cx = Window.width/2
            Color(*COLORS['gold'], 0.7)
            Rectangle(pos=(cx-16, 8), size=(32, 20))

            # ---- 能量条 ----
            Color(0.2, 0.2, 0.3, 0.5)
            Rectangle(pos=(hx1, hy1+hh+3), size=(hw, 5))
            Color(*COLORS['p1'], 0.7)
            Rectangle(pos=(hx1, hy1+hh+3), size=(hw * (self.p1.energy/EN_MAX), 5))

            Color(0.2, 0.2, 0.3, 0.5)
            Rectangle(pos=(hx2, hy1+hh+3), size=(hw, 5))
            Color(*COLORS['p2'], 0.7)
            Rectangle(pos=(hx2, hy1+hh+3), size=(hw * (self.p2.energy/EN_MAX), 5))

    def draw_touch_btns(self, canvas):
        """绘制触屏按钮"""
        bw, bh = 44, 44
        a = 0.3

        # ===== 左侧玩家1 =====
        lx = 10
        ly = 120

        with canvas:
            # 方向区
            Color(0.2, 0.6, 1, a)
            # 左
            Rectangle(pos=(lx, ly+5), size=(bw, bh))
            # 右
            Rectangle(pos=(lx+bw+4, ly+5), size=(bw, bh))
            # 上(跳)
            Rectangle(pos=(lx+bw//2, ly+bh+8), size=(bw, bh))

            # 攻击区 (左下)
            Color(1, 0.3, 0.3, a)
            Rectangle(pos=(lx, ly-bh-6), size=(bw, bh))       # 拳
            Rectangle(pos=(lx+bw+4, ly-bh-6), size=(bw, bh))  # 踢
            Color(1, 0.7, 0, a)
            Rectangle(pos=(lx+bw//2, ly-bh-bh-10), size=(bw, bh))  # 必杀

        # ===== 右侧玩家2 =====
        rx = Window.width - 10 - bw*2 - 4
        ry = 120

        with canvas:
            Color(1, 0.3, 0.3, a)
            # 左
            Rectangle(pos=(rx, ry+5), size=(bw, bh))
            # 右
            Rectangle(pos=(rx+bw+4, ry+5), size=(bw, bh))
            # 上(跳)
            Color(1, 0.5, 0, a)
            Rectangle(pos=(rx+bw//2, ry+bh+8), size=(bw, bh))

            # 攻击区 (右下)
            Color(1, 0.3, 0.3, a)
            Rectangle(pos=(rx, ry-bh-6), size=(bw, bh))       # 拳
            Rectangle(pos=(rx+bw+4, ry-bh-6), size=(bw, bh))  # 踢
            Color(1, 0.7, 0, a)
            Rectangle(pos=(rx+bw//2, ry-bh-bh-10), size=(bw, bh))  # 必杀

    # ======================== 触屏事件 ========================
    def on_touch_down(self, touch):
        # 判断触摸区域
        bw, bh = 44, 44
        gap = 4
        half = Window.width / 2

        if touch.x < half:
            side = 'left'
            bx = 10
            by = 120
        else:
            side = 'right'
            bx = Window.width - 10 - bw*2 - gap
            by = 120

        t = {'side': side, 'move_left': False, 'move_right': False,
             'jump': False, 'atk': False, 'kick': False, 'special': False,
             'block': False}

        # 判断具体按了什么
        rel_x = touch.x - bx
        rel_y = touch.y - by

        # ===== 方向区 =====
        if -bw <= rel_y <= bh*2+8:  # y在方向区范围
            if 0 <= rel_x <= bw:  # 左
                t['move_left'] = True
            elif bw+gap <= rel_x <= bw+gap+bw:  # 右
                t['move_right'] = True
        if bh+8 <= rel_y <= bh+8+bh:  # 跳
            rel_x_jump = touch.x - (bx + bw//2)
            if 0 <= rel_x_jump <= bw:
                t['jump'] = True

        # ===== 攻击区 =====
        if -bh-6 <= rel_y <= 0:  # 拳击行
            if 0 <= rel_x <= bw:
                t['atk'] = True
            elif bw+gap <= rel_x <= bw+gap+bw:
                t['kick'] = True
        if -bh*2-10 <= rel_y <= -bh-10:  # 必杀
            rel_x_spec = touch.x - (bx + bw//2)
            if 0 <= rel_x_spec <= bw:
                t['special'] = True

        # 格挡: 点击角色区域
        if side == 'left' and self.p1.x <= touch.x <= self.p1.x+P_W and self.p1.y <= touch.y <= self.p1.y+P_H:
            t['block'] = True
        if side == 'right' and self.p2.x <= touch.x <= self.p2.x+P_W and self.p2.y <= touch.y <= self.p2.y+P_H:
            t['block'] = True

        self.touch[touch.uid] = t
        return True

    def on_touch_move(self, touch):
        if touch.uid not in self.touch:
            return
        t = self.touch[touch.uid]
        bw, bh = 44, 44
        gap = 4

        if t['side'] == 'left':
            bx = 10
            by = 120
        else:
            bx = Window.width - 10 - bw*2 - gap
            by = 120

        rel_x = touch.x - bx
        rel_y = touch.y - by

        t['move_left'] = False
        t['move_right'] = False
        t['jump'] = False
        t['atk'] = False
        t['kick'] = False
        t['special'] = False

        if -bw <= rel_y <= bh*2+8:
            if 0 <= rel_x <= bw:
                t['move_left'] = True
            elif bw+gap <= rel_x <= bw+gap+bw:
                t['move_right'] = True
        if bh+8 <= rel_y <= bh+8+bh:
            if 0 <= touch.x - (bx + bw//2) <= bw:
                t['jump'] = True
        if -bh-6 <= rel_y <= 0:
            if 0 <= rel_x <= bw:
                t['atk'] = True
            elif bw+gap <= rel_x <= bw+gap+bw:
                t['kick'] = True
        if -bh*2-10 <= rel_y <= -bh-10:
            if 0 <= touch.x - (bx + bw//2) <= bw:
                t['special'] = True

        return True

    def on_touch_up(self, touch):
        if touch.uid in self.touch:
            del self.touch[touch.uid]
        # 停止格挡
        if touch.uid in getattr(self, '_blocking_ids', set()):
            pass
        return True

    # ======================== 键盘事件 ========================
    def on_key_down(self, win, key, scancode, text, modifiers):
        k = key.lower() if isinstance(key, str) else scancode
        if k in ('a','d','w','s','left','right','up','down','q','e'):
            self.keys.add(k)
        # 重启
        if k == 'r' and self.state == 'restart':
            self.reset_game()

    def on_key_up(self, win, key, scancode):
        k = key.lower() if isinstance(key, str) else scancode
        self.keys.discard(k)
        self.keys.discard(key)  # 兼容

    def reset_game(self):
        self.p1 = Fighter(60, GROUND_Y, COLORS['p1'], "玩家1", 'left')
        self.p2 = Fighter(Window.width-96, GROUND_Y, COLORS['p2'], "玩家2", 'right')
        self.particles = []
        self.state = 'playing'
        self.winner = None
        self.round += 1
        self.ko_label.text = ''
        self.keys.clear()


class StreetDuelApp(App):
    def build(self):
        self.title = '街头对决 - Street Duel'
        from kivy.core.window import Window

        layout = FloatLayout()
        self.game = GameWidget()
        layout.add_widget(self.game)

        Window.bind(on_key_down=self.game.on_key_down)
        Window.bind(on_key_up=self.game.on_key_up)

        Clock.schedule_interval(self.render, 1/60.0)
        return layout

    def render(self, dt):
        game = self.game
        canvas = self.root.canvas
        canvas.clear()

        with canvas:
            sx = random.randint(-2,2) if game.shake > 0 else 0
            sy = random.randint(-1,1) if game.shake > 0 else 0
            if sx or sy:
                PushMatrix()
                Translate(sx, sy)

            game.draw_bg(canvas)

            for p in game.particles:
                p.draw(canvas)

            # 绘制角色
            game.p1.draw(canvas)
            game.p2.draw(canvas)

            game.draw_hud(canvas)

            if not GameWidget._touch_platform:
                game.draw_touch_btns(canvas)

            if game.state == 'ko':
                # 暗色遮罩
                Color(0, 0, 0, 0.55)
                Rectangle(pos=(0, 0), size=(Window.width, Window.height))
                # 更新KO标签文字
                wname = game.winner.name if game.winner else "?"
                game.ko_label.text = f'{wname} WIN!'
                game.ko_label.font_size = 56
                game.ko_label.color = COLORS['gold']
                game.ko_label.pos = (Window.width/2-150, Window.height/2-40)
                game.ko_label.size = (300, 80)

            if sx or sy:
                PopMatrix()


if __name__ == '__main__':
    # 检测平台
    try:
        import android
        GameWidget._touch_platform = True
    except:
        GameWidget._touch_platform = False
    StreetDuelApp().run()
