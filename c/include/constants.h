#ifndef CONSTANTS_H
#define CONSTANTS_H

enum 
{
    BOARD_SIZE = 6,
    CELL_COUNT = BOARD_SIZE * BOARD_SIZE
};

typedef enum 
{
    DATA_LAYER_ERROR = 100,
    INDEX_OVERFLOW = 101
} ErrorCode;


#endif