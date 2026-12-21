from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple

SIZE = 6
DRAW_LIMIT = 80
WHITE, BLACK, DRAW = "w", "b", "draw"
Square = Tuple[int, int]
Move = Tuple[Square, Square]


def initial_board():
    board = {}
    for y in (0, 1, 4, 5):
        for x in range( SIZE ):
            if( (x + y) % 2 == 0 ):
                board[x, y] = WHITE if y < 2 else BLACK
    return board

def inside( x, y ):
    return 0 <= x < SIZE and 0 <= y < SIZE

@dataclass
class Game:
    board: Dict[Square, str] = field( default_factory = initial_board )
    player: str = WHITE
    forced: Optional[Square] = None
    quiet_turns: int = 0

    def _jumps( self, start ):
        x, y = start
        jumps = []
        king = self.board[start].isupper()
        for dx in ( -1, 1 ):
            for dy in ( -1, 1 ):
                px, py = x + dx, y + dy
                while king and inside(px, py) and (px, py) not in self.board:
                    px += dx
                    py += dy

                # Проверяем наличие фигуры противника
                piece = self.board.get((px, py))
                if piece is None or piece.lower() == self.player:
                    continue

                px += dx
                py += dy

                while inside(px, py) and (px, py) not in self.board:
                    jumps.append((start, (px, py)))
                    if not king:
                        break
                    px += dx
                    py += dy
        return jumps

    def _moves( self ):
        """Ходы по положению фигур, до проверки счётчика ничьей."""
        if self.forced is not None:
            return self._jumps( self.forced )

        own = [pos for pos, piece in self.board.items() if piece.lower() == self.player]
        jumps = [move for pos in own for move in self._jumps( pos )]
        if jumps:
            return jumps

        steps = []
        forward = 1 if self.player == WHITE else -1
        for x, y in own:
            king = self.board[x, y].isupper()
            directions = (-1, 1) if king else (forward,)
            for dy in directions:
                for dx in (-1, 1):
                    px, py = x + dx, y + dy
                    while inside(px, py) and (px, py) not in self.board:
                        steps.append(((x, y), (px, py)))

                        if not king:
                            break

                        px += dx
                        py += dy
        return steps

    def legal_moves( self ):
        if( self.quiet_turns >= DRAW_LIMIT ):
            return []
        return self._moves()

    @property
    def opponent( self ):
        return BLACK if self.player == WHITE else WHITE

    @property
    def result( self ):
        """Цвет победителя"""
        if( not self._moves() ):
            return self.opponent
        if( self.quiet_turns >= DRAW_LIMIT ):
            return DRAW
        return None

    def apply( self, move: Move ) -> bool:
        """Применить один шаг или прыжок. При отказе позиция не меняется"""
        if( move not in self.legal_moves() ):
            return False

        start, end = move
        x, y = start
        nx, ny = end
        piece = self.board.pop( start )
        capture = False

        # Определение направления движения
        dx = 1 if nx > x else -1
        dy = 1 if ny > y else -1
        for distance in range(1, abs(nx - x)):
            pos = (x + distance * dx, y + distance * dy)
            if pos in self.board:
                del self.board[pos]
                capture = True
                break
                
        last_row = SIZE - 1 if ( self.player == WHITE ) else 0
        promoted = piece.islower() and ( ny == last_row )
        self.board[end] = piece.upper() if promoted else piece
        self.quiet_turns = 0 if ( capture or promoted ) else self.quiet_turns + 1

        # Новая дамка завершает ход, даже если с этой клетки можно взять ещё.
        if( capture and not promoted and self._jumps( end ) ):
            self.forced = end
        else:
            self.forced = None
            self.player = self.opponent
        return True
