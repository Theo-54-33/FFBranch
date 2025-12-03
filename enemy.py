
import random
class Enemy:
    def __init__(self, name="Goblin", hp=60, attack=8, special=None, exp=12, gold=10):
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
        import random
        crit = random.random() < 0.08
        atk = self.attack_power
        if self.slowed>0:
            atk = int(atk*0.6)
            self.slowed -= 1
        base = atk * (2 if crit else 1)
        # boss special: heavy strike chance
        if self.special == "boss" and random.random() < 0.18 + wave*0.01:
            dmg = int(base * 1.9)
            player.take_damage(dmg)
            return ("Heavy Strike", dmg, crit)
        # frenzy
        if self.special == "frenzy" and random.random() < 0.12 + wave*0.02:
            dmg = int(base * 1.6)
            player.take_damage(dmg)
            return ("Frenzy", dmg, crit)
        dmg = int(base)
        player.take_damage(dmg)
        return ("Attack", dmg, crit)
    def drop_loot(self):
        # returns dict of drops
        import random
        drops = {"gold": self.gold}
        if random.random() < 0.35:
            drops["potion"] = 1
        if random.random() < 0.08:
            drops["elixir"] = 1
        return drops
