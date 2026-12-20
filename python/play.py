import time

from .game import BLACK, DRAW, SIZE, WHITE, Game
from .bridge import request_c_move

FILES = "abcdef"
COLORS = {
    WHITE: "белые", 
    BLACK: "чёрные"
}


def parse_square( text ):
    if( len( text ) != 2 or text[0] not in FILES or text[1] not in "123456" ):
        raise ValueError
    return FILES.index( text[0] ), int( text[1] ) - 1


def label( square ):
    x, y = square
    return FILES[x] + str( y + 1 )


def show_board( board ):
    print("\n ", *FILES)
    for y in reversed( range( SIZE ) ):
        print(y + 1, *(board.get((x, y), ".") for x in range( SIZE )))


def play():
    game = Game()
    print("w — белые, b — чёрные, W и B — дамки. Для выхода введите q.")
    while True:
        show_board( game.board )
        result = game.result
        if( result is not None ):
            print("Ничья." if result == DRAW else f"Победили {COLORS[result]}.")
            return

        print("Ходят", COLORS[game.player])
        if( game.forced is not None ):
            print("Продолжите взятие с клетки", label( game.forced ))
        options = [f"{label(a)} {label(b)}" for a, b in game.legal_moves()]
        print("Допустимые ходы:", ", ".join( options ))
        line = input( "Откуда куда (например, b2 a3): " ).strip().lower()
        if( line == "q" ):
            return
        try:
            start, end = map( parse_square, line.split() )
        except ValueError:
            print("Введите две клетки от a1 до f6 через пробел.")
            continue
        if( not game.apply(( start, end )) ):
            print("Недопустимый ход. Выберите один из вариантов.")


if __name__ == "__main__":
    try:
        play()
    except( EOFError, KeyboardInterrupt ):
        print()
