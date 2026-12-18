CC = gcc
FLAGS = -std=c11 -Wall -Wextra -Wpedantic -Iinclude
SRC = src/game.c src/mcts.c src/experience.c
HEADERS = $(wildcard include/*.h) src/game_internal.h
PYTHON = python3
LIB = libgame.so
SHARED = -shared -fPIC
TEST = test_game

ifeq ($(OS),Windows_NT)
    LIB = game.dll
    SHARED = -shared -Wl,--export-all-symbols
    TEST = test_game.exe
    PYTHON = python
else ifeq ($(shell uname -s),Darwin)
    LIB = libgame.dylib
    SHARED = -dynamiclib -fPIC
    CC = clang
endif

.PHONY: all test test-c test-python play clean
all: $(LIB)

$(LIB): $(SRC) $(HEADERS)
	$(CC) $(FLAGS) $(CFLAGS) $(SHARED) $(SRC) -o $@

$(TEST): tests/test_game.c $(SRC) $(HEADERS)
	$(CC) $(FLAGS) $(CFLAGS) tests/test_game.c $(SRC) -o $@

test: test-c test-python

test-c: $(TEST)
	./$(TEST)

test-python: $(LIB)
	$(PYTHON) tests/test_api.py

play: $(LIB)
	$(PYTHON) python/play.py

clean:
	$(PYTHON) -c "from pathlib import Path; [p.unlink() for p in map(Path, ['$(LIB)', '$(TEST)']) if p.is_file()]"
