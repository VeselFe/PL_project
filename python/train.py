import argparse
import csv
import time
from pathlib import Path
from tempfile import NamedTemporaryFile

from .bridge import (
    game_to_c_state, get_games_played, learn_from_game, load_experience,
    request_c_move, reset_experience, save_experience, set_seed
)
from .game import BLACK, DRAW, WHITE, Game

TRAINING_GAMES = 500
ITERATIONS = 50
SAVE_INTERVAL = 25

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "v2"
HEADER = ["game_number", "result", "actions", "iterations", "duration"]
RESULTS = {WHITE: "Победа белых", BLACK: "Победа чёрных", DRAW: "Ничья"}


def play_training_game( iterations ):
    """Сыграть партию и обучить модель по её результату"""
    game = Game()
    history = []
    result = game.result
    while( result is None ):
        history.append( game_to_c_state( game ) )
        move = request_c_move( game, iterations = iterations, use_experience = True )
        if( not game.apply( move ) ):
            raise RuntimeError(f"Недопустимый ход MCTS для {game.player}: {move}")
        result = game.result

    learn_from_game( history, result )
    return result, len( history )


def prepare_statistics( games_played ):
    """Оставить в журнале только партии сохранённой модели"""
    path = DATA_DIR / "training.csv"
    if( not path.exists() or path.stat().st_size == 0 ):
        return

    with path.open("r+", encoding="utf-8", newline="") as file:
        if( next(csv.reader([file.readline()])) != HEADER ):
            raise ValueError(f"Неизвестный формат журнала {path}")
        previous = 0
        while( True ):
            offset = file.tell()
            line = file.readline()
            if( not line ):
                break
            row = next(csv.reader([line]))
            if( not line.endswith("\n") ):
                file.truncate(offset)
                break
            number = int(row[0])
            if( number > games_played ):
                file.truncate(offset)
                break
            if( number <= previous or len(row) != len(HEADER) ):
                raise ValueError(f"Некорректная запись в {path}: {line.strip()}")
            previous = number


def save_statistics( game_number, result, actions, iterations, duration ):
    """Добавить одну завершённую партию в CSV"""
    path = DATA_DIR / "training.csv"
    with path.open("a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        if( file.tell() == 0 ):
            writer.writerow(HEADER)
        writer.writerow([game_number, RESULTS[result], actions, iterations, f"{duration:.6f}"])


def save_model( path ):
    """Заменить файл модели только после успешной записи"""
    with NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
    try:
        save_experience(temporary)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"Модель сохранена в {path}")


def is_checkpoint( number ):
    """Чаще сохранять модель в начале обучения."""
    if( number <= 100 ):
        return number % 10 == 0
    if( number <= 1000 ):
        return number % 100 == 0
    if( number <= 10000 ):
        return number % 500 == 0
    return number % 1000 == 0


def save_checkpoint( checkpoints ):
    """Сохранить отдельную версию модели, если её ещё нет."""
    number = get_games_played()
    path = checkpoints / f"experience_{number}.bin"
    if( not path.exists() ):
        save_model(path)


def train( games, iterations ):
    """Провести указанное количество дополнительных партий"""
    checkpoints = DATA_DIR / "checkpoints"
    checkpoints.mkdir(parents=True, exist_ok=True)
    model = DATA_DIR / "experience.bin"
    # Сброс затрагивает только память. Затем загружаем рабочую модель.
    if( not (checkpoints / "experience_0.bin").exists() ):
        reset_experience()
        save_checkpoint(checkpoints)

    if( model.exists() ):
        load_experience(model)
        print("Загружена существующая модель.")
    else:
        reset_experience()
        print("Создана новая модель.")

    previous = get_games_played()
    save_checkpoint(checkpoints)
    prepare_statistics(previous)
    print(f"Ранее сыграно партий: {previous}")
    print(f"Запланировано партий: {games} | Итераций MCTS на действие: {iterations}")

    counts = {WHITE: 0, BLACK: 0, DRAW: 0}
    total_duration = 0.0
    start = time.perf_counter()
    try:
        for completed in range(1, games + 1):
            game_start = time.perf_counter()
            result, actions = play_training_game(iterations)
            duration = time.perf_counter() - game_start
            counts[result] += 1
            total_duration += duration
            number = get_games_played()
            save_statistics(number, result, actions, iterations, duration)

            remaining = round(total_duration / completed * (games - completed))
            minutes, seconds = divmod(remaining, 60)
            print(f"[{completed}/{games}] Партия: {number} | {RESULTS[result]} | "
                  f"Действий: {actions} | Время: {duration:.2f} с | "
                  f"Осталось: {minutes:02d}:{seconds:02d}")

            if( number % SAVE_INTERVAL == 0 and completed < games ):
                save_model(model)
            if( is_checkpoint(number) ):
                save_checkpoint(checkpoints)
    except KeyboardInterrupt:
        print("\nОбучение прервано пользователем.")

    save_model(model)
    save_checkpoint(checkpoints)
    elapsed = time.perf_counter() - start
    played = sum(counts.values())
    print(f"Проведено партий: {played}")
    for result, count in counts.items():
        percent = 100 * count / played if played else 0
        print(f"{RESULTS[result]}: {count} ({percent:.2f}%)")
    average = total_duration / played if played else 0
    print(f"Средняя продолжительность партии: {average:.2f} с")
    print(f"Общее время обучения: {elapsed:.2f} с")
    print(f"Всего партий модели: {get_games_played()}")
    print(f"Файл модели: {model}")


def positive_int( value ):
    """Проверить целочисленный аргумент командной строки"""
    number = int(value)
    if( number <= 0 ):
        raise argparse.ArgumentTypeError("ожидается положительное целое число")
    return number


def main():
    """Запустить обучение"""
    set_seed(time.time_ns() & 0xFFFFFFFF)

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--games", type=positive_int, default=TRAINING_GAMES,
                        help="количество дополнительных партий")
    parser.add_argument("--iterations", type=positive_int, default=ITERATIONS,
                        help="число итераций MCTS на действие")
    args = parser.parse_args()
    if( args.iterations > 2147483647 ):
        parser.error("--iterations превышает максимальное значение int в C")
    train(args.games, args.iterations)


if __name__ == "__main__":
    main()
