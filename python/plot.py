"""Построение графиков по журналам без загрузки C-библиотеки."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

DATA = Path(__file__).resolve().parents[1] / "data" / "v2"
BLUE, GREEN, ORANGE = "#2358AE", "#008574", "#C55B19"


def rows( path ):
    with path.open(encoding="utf-8-sig", newline="") as file:
        yield from csv.DictReader(file)


def save( fig, path ):
    for ax in fig.axes:
        ax.grid(axis="y", alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(path, dpi=170, bbox_inches="tight")
    plt.close(fig)
    print(path)


def training( path, window, out ):
    data = list(rows(path))
    if not data:
        raise ValueError(f"Журнал пуст {path}")
    groups = [data[i:i+window] for i in range(0, len(data), window)]
    x = [int(group[-1]["game_number"]) for group in groups]
    fig, (a, b, c) = plt.subplots(3, 1, figsize=(10, 8), sharex=True,
                                   layout="constrained")
    a.set_title(f"Игра с самим собой · группы до {window} партий", loc="left")
    for label, color in zip(["Победа белых", "Победа чёрных", "Ничья"], [BLUE, GREEN, ORANGE]):
        y = [100 * mean(row["result"] == label for row in group) for group in groups]
        a.plot(x, y, ".-", label=label, color=color)
    a.set_ylim(0, 100)
    a.yaxis.set_major_formatter(PercentFormatter())
    a.legend(ncol=3, fontsize=9)
    for ax, key, label, color in [(b, "actions", "Действий за партию", BLUE),
                                  (c, "duration", "Секунд на партию", GREEN)]:
        y = [mean(float(row[key]) for row in group) for group in groups]
        ax.plot(x, y, ".-", color=color)
        ax.set_ylabel(label)
        ax.set_ylim(bottom=0)
    c.set_xlabel("Номер последней партии в группе")
    save(fig, out / "training.png")


def comparison( path, out ):
    pairs = defaultdict(dict)
    budgets = set()
    for row in rows(path):
        budgets.add(int(row["iterations"]))
        key = int(row["checkpoint"]), int(row["seed"])
        color = row["color"]
        if color in pairs[key]:
            raise ValueError(f"Повтор партии {key}, цвет {color}")
        pairs[key][color] = float(row["score"])
    if len(budgets) != 1:
        raise ValueError("Нужна непустая серия с одним бюджетом поиска")
    by_model = defaultdict(list)
    for (n, seed), pair in pairs.items():
        if set(pair) != {"w", "b"}:
            raise ValueError(f"Нет пары для модели {n}, seed={seed}")
        by_model[n].append(100 * mean(pair.values()))
    x = sorted(by_model)
    y = [mean(by_model[n]) for n in x]
    fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
    ax.axhline(50, ls="--", color="#677487", label="Равный результат")
    ax.plot(x, y, "o-", color=BLUE, label="Очки модели")
    # Единица наблюдения — пара партий с обменом цветами.
    if all(len(v) >= 2 for v in by_model.values()):
        errors = [stdev(by_model[n]) / len(by_model[n])**0.5 for n in x]
        ax.errorbar(x, y, yerr=errors, fmt="none", capsize=3, color=BLUE,
                    label="±1 стандартная ошибка по парам")
    ax.set_title(f"Модель против базового MCTS · {budgets.pop()} итераций на действие")
    ax.set_xlabel("Обучающих партий")
    ax.set_ylabel("Доля набранных очков")
    ax.yaxis.set_major_formatter(PercentFormatter())
    ax.set_ylim(0, 100)
    ax.legend(fontsize=9)
    save(fig, out / "comparison.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--window", type=int, default=100)
    parser.add_argument("--training", type=Path, default=DATA / "training.csv")
    parser.add_argument("--comparison", type=Path, default=DATA / "comparison.csv")
    parser.add_argument("--out", type=Path, default=DATA / "plots")
    args = parser.parse_args()
    if args.window < 1:
        parser.error("--window должно быть положительным")
    args.out.mkdir(parents=True, exist_ok=True)
    if not args.training.exists() and not args.comparison.exists():
        parser.error("Нет журналов обучения или оценки")
    if args.training.exists():
        training(args.training, args.window, args.out)
    if args.comparison.exists():
        comparison(args.comparison, args.out)


if __name__ == "__main__":
    main()
