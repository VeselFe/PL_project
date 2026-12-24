from python.game import Game
from python.bridge import (
    game_to_c_state,
    request_c_move,
    learn_from_game,
    save_experience,
    load_experience,
    reset_experience,
    get_games_played,
)


def main():
    reset_experience()

    assert get_games_played() == 0

    game = Game()
    history = []

    while game.result is None:
        history.append( game_to_c_state( game ) )
        move = request_c_move( game, iterations=50 )
        if not game.apply( move ):
            raise RuntimeError(f"Недопустимый ход {move}")

    print("Результат партии:", game.result)
    print("Количество действий:", len( history ))

    learn_from_game( history, game.result )

    assert get_games_played() == 1
    print("Обучение прошло успешно")

    save_experience("test_experience.bin")
    print("Опыт сохранён")

    reset_experience()

    assert get_games_played() == 0
    print("Опыт сброшен")

    load_experience("test_experience.bin")

    assert get_games_played() == 1
    print("Опыт загружен")

    print("Все проверки пройдены")


if __name__ == "__main__":
    main()