from game_api import Game, SIDE, WHITE, BLACK, DRAW, PLAYING

COLORS = {WHITE: "белые", BLACK: "чёрные"}
SYMBOLS = {0: ".", WHITE: "w", BLACK: "b", 2: "W", -2: "B"}


def square(text):
    if len(text) != 2 or text[0] not in "abcdef" or text[1] not in "123456":
        raise ValueError
    return (int(text[1]) - 1) * SIDE + "abcdef".index(text[0])


def label(index):
    return "abcdef"[index % SIDE] + str(index // SIDE + 1)


def display(cells):
    print("\n  a b c d e f")
    for row in reversed(range(SIDE)):
        print(row + 1, *(SYMBOLS[p] for p in cells[row * SIDE:(row + 1) * SIDE]))


def play(game):
    print("w — белые, b — чёрные, W и B — дамки. Для выхода введите q.")
    while True:
        display(game.board())
        result = game.result()
        if result != PLAYING:
            print("Ничья." if result == DRAW else f"Победили {COLORS[result]}.")
            return
        print("Ходят", COLORS[game.player()])
        forced = game.forced()
        if forced != -1:
            print("Продолжите взятие с", label(forced))
        print("Варианты:", ", ".join(f"{label(a)} {label(b)}" for a, b in game.moves()))
        line = input("Откуда куда (например, b2 a3): ").strip().lower()
        if line == "q":
            return
        try:
            start, end = map(square, line.split())
        except ValueError:
            print("Введите две клетки от a1 до f6 через пробел.")
            continue
        if not game.apply(start, end):
            print("Недопустимый ход. Выберите один из вариантов.")


if __name__ == "__main__":
    try:
        with Game() as game:
            play(game)
    except (EOFError, KeyboardInterrupt):
        print()
