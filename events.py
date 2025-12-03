import random

# ----------------------- TABLE DES ÉVÉNEMENTS -----------------------
EVENTS = []

# ---- Easter Eggs FF / MGS ----
EASTER_EGGS = [
    {"name": "Chocobo Feather", "chance": 0.01, "effect": lambda p: p.items.update({'chocobo_feather': p.items.get('chocobo_feather',0)+1}), "msg": "🐥 You found a Chocobo Feather! Speed increased temporarily."},
    {"name": "Moogle Gift", "chance": 0.01, "effect": lambda p: setattr(p,'gold', p.gold + 30 + p.level*3), "msg": "🎀 A Moogle drops a gift! +Gold"},
    {"name": "Codec Call", "chance": 0.01, "effect": lambda p: (setattr(p,'attack_power', p.attack_power+1), setattr(p,'magic_power', p.magic_power+1)), "msg": "📟 Codec call! Snake says: 'Snake? Snake! SNAAAAKE!' +1 Attack & Magic"},
    {"name": "Sephiroth Shadow", "chance": 0.01, "effect": lambda p: setattr(p,'hp', max(1,p.hp-random.randint(10,20)-p.level)), "msg": "⚔️ A shadow of Sephiroth strikes! Lost HP"},
    {"name": "Tonberry", "chance": 0.01, "effect": lambda p: setattr(p,'hp', max(1,p.hp-random.randint(5,15)-p.level)), "msg": "🐢 A Tonberry ambushes you! Lost HP"},
    {"name": "Cid Airship", "chance": 0.01, "effect": lambda p: p.items.update({'airship_ticket': p.items.get('airship_ticket',0)+1}), "msg": "🛩️ Cid's Airship gives you a ticket! Skip next wave if used"},
    {"name": "Stealth Snake", "chance": 0.01, "effect": lambda p: setattr(p,'hp', min(p.max_hp, p.hp+20)), "msg": "🕵️‍♂️ Stealthy Snake assists you! +20 HP"},
    {"name": "Rare Crystal", "chance": 0.01, "effect": lambda p: p.items.update({'rare_crystal': p.items.get('rare_crystal',0)+1}), "msg": "💎 Rare Crystal obtained! Can be sold or used in crafting"},
    {"name": "Solid Snake", "chance": 0.01, "effect": lambda p: setattr(p,'attack_power', p.attack_power+3), "msg": "🪖 Solid Snake appears briefly! +3 Attack for next wave"}
]

# ---- Venom Snake Ultra Rare Easter Egg (MGS) ----
VENOM_SNAKE_EVENT = {
    "name": "Venom Snake (MGS)",        
    "chance": 0.001,                    # 0.1% chance
    "effect": lambda p: (
        setattr(p, 'level', p.level + 5),
        setattr(p, 'name', 'Venom Snake'),
        setattr(p, 'attack_power', p.attack_power + 10),
        setattr(p, 'magic_power', p.magic_power + 10)
    ),
    "msg": "🪖 Venom Snake has appeared! +5 LEVELS and name changed to Venom Snake! Ultra Rare MGS Easter Egg!"
}

# ---- Rares / Légendaires ----
RARE_EVENTS = [
    {"name": "Legendary Treasure", "chance": 0.03, "effect": lambda p: setattr(p,'gold', p.gold+50+p.level*10), "msg": "🎁 Legendary Treasure! +Gold"},
    {"name": "Rare Elixir", "chance": 0.02, "effect": lambda p: p.items.update({'elixir': p.items.get('elixir',0)+1}), "msg": "✨ Rare Elixir found! Fully restores HP & MP"},
    {"name": "Mystic Rune Attack", "chance": 0.02, "effect": lambda p: setattr(p,'attack_power', p.attack_power+2), "msg": "🔥 Mystic Rune! +2 Attack (next wave)"},
    {"name": "Mystic Rune Magic", "chance": 0.02, "effect": lambda p: setattr(p,'magic_power', p.magic_power+2), "msg": "❄️ Magical Crystal! +2 Magic (next wave)"},
]

# ---- Communs ----
COMMON_EVENTS = [
    {"name": f"Coins {i}", "chance": 0.01, "effect": lambda p: setattr(p,'gold', p.gold+random.randint(5,25)+p.level), "msg": f"💰 You found coins! +Gold"} for i in range(30)
] + [
    {"name": f"Potion {i}", "chance": 0.01, "effect": lambda p: p.items.update({'potion': p.items.get('potion',0)+1}), "msg": "🧪 You found a Potion!"} for i in range(20)
]

# ---- Pièges / Mini-combats ----
TRAP_COMBAT = [
    {"name": f"Trap {i}", "chance": 0.01, "effect": lambda p: setattr(p,'hp', max(1,p.hp-random.randint(5,20)-p.level)), "msg": "⚠️ Trap! Lost HP"} for i in range(20)
] + [
    {"name": f"Mini Enemy {i}", "chance": 0.01, "effect": lambda p: setattr(p,'hp', max(1,p.hp-random.randint(5,20)-p.level)), "msg": "👹 Ambushed by a rogue enemy! Lost HP"} for i in range(20)
]

# ---- Événements narratifs ----
NARRATIVE_EVENTS = [
    {"name": f"Narrative {i}", "chance": 0.01, "effect": lambda p: None, "msg": msg} 
    for i, msg in enumerate([
        "🌳 Rested under a tree, feeling refreshed.",
        "🌅 Inspired by scenery, gain morale boost (+1 Attack next wave).",
        "🦉 An owl hoots nearby. Calm moment.",
        "🌟 A shooting star passes! Feeling lucky.",
        "🍄 You found mushrooms. Safe, but nothing special.",
        "🌾 The path is clear, nothing happened.",
        "💨 A gentle breeze passes. You feel lucky."
    ]*15)  # répète pour atteindre 100+ events
]

# ---------- Combinaison finale ----------
EVENTS = EASTER_EGGS + [VENOM_SNAKE_EVENT] + RARE_EVENTS + COMMON_EVENTS + TRAP_COMBAT + NARRATIVE_EVENTS

# ----------------------- FONCTION DE SÉLECTION -----------------------
def random_event(player):
    """
    Sélectionne aléatoirement un événement parmi EVENTS selon leurs chances cumulatives.
    Retourne le message ou None.
    """
    r = random.random()
    cumulative = 0
    selected = None

    for event in EVENTS:
        cumulative += event["chance"]
        if r < cumulative:
            selected = event
            break

    if selected:
        selected["effect"](player)
        return selected["msg"]
    else:
        return None
