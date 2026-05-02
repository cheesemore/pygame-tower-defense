# config.py
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 700
GREEN = (0, 220, 0)
RED = (220, 0, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (130, 130, 130)
BLUE = (0, 100, 220)
LIGHT_BLUE = (180, 210, 250)
YELLOW = (255, 220, 0)
DARK_GREEN = (0, 150, 0)
ORANGE = (255, 165, 0)

MAX_COST = 20
WALL_HP = 1000
ENEMY_SPAWN_DURATION = 30
ENEMY_QUALITY_UP_RATE = 0.01
ENEMY_SPAWN_SPEED_MULTIPLIER = 0.5
ENEMY_LINE_Y = 80

COST_POINTS = 10000

POPULATION_SPEED_MAP = {
 (0, 10): {"speed": 1.0, "desc": "快"},
 (10, 20): {"speed": 2.0, "desc": "中等"},
 (20, 30): {"speed": 3.0, "desc": "慢"},
 (30, 40): {"speed": 4.0, "desc": "缓慢"},
 (40, float('inf')): {"speed": float('inf'), "desc": "停止"}
}

MOVE_SPEED_MULTIPLIER = 0.5
RANGE_MULTIPLIER = 0.6
RADIUS_MULTIPLIER = 0.4

PLAYER_UNIT_CONFIG = {
 "战士": {
 "hp": 1000, "attack": 100, "attack_freq": 0.5,
 "move_speed": 0.8 * MOVE_SPEED_MULTIPLIER,
 "radius": 20 * RADIUS_MULTIPLIER,
 "attack_type": "近战", "range": 0, "cost": 3,
 "cool_down": 5, "count": 2, "level": 1
 },
 "弓箭手": {
 "hp": 100, "attack": 60, "attack_freq": 1.0,
 "move_speed": 0.7 * MOVE_SPEED_MULTIPLIER,
 "radius": 15 * RADIUS_MULTIPLIER,
 "attack_type": "远程", "range": 300 * RANGE_MULTIPLIER, "cost": 2,
 "cool_down": 4, "count": 3, "level": 1
 },
 "法师": {
 "hp": 150, "attack": 240, "attack_freq": 0.6,
 "move_speed": 0.5 * MOVE_SPEED_MULTIPLIER,
 "radius": 18 * RADIUS_MULTIPLIER,
 "attack_type": "远程", "range": 250 * RANGE_MULTIPLIER, "cost": 4,
 "cool_down": 8, "count": 1, "level": 1, "aoe_radius": 50 * RADIUS_MULTIPLIER * 2
 },
 "骑士": {
 "hp": 1400, "attack": 150, "attack_freq": 1.0,
 "move_speed": 1.4 * MOVE_SPEED_MULTIPLIER,
 "radius": 25 * RADIUS_MULTIPLIER,
 "attack_type": "近战", "range": 50 * RANGE_MULTIPLIER, "cost": 5,
 "cool_down": 6, "count": 1, "level": 1
 }
}

ENEMY_UNIT_CONFIG = {
 "野蛮人": {
 "hp": 300, "attack": 60, "attack_freq": 0.5,
 "move_speed": 0.3 * MOVE_SPEED_MULTIPLIER,
 "radius": 20 * RADIUS_MULTIPLIER,
 "attack_type": "近战", "range": 0, "count": 1
 },
 "猎头人": {
 "hp": 150, "attack": 20, "attack_freq": 1.0,
 "move_speed": 0.25 * MOVE_SPEED_MULTIPLIER,
 "radius": 18 * RADIUS_MULTIPLIER,
 "attack_type": "远程", "range": 280 * RANGE_MULTIPLIER, "count": 2
 },
 "雷兽": {
 "hp": 1000, "attack": 100, "attack_freq": 1.0,
 "move_speed": 0.2 * MOVE_SPEED_MULTIPLIER,
 "radius": 30 * RADIUS_MULTIPLIER,
 "attack_type": "近战", "range": 0, "count": 1,
 "aoe_chance": 0.25, "aoe_radius": 100 * RADIUS_MULTIPLIER * 2, "aoe_damage": 100
 }
}

ENEMY_SPAWN_PROB = {
 "stage1": {"野蛮人": 0.5, "猎头人": 0.5, "雷兽": 0.0},
 "stage2": {"野蛮人": 0.45, "猎头人": 0.45, "雷兽": 0.1}
}