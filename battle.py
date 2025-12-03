# battle.py
# Moteur de combat Pygame pour FINAL_FANTASY_BRANCH_BETA_v3
# Conçu pour fonctionner avec les modules player.py, enemy.py, save_manager.py, shop.py, events.py, items.py, spells.py
# Si un module est absent, des fallback simples sont utilisés pour permettre les tests.

import pygame
import sys
import os
import random
import time

# Config values (si config.py existe, on l'utilisera)
try:
    from config import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, SAVE_FILE
except Exception:
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS = 900, 640, 30
    SAVE_FILE = "save/savegame.json"

# Import game modules (avec fallback)
try:
    from player import Player
except Exception:
    # fallback minimal Player pour test rapide
    class Player:
        def __init__(self, name="Hero"):
            self.name = name
            self.level = 1
            self.exp = 0
            self.next_exp = 30
            self.max_hp = 120
            self.hp = 120
            self.max_mp = 60
            self.mp = 60
            self.attack_power = 14
            self.magic_power = 16
            self.gold = 50
            self.items = {"potion": 2, "elixir": 0}
        def attack(self, target):
            crit = random.random() < 0.1
            dmg = self.attack_power * (2 if crit else 1)
            target.take_damage(dmg)
            return int(dmg), crit
        def cast_fire(self, target):
            cost = 8
            if self.mp < cost: return None
            self.mp -= cost
            crit = random.random() < 0.08
            dmg = int(self.magic_power * 1.6 * (2 if crit else 1))
            target.take_damage(dmg)
            return dmg, crit
        def cast_ice(self, target):
            cost = 10
            if self.mp < cost: return None
            self.mp -= cost
            crit = random.random() < 0.06
            dmg = int(self.magic_power * 1.2 * (2 if crit else 1))
            target.take_damage(dmg)
            target.slowed = 1
            return dmg, crit
        def cast_lightning(self, target):
            cost = 12
            if self.mp < cost: return None
            self.mp -= cost
            crit = random.random() < 0.05
            dmg = int(self.magic_power * 2.0 * (2 if crit else 1))
            target.take_damage(dmg)
            return dmg, crit
        def heal_self(self):
            cost = 6
            if self.mp < cost: return False,0
            self.mp -= cost
            amount = 30
            old = self.hp
            self.hp = min(self.max_hp, self.hp + amount)
            return True, self.hp-old
        def use_item(self, item):
            if self.items.get(item,0)<=0: return False,0
            if item == "potion":
                self.items[item] -= 1
                old = self.hp
                self.hp = min(self.max_hp, self.hp + 50)
                return True, self.hp-old
            return False,0
        def gain_exp(self, amount):
            self.exp += amount
            lvlups = 0
            msgs = []
            while self.exp >= self.next_exp:
                self.exp -= self.next_exp
                self.level += 1
                lvlups += 1
                self.next_exp = int(self.next_exp * 1.4)
                self.max_hp += 12
                self.max_mp += 6
                self.attack_power += 3
                self.magic_power += 3
                self.hp = self.max_hp
                self.mp = self.max_mp
                msgs.append(f"Level up to {self.level}!")
            return lvlups, msgs
        def is_alive(self):
            return self.hp > 0
        def to_dict(self):
            return {"name":self.name, "level":self.level, "exp":self.exp, "next_exp":self.next_exp,
                    "hp":self.hp, "mp":self.mp, "max_hp":self.max_hp, "max_mp":self.max_mp,
                    "attack_power":self.attack_power, "magic_power":self.magic_power,
                    "gold":self.gold, "items":self.items}
        def take_damage(self, dmg):
            self.hp = max(0, self.hp - int(dmg))

# Enemy import or fallback
try:
    from enemy import Enemy
