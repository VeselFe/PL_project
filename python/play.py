"""Консольные шашки. Запуск из корня проекта: python3 -m python.play."""

from time import perf_counter

from .bridge import game_to_c_state, request_c_move
from .train import load_model, save_model, learn, train
from .game import BLACK, DRAW, SIZE, WHITE, Game

FILES = "abcdefghijklmnopqrstuvwxyz"[:SIZE]
COLORS = {WHITE: "белые", BLACK: "чёрные"}


def parse_square(text):
    if len(text) != 2 or text[0] not in FILES or text[1] not in "123456789":
        raise ValueError
    y = int(text[1]) - 1
    if y >= SIZE:
        raise ValueError
    return FILES.index(text[0]), y


def label(square):
    x, y = square
    return FILES[x] + str(y + 1)


def show_board(board):
    print("\n ", *FILES)
    for y in reversed(range(SIZE)):
        print(y + 1, *(board.get((x, y), ".") for x in range(SIZE)))


def human_move(game):
    options = [f"{label(a)} {label(b)}" for a, b in game.legal_moves()]
    print("Допустимые ходы:", ", ".join(options))
    while True:
        line = input("Ваш ход (например, b2 a3) или q для выхода в меню: ").strip().lower()
        if line == "q":
            return None
        try:
            start, end = map(parse_square, line.split())
        except ValueError:
            print("Введите две клетки через пробел.")
            continue
        if (start, end) in game.legal_moves():
            return start, end
        print("Выберите ход из списка.")


def play(human_color):
    game = Game()
    model, games = load_model()
    history = []
    print(f'Загружено партий опыта: {games}')
    print("w — белые, b — чёрные, W и B — дамки.")
    turn_time = 0.0
    while True:
        show_board(game.board)
        result = game.result
        if result is not None:
            print("Ничья." if result == DRAW else f"Победили {COLORS[result]}.")
            learn(model, history, result)
            save_model(model, games + 1)
            print('Опыт партии сохранён.')
            return result

        player = game.player
        print("Ходят", COLORS[player])
        if game.forced is not None:
            print("Продолжение взятия с", label(game.forced))

        if player == human_color:
            move = human_move(game)
            if move is None:
                return None
        else:
            print("MCTS выбирает ход…", flush=True)
            start = perf_counter()
            move = request_c_move(game, model if games else None)
            turn_time += perf_counter() - start
            if move not in game.legal_moves():
                raise RuntimeError(f"MCTS вернул недопустимый ход {move!r}")
            print(f"MCTS: {label(move[0])} → {label(move[1])}")

        history.append(game_to_c_state(game))
        if not game.apply(move):
            raise RuntimeError(f"Не удалось применить ход {move!r}")

        # При серии прыжков суммируем время всех запросов за ход.
        if player != human_color and game.player != player:
            print(f"Время MCTS за весь ход: {turn_time:.3f} с")
            turn_time = 0.0


def main():
    while True:
        print(f"\nШашки {SIZE}×{SIZE}")
        print("1. Человек против MCTS")
        print("2. MCTS против MCTS (в разработке)")
        print("3. Обучение MCTS против MCTS")
        print("0. Выход")
        mode = input("> ").strip().lower()
        if mode in ("0", "q"):
            return
        if mode == "3":
            try:
                train(int(input("Сколько партий добавить? ")))
            except (ValueError, OSError, RuntimeError, AttributeError) as error:
                print(f"Ошибка обучения: {error}")
            continue
        if mode == "2":
            print("Режим пока недоступен.")
            continue
        if mode != "1":
            print("Выберите пункт 0–3.")
            continue

        while True:
            color = input("Ваш цвет: 1 — белые, 2 — чёрные, 0 — назад: ").strip()
            if color in ("0", "1", "2"):
                break
        if color == "0":
            continue
        try:
            play(WHITE if color == "1" else BLACK)
        except (ValueError, OSError, RuntimeError, ImportError, AttributeError) as error:
            print(f"Не удалось продолжить партию: {error}")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nВыход.")
