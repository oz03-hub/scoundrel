import random
from scoundrel.deck import Deck, Card

MAX_HEALTH = 20


class GameState:
    def __init__(self):
        self.health = MAX_HEALTH
        self.weapon_value = 0
        self.weapon_kills = []
        self.used_health_this_room = False
        self.skipped_last_room = False

    def display_status(self):
        if self.weapon_value:
            weapon_str = f"\u2694  {self.weapon_value}"
            if self.weapon_kills:
                kills = ", ".join(str(k) for k in self.weapon_kills)
                weapon_str += f" (slain: {kills})"
        else:
            weapon_str = "\u2694  none"

        print(f"\nHP: {self.health}/{MAX_HEALTH}  |  {weapon_str}")

    def can_use_weapon_on(self, monster_value: int) -> bool:
        if self.weapon_value == 0:
            return False
        if not self.weapon_kills:
            return True
        return monster_value <= self.weapon_kills[-1]

    def handle_fight(self, card: Card):
        use_weapon = False
        if self.can_use_weapon_on(card.value):
            choice = input(f"  Use weapon ({self.weapon_value}) against {card}? (y/n): ").strip().lower()
            use_weapon = choice == "y"

        if use_weapon:
            damage = max(card.value - self.weapon_value, 0)
            self.weapon_kills.append(card.value)
            print(f"  Fought with weapon! Took {damage} damage.")
        else:
            damage = card.value
            print(f"  Fought bare-handed! Took {damage} damage.")

        self.health -= damage

    def handle_health(self, card: Card):
        if self.used_health_this_room:
            print("  Already used a health potion this room. No effect.")
            return
        old_health = self.health
        self.health = min(self.health + card.value, MAX_HEALTH)
        healed = self.health - old_health
        self.used_health_this_room = True
        print(f"  Healed {healed} HP.")

    def handle_weapon(self, card: Card):
        choice = input(f"   Equip weapon ({card.value}) (y), or discard(n)? (y/n): ").strip().lower()
        if choice == "n":
            return

        self.weapon_value = card.value
        self.weapon_kills = []
        print(f"  Equipped weapon with power {card.value}.")

    def handle_card(self, card: Card):
        print(f"  Resolving {card}...")
        if card.suit in ("clubs", "spades"):
            self.handle_fight(card)
        elif card.suit == "diamonds":
            self.handle_weapon(card)
        elif card.suit == "hearts":
            self.handle_health(card)

    def is_dead(self) -> bool:
        return self.health <= 0


SUIT_LABELS = {
    "hearts": "\033[91mPotion\033[0m",
    "diamonds": "\033[93mWeapon\033[0m",
    "spades": "\033[37mMonster\033[0m",
    "clubs": "\033[37mMonster\033[0m",
}


def display_room(room: list[Card]):
    print("\nRoom:")
    for i, card in enumerate(room):
        label = SUIT_LABELS.get(card.suit, "")
        print(f"  [{i}] {card}  {label}")


def get_card_choice(room: list[Card], can_skip: bool) -> int:
    """Returns index of chosen card, or -1 to skip the room."""
    options = ", ".join(str(i) for i in range(len(room)))
    skip_hint = ", s to skip room" if can_skip else ""
    while True:
        choice = input(f"  Pick a card ({options}{skip_hint}): ").strip().lower()
        if choice == "s" and can_skip:
            return -1
        try:
            idx = int(choice)
            if 0 <= idx < len(room):
                return idx
        except ValueError:
            pass
        print("  Invalid choice, try again.")


def get_keep_choice(room: list[Card]) -> int:
    """When skipping, ask which card to keep."""
    while True:
        choice = input(f"  Which card to keep? (0-{len(room)-1}): ").strip()
        try:
            idx = int(choice)
            if 0 <= idx < len(room):
                return idx
        except ValueError:
            pass
        print("  Invalid choice, try again.")


def main():
    deck = Deck()
    state = GameState()

    room = deck.draw(4)

    while True:
        state.used_health_this_room = False
        can_skip = not state.skipped_last_room and len(room) == 4

        picks = 3
        skipped = False

        for pick in range(picks):
            if state.is_dead():
                break
            if not room:
                break

            state.display_status()
            display_room(room)

            # Can only skip on first pick of a full room
            allow_skip = can_skip and pick == 0
            choice = get_card_choice(room, allow_skip)

            if choice == -1:
                keep_idx = get_keep_choice(room)
                kept_card = room[keep_idx]
                rest = [c for i, c in enumerate(room) if i != keep_idx]
                deck.add(rest)
                random.shuffle(deck.deck)
                room = [kept_card]
                skipped = True
                state.skipped_last_room = True
                print("  Skipped room. Shuffled 3 cards back into dungeon.")
                break

            card = room.pop(choice)
            state.handle_card(card)

        if state.is_dead():
            print("\n*** You died! ***")
            break

        if not skipped:
            state.skipped_last_room = False

        needed = 4 - len(room)
        room.extend(deck.draw(needed))

        if not room:
            print(f"\n*** Dungeon cleared! Final score: {state.health} HP ***")
            break

    state.display_status()


if __name__ == "__main__":
    main()
