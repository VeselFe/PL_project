import argparse
import csv
import re
from pathlib import Path
from time import perf_counter
from tempfile import NamedTemporaryFile

from .bridge import get_games_played, load_experience, request_c_move, set_seed
from .game import BLACK, DRAW, WHITE, Game

DATA = Path(__file__).resolve().parents[1] / "data" / "v2"
HEADER = ["checkpoint", "iterations", "seed", "color", "result", "score",
          "actions", "duration"]


def play_game( color, iterations, seed ):
    """Оба игрока получают одинаковый бюджет на каждое действие."""
    set_seed(seed)
    game = Game()
    actions = 0
    start = perf_counter()
    while game.result is None:
        move = request_c_move(game, iterations=iterations,
                              use_experience=(game.player == color))
        if not game.apply(move):
            raise RuntimeError(f"Недопустимый ход {move}, seed={seed}, цвет модели={color}")
        actions += 1
    score = 0.5 if game.result == DRAW else float(game.result == color)
    return game.result, score, actions, perf_counter() - start


def find_models( selected ):
    models = {}
    for path in (DATA / "checkpoints").glob("experience_*.bin"):
        match = re.fullmatch(r"experience_([0-9]+)\.bin", path.name)
        if match:
            models[int(match[1])] = path
    numbers = sorted(models if selected is None else set(selected))
    if not numbers:
        raise SystemExit(f"Нет контрольных точек в {DATA / 'checkpoints'}")
    missing = sorted(set(numbers) - models.keys())
    if missing:
        raise SystemExit(f"Отсутствуют контрольные точки {missing}")
    return [(n, models[n]) for n in numbers]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--games", type=int, default=200, help="партий на модель, чётное число")
    parser.add_argument("--iterations", type=int, default=50)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--checkpoints", nargs="+", type=int, help="по умолчанию все найденные")
    parser.add_argument("--output", type=Path, default=DATA / "comparison.csv")
    args = parser.parse_args()
    if args.games < 2 or args.games % 2:
        parser.error("--games должно быть положительным чётным числом")
    if not 1 <= args.iterations <= 2147483647:
        parser.error("Некорректное число итераций")
    if args.seed < 0 or args.seed + args.games // 2 > 2**32:
        parser.error("Набор seed выходит за границы uint32")
    models = find_models(args.checkpoints)
    output = args.output.resolve()
    if output.suffix != ".csv" or output == (DATA / "training.csv").resolve():
        parser.error("Укажите отдельный CSV для результатов оценки")
    output.parent.mkdir(parents=True, exist_ok=True)
    # Предыдущий отчёт сохраняется до успешного завершения всей серии.
    file = NamedTemporaryFile(mode="w", newline="", encoding="utf-8",
                              dir=output.parent, delete=False)
    tmp = Path(file.name)
    try:
        with file:
            writer = csv.writer(file)
            writer.writerow(HEADER)
            for n, path in models:
                load_experience(path)
                if get_games_played() != n:
                    raise ValueError(f"Номер модели не совпадает с именем {path}")
                scores = []
                for seed in range(args.seed, args.seed + args.games // 2):
                    # Одинаковый seed для обеих расстановок цветов и всех моделей.
                    for color in (WHITE, BLACK):
                        result, score, actions, duration = play_game(color, args.iterations, seed)
                        writer.writerow([n, args.iterations, seed, color, result, score,
                                         actions, round(duration, 6)])
                        scores.append(score)
                print(f"Модель {n:6d} | В/Н/П {scores.count(1)}/{scores.count(0.5)}/"
                      f"{scores.count(0)} | Очки {100 * sum(scores) / len(scores):.1f}%",
                      flush=True)
        tmp.replace(output)
    finally:
        tmp.unlink(missing_ok=True)
    print(f"Результаты записаны в {output}")


if __name__ == "__main__":
    main()
