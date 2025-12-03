from items import POTION, ELIXIR, ANTIDOTE, BOMB, RARE_CRYSTAL, BOMB_PLUS, HP_POTION, MP_POTION

import random

class Shop:
    def __init__(self):
        self.inventory = {
            "potion": (POTION, 10),
            "elixir": (ELIXIR, 2),
            "antidote": (ANTIDOTE, 5),
            "bomb": (BOMB, 2),
            "rare_crystal": (RARE_CRYSTAL, 1),
            "hp_potion": (HP_POTION, 5),
            "mp_potion": (MP_POTION, 5),
            "bomb_plus": (BOMB_PLUS, 1)
        }

    # --- Affichage du shop ---
    def display(self):
        lines = ["🛒 Welcome to the Shop!"]
        for key, (item, qty) in self.inventory.items():
            lines.append(f"{item.name} ({key}): {item.price} Gold - {item.description} (Stock: {qty})")
        return "\n".join(lines)

    # --- Achat ---
    def buy(self, player, key, quantity=1):
        if key not in self.inventory:
            return False, "❌ Item not found."
        item, stock = self.inventory[key]
        if stock < quantity:
            return False, f"❌ Not enough stock. Only {stock} left."
        total_price = item.price * quantity
        if player.gold < total_price:
            return False, "❌ Not enough gold."
        
        player.gold -= total_price
        player.items[key] = player.items.get(key, 0) + quantity
        self.inventory[key] = (item, stock - quantity)
        return True, f"✅ Bought {quantity} x {item.name} for {total_price} Gold."

    # --- Vente ---
    def sell(self, player, key, quantity=1):
        if key not in player.items or player.items[key] < quantity:
            return False, "❌ You don't have enough items."
        
        item = self.inventory.get(key, (None, 0))[0] or player.items.get(key)
        sell_price = (item.price // 2) * quantity
        
        player.gold += sell_price
        player.items[key] -= quantity
        if player.items[key] <= 0:
            del player.items[key]
        
        # Restock shop
        if key in self.inventory:
            shop_item, shop_stock = self.inventory[key]
            self.inventory[key] = (shop_item, shop_stock + quantity)
        else:
            self.inventory[key] = (item, quantity)
        
        return True, f"💰 Sold {quantity} x {item.name} for {sell_price} Gold."

    # --- Restock aléatoire ou automatique ---
    def restock(self):
        for key, (item, stock) in self.inventory.items():
            restock_amount = random.randint(1, 5)
            self.inventory[key] = (item, stock + restock_amount)

    # --- Remise surprise ---
    def surprise_discount(self):
        if random.random() < 0.1:  # 10% chance
            key = random.choice(list(self.inventory.keys()))
            item, stock = self.inventory[key]
            discount = max(1, item.price // 2)
            self.inventory[key] = (item, stock)  # reste le même stock
            return f"🎉 Surprise! {item.name} is half price! (-{discount} Gold)"
        return None

    # --- Objet ultra rare occasionnel ---
    def rare_spawn(self):
        if random.random() < 0.02:  # 2% chance
            self.inventory['ultra_rare_gem'] = (RARE_CRYSTAL, 1)
            return "💎 An Ultra Rare Gem appeared in the shop! Don't miss it!"
        return None