except Exception:
    class Enemy:
        def __init__(self, name="Goblin", hp=60, attack=8, special=None, exp=12, gold=8):
            self.name = name
            self.max_hp = hp
            self.hp = hp
            self.attack_power = attack
            self.special = special
            self.exp = exp
            self.gold = gold
            self.slowed = 0
        def take_damage(self, dmg):
            self.hp = max(0, self.hp - int(dmg))
        def is_alive(self):
            return self.hp > 0
        def act(self, player, wave):
            crit = random.random() < 0.08
            atk = self.attack_power
            if getattr(self, "slowed", 0) > 0:
                atk = int(atk * 0.6)
                self.slowed -= 1
            base = atk * (2 if crit else 1)
            dmg = int(base)
            player.take_damage(dmg)
            return ("Attack", dmg, crit)
        def drop_loot(self):
            drops = {"gold": self.gold}
            if random.random() < 0.35:
                drops["potion"] = 1
            return drops

# Optional imports
try:
    import save_manager
except Exception:
    save_manager = None

try:
    import shop as shop_module
except Exception:
    shop_module = None

try:
    import events as events_module
except Exception:
    events_module = None

# Pygame init
pygame.init()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("FINAL FANTASY BRANCH BETA - Battle")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 22)
large_font = pygame.font.SysFont(None, 28)

# Resource convenience (safe)
ASSET_DIR = os.path.join(os.path.dirname(__file__), "ressources")
def load_sound(name):
    path = os.path.join(ASSET_DIR, "sounds", name)
    try:
        return pygame.mixer.Sound(path)
    except Exception:
        return None

snd_attack = load_sound("attack.wav")
snd_magic = load_sound("magic_fire.wav")
snd_ice = load_sound("magic_ice.wav")
snd_heal = load_sound("heal.wav")
snd_boss = load_sound("boss.wav")

# Utility drawing functions
def draw_text(surf, text, x, y, size=20, color=(255,255,255)):
    f = pygame.font.SysFont(None, size)
    surf.blit(f.render(text, True, color), (x,y))

def draw_bar(surf, x, y, w, h, value, maximum, bar_color, back_color=(40,40,40), border_color=(0,0,0)):
    # background
    pygame.draw.rect(surf, back_color, (x,y,w,h))
    # fill
    if maximum > 0:
        filled = int((value/maximum) * w)
        pygame.draw.rect(surf, bar_color, (x,y,filled,h))
    pygame.draw.rect(surf, border_color, (x,y,w,h), 2)

