import pygame
import sys
import math
import random
import time
from config import *

# ====================== 单位类 ======================
class Unit:
 def __init__(self, unit_type, is_player, x, y, level=1, hp_mult=1.0):
 self.unit_type = unit_type
 self.is_player = is_player
 self.x = x
 self.y = y
 self.level = level
 self.hp_mult = hp_mult

 if is_player:
 c = PLAYER_UNIT_CONFIG[unit_type]
 self.max_hp = c["hp"] + int(c["hp"] * (c["cost"] * 0.01) * (level - 1))
 self.attack = c["attack"] + int(c["attack"] * (c["cost"] * 0.01) * (level - 1))
 self.attack_freq = c["attack_freq"]
 self.move_speed = c["move_speed"]
 self.radius = c["radius"]
 self.attack_type = c["attack_type"]
 self.attack_range = c["range"]
 self.population_value = c["cost"] / c["count"]
 self.aoe_radius = c.get("aoe_radius", 0)
 self.charge_used = False
 self.charge_animation = False
 self.charge_animation_time = 0
 else:
 c = ENEMY_UNIT_CONFIG[unit_type]
 self.max_hp = int(c["hp"] * hp_mult)
 self.attack = c["attack"]
 self.attack_freq = c["attack_freq"]
 self.move_speed = c["move_speed"]
 self.radius = c["radius"]
 self.attack_type = c["attack_type"]
 self.attack_range = c["range"]
 self.aoe_chance = c.get("aoe_chance", 0)
 self.aoe_radius = c.get("aoe_radius", 0)
 self.aoe_damage = c.get("aoe_damage", 0)

 self.hp = self.max_hp
 self.last_attack = 0
 self.target = None

 def draw(self, surface):
 r = int(self.radius)
 if self.is_player:
 pygame.draw.circle(surface, GREEN, (int(self.x), int(self.y)), r)
 pygame.draw.circle(surface, BLACK, (int(self.x), int(self.y)), r, 1)
 if self.charge_animation and self.unit_type == "骑士":
 alpha_surf = pygame.Surface((300, 300), pygame.SRCALPHA)
 alpha_surf.set_alpha(80)
 start_angle = math.radians(202.5)
 end_angle = math.radians(337.5)
 pygame.draw.arc(alpha_surf, ORANGE, (0, 0, 300, 300), start_angle, end_angle, 2)
 pygame.draw.polygon(alpha_surf, (*ORANGE, 50), [
 (150, 150),
 (150 + 150*math.cos(start_angle), 150 + 150*math.sin(start_angle)),
 (150 + 150*math.cos(end_angle), 150 + 150*math.sin(end_angle))
 ])
 surface.blit(alpha_surf, (self.x - 150, self.y - 150))
 else:
 pygame.draw.rect(surface, RED, (self.x - r, self.y - r, r*2, r*2))
 pygame.draw.rect(surface, BLACK, (self.x - r, self.y - r, r*2, r*2), 1)

 txt = pygame.font.SysFont(["SimHei", "Arial"], 18).render(self.unit_type[:2], True, BLACK)
 surface.blit(txt, txt.get_rect(center=(self.x, self.y)))

 hpw = r * 2
 hph = 2
 if hpw > 0:
 pygame.draw.rect(surface, RED, (self.x - hpw//2, self.y - r - 3, hpw, hph))
 pygame.draw.rect(surface, GREEN, (self.x - hpw//2, self.y - r - 3, hpw*(self.hp/self.max_hp), hph))

 def take_damage(self, damage, attacker=None):
 if self.is_player and self.unit_type == "战士" and attacker is not None and attacker.unit_type == "猎头人":
 damage = int(damage * 0.25)
 self.hp -= damage
 if self.hp < 0:
 self.hp = 0

 def is_dead(self):
 return self.hp <= 0

 def get_distance(self, tx, ty):
 return math.hypot(self.x - tx, self.y - ty)

 def update_charge_animation(self):
 if self.charge_animation:
 self.charge_animation_time -= 0.05
 if self.charge_animation_time <= 0:
 self.charge_animation = False

# ====================== 卡牌类 ======================
class Card:
 def __init__(self, unit_type):
 self.unit_type = unit_type
 cfg = PLAYER_UNIT_CONFIG[unit_type]
 self.cost = cfg["cost"]
 self.cd = cfg["cool_down"]
 self.level = cfg["level"]
 self.last_use = -9999

 def is_ready(self):
 return time.time() - self.last_use >= self.cd

 def use(self):
 self.last_use = time.time()
 self.level += 1
 PLAYER_UNIT_CONFIG[self.unit_type]["level"] = self.level

 def draw(self, surface, x, y, w, h, can_afford):
 ready = self.is_ready()
 color = LIGHT_BLUE if ready else GRAY
 pygame.draw.rect(surface, color, (x, y, w, h))
 pygame.draw.rect(surface, BLACK, (x, y, w, h), 2)
 tx, ty = x + 10, y + 10
 t_color = BLACK if (ready and can_afford) else GRAY
 font = pygame.font.SysFont(["SimHei", "Arial"], 22)
 name = font.render(self.unit_type, True, t_color)
 surface.blit(name, (tx, ty))
 ty += 28
 cost = font.render(f"费用:{self.cost}", True, t_color)
 surface.blit(cost, (tx, ty))
 ty += 24
 lv = font.render(f"Lv{self.level}", True, t_color)
 surface.blit(lv, (tx, ty))
 if not ready:
 remain = self.cd - (time.time() - self.last_use)
 rt = font.render(f"{max(0, round(remain))}s", True, RED)
 surface.blit(rt, (x + w - 40, y + h//2))
 self.rect = pygame.Rect(x, y, w, h)

# ====================== 游戏主类 ======================
class Game:
 def __init__(self):
 pygame.init()
 self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
 pygame.display.set_caption("上下对抗塔防")
 self.clock = pygame.time.Clock()
 self.font = pygame.font.SysFont(["SimHei", "Arial"], 22)
 self.big_font = pygame.font.SysFont(["SimHei", "Arial"], 36)
 self.small_font = pygame.font.SysFont(["SimHei", "Arial"], 18)

 self.cost_points = 0
 self.last_cost_update = time.time()
 self.total_population = 0.0
 self.pop_desc = "快"
 self.cost_speed = 1.0
 self.kill = 0
 self.wall_hp = WALL_HP
 self.t = 0
 self.start = time.time()
 self.over = False
 self.msg = ""
 self.players = []
 self.enemies = []
 self.cards = [Card("战士"), Card("弓箭手"), Card("法师"), Card("骑士")]
 self.cw, self.ch = 140, 90
 self.cx = SCREEN_WIDTH - self.cw - 20
 self.cy0 = 80
 self.cgap = 15
 self.es_count = 0
 self.last_es = 0
 self.wy = SCREEN_HEIGHT - 60
 self.wx = SCREEN_WIDTH // 2

 def pop_calc(self):
 self.total_population = 0.0
 for u in self.players:
 if not u.is_dead():
 self.total_population += u.population_value
 return round(self.total_population, 1)

 def update_cost_speed(self):
 p = self.total_population
 for (a, b), v in POPULATION_SPEED_MAP.items():
 if a < p <= b:
 self.cost_speed = v["speed"]
 self.pop_desc = v["desc"]
 break

 def update_cost(self):
 now = time.time()
 dt = now - self.last_cost_update
 if self.cost_speed != float('inf') and self.cost_points < MAX_COST * COST_POINTS:
 add = dt / self.cost_speed * COST_POINTS
 self.cost_points += add
 if self.cost_points > MAX_COST * COST_POINTS:
 self.cost_points = MAX_COST * COST_POINTS
 self.last_cost_update = now

 def cost_now(self):
 return int(self.cost_points // COST_POINTS)

 def cost_spend(self, v):
 self.cost_points -= v * COST_POINTS
 if self.cost_points < 0:
 self.cost_points = 0

 def spawn_player(self, t):
 cfg = PLAYER_UNIT_CONFIG[t]
 n = cfg["count"]
 lv = cfg["level"]
 for _ in range(n):
 x = self.wx + random.randint(-120, 120)
 y = self.wy - random.randint(10, 30)
 self.players.append(Unit(t, True, x, y, lv))

 def spawn_enemy(self):
 stage = "stage2" if self.t >= ENEMY_SPAWN_DURATION else "stage1"
 p = ENEMY_SPAWN_PROB[stage]
 t = random.choices(list(p.keys()), weights=list(p.values()))[0]
 cfg = ENEMY_UNIT_CONFIG[t]
 base = cfg["count"]
 mul = 2 if len(self.enemies) < 10 else 1
 total = base * mul
 hmul = 1.0
 if stage == "stage2":
 hmul = (1 + ENEMY_QUALITY_UP_RATE) ** self.es_count
 self.es_count += 1
 for _ in range(total):
 x = SCREEN_WIDTH // 2 + random.randint(-150, 150)
 y = 60 + random.randint(10, 40)
 self.enemies.append(Unit(t, False, x, y, hp_mult=hmul))

 def update_enemy_spawn(self):
 self.t = time.time() - self.start
 now = time.time()
 if self.t < ENEMY_SPAWN_DURATION:
 rate = 1 + 2 * (self.t / ENEMY_SPAWN_DURATION)
 else:
 rate = 3
 rate *= ENEMY_SPAWN_SPEED_MULTIPLIER
 intv = 1 / rate
 if now - self.last_es >= intv:
 self.spawn_enemy()
 self.last_es = now

 def nearest_enemy(self, u):
 if not self.enemies:
 return None
 return min(self.enemies, key=lambda e: u.get_distance(e.x, e.y))

 def nearest_player(self, e):
 if not self.players:
 return None
 return min(self.players, key=lambda p: e.get_distance(p.x, p.y))

 def update_players(self):
 now = time.time()
 rm = []
 for u in self.players:
 if u.unit_type == "骑士":
 u.update_charge_animation()
 if u.is_dead():
 rm.append(u)
 continue
 if u.y <= ENEMY_LINE_Y:
 target = self.nearest_enemy(u)
 if target:
 d = u.get_distance(target.x, target.y)
 in_range = (d <= u.radius + target.radius) if u.attack_type == "近战" else (d <= u.attack_range)
 if in_range and now - u.last_attack >= u.attack_freq:
 if u.unit_type == "骑士" and not u.charge_used:
 u.charge_used = True
 u.charge_animation = True
 u.charge_animation_time = 0.5
 for e in self.enemies:
 dx = e.x - u.x
 dy = e.y - u.y
 dist = math.hypot(dx, dy)
 if dist > 150: continue
 angle = math.degrees(math.atan2(dy, dx))
 adiff = abs(angle - 270) % 360
 if adiff <= 67.5 or adiff >= 292.5:
 e.take_damage(u.attack, u)
 target.take_damage(u.attack, u)
 u.last_attack = now
 if u.unit_type == "法师":
 for e in self.enemies:
 if e != target and e.get_distance(target.x, target.y) <= u.aoe_radius:
 e.take_damage(u.attack, u)
 continue
 target = self.nearest_enemy(u)
 if not target:
 u.y -= u.move_speed
 continue
 d = u.get_distance(target.x, target.y)
 in_range = (d <= u.radius + target.radius) if u.attack_type == "近战" else (d <= u.attack_range)
 if in_range:
 if now - u.last_attack >= u.attack_freq:
 if u.unit_type == "骑士" and not u.charge_used:
 u.charge_used = True
 u.charge_animation = True
 u.charge_animation_time = 0.5
 for e in self.enemies:
 dx = e.x - u.x
 dy = e.y - u.y
 dist = math.hypot(dx, dy)
 if dist > 150: continue
 angle = math.degrees(math.atan2(dy, dx))
 adiff = abs(angle - 270) % 360
 if adiff <= 67.5 or adiff >= 292.5:
 e.take_damage(u.attack, u)
 target.take_damage(u.attack, u)
 u.last_attack = now
 if u.unit_type == "法师":
 for e in self.enemies:
 if e != target and e.get_distance(target.x, target.y) <= u.aoe_radius:
 e.take_damage(u.attack, u)
 else:
 dx = target.x - u.x
 dy = target.y - u.y
 a = math.atan2(dy, dx)
 u.x += math.cos(a) * u.move_speed
 u.y += math.sin(a) * u.move_speed
 for u in rm:
 self.players.remove(u)

 def update_enemies(self):
 now = time.time()
 rm = []
 for e in self.enemies:
 if e.is_dead():
 rm.append(e)
 self.kill +=1
 continue
 tar = self.nearest_player(e)
 if tar:
 d = e.get_distance(tar.x, tar.y)
 in_range = (d <= e.radius + tar.radius) if e.attack_type == "近战" else (d <= e.attack_range)
 if in_range:
 if now - e.last_attack >= e.attack_freq:
 if e.unit_type == "雷兽" and random.random() < e.aoe_chance:
 for p in self.players:
 if p.get_distance(e.x, e.y) <= e.aoe_radius:
 p.take_damage(e.aoe_damage, e)
 else:
 tar.take_damage(e.attack, e)
 e.last_attack = now
 else:
 dx = tar.x - e.x
 dy = tar.y - e.y
 a = math.atan2(dy, dx)
 e.x += math.cos(a)*e.move_speed
 e.y += math.sin(a)*e.move_speed
 else:
 if e.get_distance(self.wx, self.wy) <= e.radius + 30:
 if now - e.last_attack >= e.attack_freq:
 self.wall_hp -= e.attack
 e.last_attack = now
 if self.wall_hp <=0:
 self.wall_hp =0
 self.over=True
 self.msg=f"城墙被破！击杀：{self.kill}"
 else:
 dx = self.wx - e.x
 dy = self.wy - e.y
 a = math.atan2(dy, dx)
 e.x += math.cos(a)*e.move_speed
 e.y += math.sin(a)*e.move_speed
 for e in rm:
 self.enemies.remove(e)

 def click(self, pos):
 if self.over: return
 nowc = self.cost_now()
 for card in self.cards:
 if hasattr(card,'rect') and card.rect.collidepoint(pos):
 if card.is_ready() and nowc >= card.cost:
 self.spawn_player(card.unit_type)
 self.cost_spend(card.cost)
 card.use()
 return

 def draw_all(self):
 self.screen.fill(WHITE)
 for u in self.players: u.draw(self.screen)
 for e in self.enemies: e.draw(self.screen)
 bx,by,bw,bh = 100,20,400,25
 pygame.draw.rect(self.screen,(200,200,200),(bx,by,bw,bh))
 fill = bw * (self.cost_points/(MAX_COST*COST_POINTS))
 pygame.draw.rect(self.screen,YELLOW,(bx,by,fill,bh))
 pygame.draw.rect(self.screen,BLACK,(bx,by,bw,bh),2)
 c = self.cost_now()
 ct = self.font.render(f"{c}/{MAX_COST}",True,BLACK)
 self.screen.blit(ct,(bx+bw//2-15,by-10))
 pop = self.pop_calc()
 pt = self.small_font.render(f"{pop}人口({self.pop_desc})",True,BLUE)
 self.screen.blit(pt,(bx+bw//2-60,by+30))
 kt = self.small_font.render(f"击杀:{self.kill}",True,RED)
 self.screen.blit(kt,(bx-80,by+5))
 ttt = self.big_font.render(f"时间:{int(self.t)}s",True,BLACK)
 self.screen.blit(ttt,(20,60))
 ww,wh = 300,20
 pygame.draw.rect(self.screen,DARK_GREEN,(self.wx-ww//2,self.wy,ww,wh))
 pygame.draw.rect(self.screen,BLACK,(self.wx-ww//2,self.wy,ww,wh),2)
 pygame.draw.rect(self.screen,RED,(self.wx-ww//2+5,self.wy-15,ww-10,8))
 pygame.draw.rect(self.screen,GREEN,(self.wx-ww//2+5,self.wy-15,(ww-10)*(self.wall_hp/WALL_HP),8))
 wt = self.font.render(f"城墙:{self.wall_hp}",True,BLACK)
 self.screen.blit(wt,wt.get_rect(center=(self.wx,self.wy-40)))
 cy = self.cy0
 ca = self.cost_now()
 for card in self.cards:
 card.draw(self.screen,self.cx,cy,self.cw,self.ch,ca>=card.cost)
 cy += self.ch + self.cgap
 if self.over:
 s = pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT))
 s.set_alpha(180)
 s.fill(BLACK)
 self.screen.blit(s,(0,0))
 lines = self.msg.split('\n')
 y = SCREEN_HEIGHT//2-60
 for l in lines:
 txt = self.big_font.render(l,True,RED)
 self.screen.blit(txt,txt.get_rect(center=(SCREEN_WIDTH//2,y)))
 y +=40
 rtext = self.font.render("按R重来",True,WHITE)
 self.screen.blit(rtext,rtext.get_rect(center=(SCREEN_WIDTH//2,y+20)))

 def reset(self):
 self.__init__()

 def run(self):
 while True:
 for e in pygame.event.get():
 if e.type == pygame.QUIT:
 pygame.quit()
 sys.exit()
 if e.type == pygame.MOUSEBUTTONDOWN:
 self.click(e.pos)
 if e.type == pygame.KEYDOWN:
 if e.key == pygame.K_r:
 self.reset()
 if not self.over:
 self.pop_calc()
 self.update_cost_speed()
 self.update_cost()
 self.update_enemy_spawn()
 self.update_players()
 self.update_enemies()
 self.draw_all()
 pygame.display.flip()
 self.clock.tick(60)

if __name__ == "__main__":
 Game().run()