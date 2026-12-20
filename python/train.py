"""Обучение на завершённых партиях. Запуск: python3 -m python.train --games 100."""
import argparse
import ctypes
import hashlib
import json
import math
import random
from pathlib import Path

from .bridge import CGameState, Experience, game_to_c_state, load_data_layer, request_c_move
from .game import BLACK, WHITE, DRAW, Game

ROOT = Path(__file__).resolve().parents[1]
# Изменение правил создаёт отдельный файл опыта.
RULES = hashlib.sha256((ROOT / "python/game.py").read_bytes()).hexdigest()[:12]
DEFAULT_PATH = ROOT / f"experience-{RULES}.json"
RESULTS = {WHITE: 11, BLACK: 12, DRAW: 13}  # GameResult из game_rules.h


def load_model(path=DEFAULT_PATH):
    model = Experience()
    if not path.exists():
        return model, 0
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("version") != 1 or data.get("rules") != RULES:
        raise ValueError("Несовместимая версия опыта")
    weights, games = data.get("weights"), data.get("games")
    if (type(games) is not int or games < 0 or not isinstance(weights, list)
            or len(weights) != len(model.weights)
            or not all(type(w) in (int, float) and abs(w) < 1e10 and math.isfinite(w) for w in weights)):
        raise ValueError("Повреждены веса или счётчик партий")
    model.weights[:] = weights
    return model, games


def save_model(model, games, path=DEFAULT_PATH):
    data = dict(version=1, rules=RULES, games=games, weights=list(model.weights))
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(data, indent=2, allow_nan=False), encoding="utf-8")
    temp.replace(path)


def learn(model, history, result):
    states = (CGameState * len(history))(*history)
    status = load_data_layer().experience_learn(
        ctypes.byref(model), states, len(history), RESULTS[result]
    )
    if status:
        raise RuntimeError(f"Ошибка обучения: {status}")


def train(games=10, iterations=50, seed=42, path=DEFAULT_PATH):
    if games < 1 or iterations < 1:
        raise ValueError("Число партий и итераций должно быть положительным")
    model, completed = load_model(path)
    for number in range(completed + 1, completed + games + 1):
        rng = random.Random(seed + number)
        load_data_layer().mcts_seed(rng.getrandbits(32))
        game = Game()
        history = []
        while game.result is None:
            history.append(game_to_c_state(game))
            # 10% случайных действий для разнообразия обучающих партий.
            if rng.random() < 0.1:
                move = rng.choice(game.legal_moves())
            else:
                move = request_c_move(game, model if number > 1 else None, iterations)
            if not game.apply(move):
                raise RuntimeError(f"Недопустимый ход MCTS: {move}")
        learn(model, history, game.result)
        save_model(model, number, path)
        print(f"Партия {number}: {game.result}, действий {len(history)}", flush=True)
    print("Опыт сохранён:", path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--games", type=int, default=10)
    parser.add_argument("--iterations", type=int, default=50)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    train(args.games, args.iterations, args.seed)