# Game loop helpers
def make_wave(wave):
    enemies = []
    # boss every 7 waves, final boss stronger at wave >= 21
    if wave % 7 == 0:
        name = "ENDGAME BOSS" if wave >= 21 else "BOSS"
        hp = 160 + wave * 30
        atk = 16 + wave//2
        enemies.append(Enemy(name, hp, atk, special="boss", exp=80 + wave*6, gold=80 + wave*8))
        return enemies
    count = min(3, 1 + wave//4)
    for i in range(count):
        hp = 50 + wave*10 + random.randint(-8,12)
        atk = 7 + wave//3
        special = "frenzy" if random.random() < 0.12 and wave>3 else None
        exp = 10 + wave*3
        gold = 8 + wave*4
        enemies.append(Enemy(f"Enemy{len(enemies)+1}", hp, atk, special=special, exp=exp, gold=gold))
    return enemies

# Load player/save
def load_player():
    p, wave = None, 1
    if save_manager:
        try:
            p,wave = save_manager.load()
        except Exception:
            p,wave = None,1
    if p is None:
        # fresh player
        try:
            p = Player("Hero")
        except Exception:
            p = Player()
        wave = 1
    return p, wave

def save_player(player, wave):
    if save_manager:
        try:
            save_manager.save(player, wave)
        except Exception:
            # best-effort: write a JSON manually
            import json, os
            os.makedirs(os.path.dirname(SAVE_FILE), exist_ok=True)
            with open(SAVE_FILE, 'w', encoding='utf-8') as f:
                json.dump({'player': player.to_dict(), 'wave': wave}, f)

# Message log
message = ""
msg_time = 0

def set_message(txt, duration=2.5):
    global message, msg_time
    message = txt
    msg_time = time.time() + duration

# Main function
def main():
    global message, msg_time
    player, wave = load_player()
    enemies = make_wave(wave)
    turn = "player"  # 'player' or 'enemy'
    selected_enemy = 0
    running = True
    set_message(f"Wave {wave} - Prepare!", 2.5)
    # small cooldowns for bars animation
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_player(player, wave)
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx,my = event.pos
                # action buttons (bottom)
                # Attack: (40,520)-(200,584)
                if 40<=mx<=200 and 520<=my<=584 and turn == "player":
                    dmg, crit = player.attack(enemies[selected_enemy])
                    set_message(f"You attack {enemies[selected_enemy].name} for {dmg} dmg{' (CRIT)' if crit else ''}")
                    if snd_attack: snd_attack.play()
                    turn = "enemy"
                # Fire: (230,520)-(390,584)
                if 230<=mx<=390 and 520<=my<=584 and turn == "player":
                    res = None
                    try:
                        res = player.cast_fire(enemies[selected_enemy])
                    except Exception:
                        res = None
                    if res is None:
                        set_message("Not enough MP!")
                    else:
                        dmg, crit = res
                        set_message(f"Fire hit {enemies[selected_enemy].name} for {dmg} dmg{' (CRIT)' if crit else ''}")
                        if snd_magic: snd_magic.play()
                        turn = "enemy"
                # Ice
                if 420<=mx<=580 and 520<=my<=584 and turn == "player":
                    res = None
                    try:
                        res = player.cast_ice(enemies[selected_enemy])
                    except Exception:
                        res = None
                    if res is None:
                        set_message("Not enough MP!")
                    else:
                        dmg, crit = res
                        set_message(f"Ice hit {enemies[selected_enemy].name} for {dmg} dmg (slowed)")
                        if snd_ice: snd_ice.play()
                        turn = "enemy"
                # Lightning
                if 610<=mx<=770 and 520<=my<=584 and turn == "player":
                    res = None
                    try:
                        res = player.cast_lightning(enemies[selected_enemy])
                    except Exception:
                        res = None
                    if res is None:
                        set_message("Not enough MP!")
                    else:
                        dmg, crit = res
                        set_message(f"Lightning hit {enemies[selected_enemy].name} for {dmg} dmg{' (CRIT)' if crit else ''}")
                        if snd_magic: snd_magic.play()
                        turn = "enemy"
                # Heal
                if 800<=mx<=880 and 520<=my<=584 and turn == "player":
                    ok, amt = player.heal_self()
                    if ok:
                        set_message(f"You healed for {amt} HP.")
                        if snd_heal: snd_heal.play()
                        turn = "enemy"
                    else:
                        set_message("Not enough MP.")
                # Use potion area (right small button)
                if 800<=mx<=880 and 480<=my<=520 and turn == "player":
                    ok, amt = player.use_item("potion")
                    if ok:
                        set_message(f"Used potion (+{amt} HP).")
                        turn = "enemy"
                    else:
                        set_message("No potions.")
                # Bomb use (damage all)
                if 40<=mx<=160 and 480<=my<=520 and turn == "player":
                    ok, res = player.use_item("bomb")
                    if ok:
                        # damage all enemies
                        for e in enemies:
                            if e.is_alive():
                                dmg = int(player.attack_power * 1.2)
                                e.take_damage(dmg)
                        set_message("Bomb used - damaged all enemies!")
                        turn = "enemy"
                # enemy selection by clicking their rectangle
                for idx, e in enumerate(enemies):
                    ex = 80 + idx*260
                    ey = 120
                    if ex<=mx<=ex+140 and ey<=my<=ey+140:
                        selected_enemy = idx

            if event.type == pygame.KEYDOWN and turn == "player":
                if event.key == pygame.K_a:
                    dmg, crit = player.attack(enemies[selected_enemy])
                    set_message(f"You attack {enemies[selected_enemy].name} for {dmg} dmg{' (CRIT)' if crit else ''}")
                    if snd_attack: snd_attack.play()
                    turn = "enemy"
                if event.key == pygame.K_f:
                    res = None
                    try:
                        res = player.cast_fire(enemies[selected_enemy])
                    except Exception:
                        res = None
                    if res is None:
                        set_message("Not enough MP!")
                    else:
                        dmg,crit = res
                        set_message(f"Fire hit {enemies[selected_enemy].name} for {dmg} dmg")
                        if snd_magic: snd_magic.play()
                        turn = "enemy"
                if event.key == pygame.K_i:
                    res = None
                    try:
                        res = player.cast_ice(enemies[selected_enemy])
                    except Exception:
                        res = None
                    if res is None:
                        set_message("Not enough MP!")
                    else:
                        dmg,crit = res
                        set_message(f"Ice hit {enemies[selected_enemy].name} for {dmg} dmg (slowed)")
                        if snd_ice: snd_ice.play()
                        turn = "enemy"
                if event.key == pygame.K_l:
                    res = None
                    try:
                        res = player.cast_lightning(enemies[selected_enemy])
                    except Exception:
                        res = None
                    if res is None:
                        set_message("Not enough MP!")
                    else:
                        dmg,crit = res
                        set_message(f"Lightning hit {enemies[selected_enemy].name} for {dmg} dmg")
                        if snd_magic: snd_magic.play()
                        turn = "enemy"
                if event.key == pygame.K_h:
                    ok, amt = player.heal_self()
                    if ok:
                        set_message(f"You healed for {amt} HP.")
                        if snd_heal: snd_heal.play()
                        turn = "enemy"
                    else:
                        set_message("Not enough MP.")
                if event.key == pygame.K_p:
                    ok, amt = player.use_item("potion")
                    if ok:
                        set_message(f"Used potion (+{amt} HP).")
                        turn = "enemy"
                    else:
                        set_message("No potions.")

        # Enemy turn processing
        if turn == "enemy":
            alive = [e for e in enemies if e.is_alive()]
            if not alive:
                # wave won
                total_exp = sum(e.exp if hasattr(e, 'exp') else 10 for e in enemies)
                total_gold = sum(e.gold if hasattr(e, 'gold') else 5 for e in enemies)
                drops = {}
                for e in enemies:
                    if hasattr(e, "drop_loot"):
                        lo = e.drop_loot()
                        for k,v in lo.items():
                            if k == "gold":
                                total_gold += v
                            else:
                                player.items[k] = player.items.get(k,0) + v
                                drops[k] = drops.get(k,0) + v
                player.gold += total_gold
                # level up
                lvlups, msgs = player.gain_exp(total_exp)
                msg = f"Wave cleared! +{total_exp} EXP, +{total_gold}G"
                if drops:
                    msg += " Drops: " + ", ".join(f"{k}x{v}" for k,v in drops.items())
                set_message(msg, 4.0)
                # save automatically
                save_player(player, wave)
                # event between waves
                if events_module:
                    try:
                        ev = events_module.random_event(player)
                        if ev:
                            set_message(f"Event: {ev}", 4.0)
                    except Exception:
                        pass
                # offer shop (if shop module exists)
                if shop_module:
                    # simple prompt window using tkinter (spawned so pygame doesn't block)
                    try:
                        import tkinter as tk
                        from tkinter import messagebox
                        root = tk.Tk()
                        root.withdraw()
                        if messagebox.askyesno("Shop", "Visit shop before next wave?"):
                            # launch the launcher shop - uses shop module to perform purchase directly
                            # We'll call a simple buy flow: show items then close.
                            shop_win = tk.Toplevel()
                            shop_win.title("Shop")
                            tk.Label(shop_win, text=f"Gold: {player.gold}").pack()
                            for key in shop_module.Shop().inventory.keys():
                                item, qty = shop_module.Shop().inventory[key]
                                def mkbuy(k):
                                    def buy():
                                        ok,msg = shop_module.Shop().buy(player,k)
                                        messagebox.showinfo("Shop", msg)
                                        save_player(player, wave)
                                        shop_win.destroy()
                                    return buy
                                tk.Button(shop_win, text=f"{item.name} - {item.price}G", command=mkbuy(key)).pack(pady=3)
                            root.wait_window(shop_win)
                        root.destroy()
                    except Exception:
                        pass
                # Next wave
                wave += 1
                enemies = make_wave(wave)
                selected_enemy = 0
                turn = "player"
            else:
                attacker = random.choice(alive)
                try:
                    act_name, dmg, crit = attacker.act(player, wave)
                except Exception:
                    # fallback simple attack
                    crit = random.random() < 0.08
                    atk = attacker.attack_power if hasattr(attacker, 'attack_power') else 6
                    dmg = int(atk * (2 if crit else 1))
                    player.take_damage(dmg)
                    act_name = "Attack"
                set_message(f"{attacker.name} used {act_name} and dealt {dmg} dmg{' (CRIT)' if crit else ''}")
                if not player.is_alive():
                    set_message("You were defeated... returning to launcher.", 3.5)
                    save_player(player, 1)
                    pygame.time.wait(1200)
                    # reset player and wave
                    player = Player("Hero")
                    wave = 1
                    enemies = make_wave(wave)
                turn = "player"

        # Drawing
        screen.fill((10,10,30))
        # Background placeholder
        # Draw enemies
        for idx, e in enumerate(enemies):
            ex = 80 + idx*260
            ey = 120
            w,h = 140,140
            alive_flag = e.is_alive()
            color = (200,50,50) if alive_flag else (80,80,80)
            pygame.draw.rect(screen, color, (ex,ey,w,h))
            # selected outline
            if idx == selected_enemy:
                pygame.draw.rect(screen, (255,255,0), (ex-3,ey-3,w+6,h+6), 3)
            draw_text(screen, e.name, ex, ey-22, 20)
            draw_text(screen, f"HP: {e.hp}/{e.max_hp}", ex, ey+h+6, 16)
            # small HP bar
            draw_bar(screen, ex, ey+h+28, w, 12, e.hp, e.max_hp, (200,60,60))
        # Player HUD
        pygame.draw.rect(screen, (30,30,90), (40,350,820,160))
        draw_text(screen, f"{player.name}  Lv{player.level}", 60, 360, 24)
        draw_text(screen, f"HP: {player.hp}/{player.max_hp}", 60, 395, 18)
        draw_bar(screen, 180, 395, 300, 18, player.hp, player.max_hp, (60,180,60))
        draw_text(screen, f"MP: {player.mp}/{player.max_mp}", 60, 420, 18)
        draw_bar(screen, 180, 420, 300, 18, player.mp, player.max_mp, (60,60,200))
        draw_text(screen, f"EXP: {player.exp}/{player.next_exp}  Gold: {player.gold}", 60, 448, 16)
        draw_text(screen, f"Items: {player.items}", 60, 470, 16)
        # Action buttons
        pygame.draw.rect(screen, (120,120,120), (40,520,160,64))
        draw_text(screen, "Attack (A)", 80, 542, 20)
        pygame.draw.rect(screen, (120,120,120), (230,520,160,64))
        draw_text(screen, "Fire (F)", 275, 542, 20)
        pygame.draw.rect(screen, (120,120,120), (420,520,160,64))
        draw_text(screen, "Ice (I)", 475, 542, 20)
        pygame.draw.rect(screen, (120,120,120), (610,520,160,64))
        draw_text(screen, "Lightning (L)", 645, 542, 18)
        pygame.draw.rect(screen, (100,100,100), (800,520,80,64))
        draw_text(screen, "Heal (H)", 810, 542, 16)
        # small extra buttons
        pygame.draw.rect(screen, (100,100,100), (800,480,80,32))
        draw_text(screen, "Potion (P)", 808, 486, 14)
        pygame.draw.rect(screen, (100,100,100), (40,480,120,32))
        draw_text(screen, "Bomb", 80, 486, 14)
        # message area
        if time.time() < msg_time:
            draw_text(screen, message, 40, 20, 26, (255,230,180))
        else:
            # default wave
            draw_text(screen, f"Wave: {wave}", 760, 20, 22)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
