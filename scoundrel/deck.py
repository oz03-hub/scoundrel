import random


SUIT_SYMBOLS = {
    "hearts": "\033[91m\u2665\033[0m",
    "diamonds": "\033[91m\u2666\033[0m",
    "spades": "\033[97m\u2660\033[0m",
    "clubs": "\033[97m\u2663\033[0m",
}

FACE_NAMES = {11: "J", 12: "Q", 13: "K", 14: "A"}


class Card:
    def __init__(self, suit: str, value: int):
        self.suit = suit
        self.value = value

    @property
    def display_value(self) -> str:
        return FACE_NAMES.get(self.value, str(self.value))

    def __repr__(self):
        symbol = SUIT_SYMBOLS.get(self.suit, self.suit)
        return f"{self.display_value} {symbol}"


class Deck:
    def __init__(self, k_shuffles: int = 1):
        self.deck = []
        suits = ["hearts", "diamonds", "spades", "clubs"]
        values = list(range(2, 15))  # 2 to Ace (14)

        for suit in suits:
            for value in values:
                self.deck.append(Card(suit, value))

        for _ in range(k_shuffles):
            random.shuffle(self.deck)

    def is_empty(self) -> bool:
        return len(self.deck) == 0

    def draw(self, n: int = 1) -> list[Card]:
        return [self.deck.pop(0) for _ in range(min(len(self.deck), n))]

    def add(self, cards: list[Card]) -> None:
        self.deck.extend(cards)
