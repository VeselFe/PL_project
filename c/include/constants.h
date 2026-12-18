#ifndef CONSTANTS_H
#define CONSTANTS_H

const int BOARD_SIZE = 6;

typedef enum 
{
    INDEX_OVERFLOW = 101
} ErrorCode;

Coord DATA_LAYER_ERROR = (Coord) { .x = -1, .y = -1 };

const int CELL_COUNT = 5;

#endif