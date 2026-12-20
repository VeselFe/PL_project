CC := gcc
PYTHON := python3

SRC_DIR := c/src
INC_DIR := c/include
OBJ_DIR := c/obj

CFLAGS := -std=c11 -Wall -O2 -fPIC -I$(INC_DIR)
LDFLAGS := -shared
LDLIBS := -lm

TARGET := data_layer.dll

SOURCES := $(SRC_DIR)/data_layer.c \
           $(SRC_DIR)/game_rules.c \
           $(SRC_DIR)/mcts.c \
           $(SRC_DIR)/experience.c

HEADERS := $(wildcard $(INC_DIR)/*.h)
OBJECTS := $(patsubst $(SRC_DIR)/%.c,$(OBJ_DIR)/%.o,$(SOURCES))

.PHONY: all clean rebuild run test train

all: $(TARGET)

$(TARGET): $(OBJECTS)
	$(CC) $(LDFLAGS) $^ -o $@ $(LDLIBS)

$(OBJ_DIR)/%.o: $(SRC_DIR)/%.c $(HEADERS) | $(OBJ_DIR)
	$(CC) $(CFLAGS) -c $< -o $@

$(OBJ_DIR):
	mkdir "$(OBJ_DIR)"

run: $(TARGET)
	$(PYTHON) -m python.play

train: $(TARGET)
	$(PYTHON) -m python.train

test: $(TARGET)
	$(CC) $(CFLAGS) tests/test_mcts.c $(SRC_DIR)/game_rules.c $(SRC_DIR)/experience.c -o $(OBJ_DIR)/test_mcts $(LDLIBS)
	$(OBJ_DIR)/test_mcts
	$(PYTHON) -m unittest discover -s tests -v

clean:
	rm -rf $(OBJ_DIR) $(TARGET)
	
rebuild:
	$(MAKE) clean
	$(MAKE) all