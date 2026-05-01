import random
import json
import os

class Player:
    def __init__(self, name):
        self.name = name
        self.gems = {"Black": 0, "Blue": 0, "Green": 0, "Red": 0, "White": 0, "Gold": 0}
        self.bonuses = {"Black": 0, "Blue": 0, "Green": 0, "Red": 0, "White": 0}
        self.points = 0
        self.reserved_cards = []
        self.nobles = []

class SplendorManager:
    def __init__(self, player_count):
        self.total_players = player_count
        self.players = [Player(f"Player {i+1}") for i in range(player_count)]
        self.current_player_idx = 0
        self.gem_pool = self._setup_gems(player_count)
        self.board = {"lv1": [], "lv2": [], "lv3": []}
        self.decks = {"lv1": [], "lv2": [], "lv3": []}
        self.nobles = []
        self.selected_gems = []
        self.discard_mode = False
        self._load_data()

    def _setup_gems(self, count):
        counts = {2: 4, 3: 5, 4: 7}
        p = {c: counts[count] for c in ["Black", "Blue", "Green", "Red", "White"]}
        p["Gold"] = 5
        return p

    def _load_data(self):
        try:
            with open('data/noble.json', 'r') as f:
                noble_list = json.load(f).get('noble', [])
                for i, noble in enumerate(noble_list):
                    noble['img_path'] = os.path.join("images", "noble", f"noble_{i}.png")
                self.nobles = random.sample(noble_list, self.total_players + 1)

            for lv in ["lv1", "lv2", "lv3"]:
                with open(f'data/{lv}.json', 'r') as f:
                    all_cards = json.load(f).get(lv, [])
                    color_counts = {"Black": 0, "Blue": 0, "Green": 0, "Red": 0, "White": 0}
                    for card in all_cards:
                        color = card.get('color', 'White')
                        card['img_path'] = os.path.join("images", lv, f"{color}_{color_counts[color]}.png")
                        color_counts[color] += 1
                    random.shuffle(all_cards)
                    self.board[lv] = [all_cards.pop() for _ in range(4) if all_cards]
                    self.decks[lv] = all_cards
        except Exception as e:
            print(f"Data Load Error: {e}")

    def handle_gem_selection(self, color):
        if color == "Gold" or self.gem_pool[color] <= 0: return
        self.selected_gems.append(color)
        if len(set(self.selected_gems)) == 3:
            self.confirm_gem_take(self.selected_gems)
        elif len(self.selected_gems) == 2 and self.selected_gems[0] == self.selected_gems[1]:
            if self.gem_pool[color] >= 4: self.confirm_gem_take([color, color])
            else: self.selected_gems.pop()

    def remove_gem_selection(self, color):
        if color in self.selected_gems: self.selected_gems.remove(color)

    def confirm_gem_take(self, colors):
        p = self.players[self.current_player_idx]
        for c in colors:
            self.gem_pool[c] -= 1
            p.gems[c] += 1
        self.next_turn()

    def can_afford(self, player, card):
        cost = card['cost'][0]
        gold_needed = 0
        for color, amount in cost.items():
            power = player.gems[color] + player.bonuses[color]
            if power < amount: gold_needed += (amount - power)
        return gold_needed <= player.gems["Gold"]

    def process_purchase(self, player, card):
        cost = card['cost'][0]
        for color, amount in cost.items():
            net_cost = max(0, amount - player.bonuses[color])
            if player.gems[color] >= net_cost:
                player.gems[color] -= net_cost
                self.gem_pool[color] += net_cost
            else:
                diff = net_cost - player.gems[color]
                self.gem_pool[color] += player.gems[color]
                player.gems[color] = 0
                player.gems["Gold"] -= diff
                self.gem_pool["Gold"] += diff
        player.bonuses[card['color']] += 1
        player.points += card.get('point', 0)
        self.next_turn()

    def buy_board_card(self, lv, idx):
        player = self.players[self.current_player_idx]
        card = self.board[lv][idx]
        if self.can_afford(player, card):
            self.process_purchase(player, card)
            if self.decks[lv]: self.board[lv][idx] = self.decks[lv].pop()
            else: self.board[lv].pop(idx)

    def reserve_card(self, lv, idx):
        player = self.players[self.current_player_idx]
        if len(player.reserved_cards) < 3:
            card = self.board[lv].pop(idx)
            player.reserved_cards.append(card)
            if self.gem_pool["Gold"] > 0:
                self.gem_pool["Gold"] -= 1
                player.gems["Gold"] += 1
            if self.decks[lv]: self.board[lv].insert(idx, self.decks[lv].pop())
            self.next_turn()

    def check_noble(self):
        player = self.players[self.current_player_idx]
        color_map = {"black": "Black", "blue": "Blue", "green": "Green", "red": "Red", "white": "White"}
        for i, noble in enumerate(self.nobles):
            eligible = True
            for json_key, req_val in noble.items():
                if json_key in color_map and player.bonuses[color_map[json_key]] < req_val:
                    eligible = False; break
            if eligible:
                player.nobles.append(self.nobles.pop(i))
                player.points += 3
                break

    def next_turn(self):
        self.check_noble()
        if any(p.points >= 15 for p in self.players) and self.current_player_idx == self.total_players - 1:
            return "GAME_OVER"

        if sum(self.players[self.current_player_idx].gems.values()) > 10:
            self.discard_mode = True
            return "DISCARD"
        else:
            self.discard_mode = False
            self.current_player_idx = (self.current_player_idx + 1) % self.total_players
            self.selected_gems = []
            return "CONTINUE"

    def discard(self, color):
        p = self.players[self.current_player_idx]
        if p.gems[color] > 0:
            p.gems[color] -= 1
            self.gem_pool[color] += 1
            if sum(p.gems.values()) <= 10:
                return self.next_turn()
        return "DISCARD"