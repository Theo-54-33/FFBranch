# ------------------- items.py -------------------
class Item:
    def __init__(self, name, description, price=0, type="consumable", effect=None, max_stack=99):
        """
        name : nom de l'objet
        description : description pour le joueur
        price : prix d'achat au shop
        type : "consumable", "equipment", "rare", "egg", etc.
        effect : fonction à appliquer sur le joueur (player) lors de l'utilisation
        max_stack : quantité maximale pouvant être empilée
        """
        self.name = name
        self.description = description
        self.price = price
        self.type = type
        self.effect = effect
        self.max_stack = max_stack

    def use(self, player):
        """Appliquer l'effet de l'objet sur le joueur si défini"""
        if callable(self.effect):
            return self.effect(player)
        return None

# ------------------- Objets communs -------------------
POTION = Item(
    "Potion", 
    "Restores 50 HP", 
    price=12, 
    type="consumable",
    effect=lambda p: setattr(p, 'hp', min(p.max_hp, p.hp + 50)),
    max_stack=20
)

ELIXIR = Item(
    "Elixir", 
    "Fully restores HP and MP", 
    price=60, 
    type="consumable",
    effect=lambda p: (setattr(p, 'hp', p.max_hp), setattr(p, 'mp', p.max_mp)),
    max_stack=5
)

ANTIDOTE = Item(
    "Antidote", 
    "Cures poison", 
    price=15, 
    type="consumable",
    effect=lambda p: setattr(p, 'status', None), 
    max_stack=10
)

BOMB = Item(
    "Bomb", 
    "Damages all enemies", 
    price=40, 
    type="consumable", 
    max_stack=5
)

# ------------------- Objets rares -------------------
RARE_CRYSTAL = Item(
    "Rare Crystal", 
    "Can be sold or used for crafting", 
    price=200, 
    type="rare", 
    max_stack=2
)

# ------------------- Easter Eggs -------------------
CHOC_O_FEATHER = Item(
    "Chocobo Feather", 
    "Increases speed temporarily", 
    price=0, 
    type="egg",
    effect=lambda p: setattr(p, 'speed', getattr(p, 'speed', 10) + 5),
    max_stack=1
)

VENOM_SNAKE_TOKEN = Item(
    "Venom Snake Token", 
    "Ultra rare Easter Egg: transforms your hero into Venom Snake +5 level", 
    price=0, 
    type="egg",
    effect=lambda p: (
        setattr(p, 'level', p.level + 5),
        setattr(p, 'name', 'Venom Snake'),
        setattr(p, 'attack_power', p.attack_power + 10),
        setattr(p, 'magic_power', p.magic_power + 10)
    ),
    max_stack=1
)

# ------------------- Autres objets utiles -------------------
HP_POTION = Item(
    "HP Potion", 
    "Restores 100 HP", 
    price=25, 
    type="consumable",
    effect=lambda p: setattr(p, 'hp', min(p.max_hp, p.hp + 100)),
    max_stack=10
)

MP_POTION = Item(
    "MP Potion", 
    "Restores 50 MP", 
    price=20, 
    type="consumable",
    effect=lambda p: setattr(p, 'mp', min(p.max_mp, p.mp + 50)),
    max_stack=10
)

BOMB_PLUS = Item(
    "Bomb+", 
    "Damages all enemies heavily", 
    price=80, 
    type="consumable",
    max_stack=3
)
# Note: Additional items can be defined similarly.
