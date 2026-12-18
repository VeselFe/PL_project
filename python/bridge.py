def encode_state(game):
    """Преобразовать состояние игры в будущий формат обмена с C."""
    raise NotImplementedError


def request_move(state):
    """Передать состояние C-агенту и запросить его ход."""
    raise NotImplementedError


def decode_move(response):
    """Преобразовать ответ агента в ход Python."""
    raise NotImplementedError
