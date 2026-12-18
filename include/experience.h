#ifndef EXPERIENCE_H
#define EXPERIENCE_H
#include "game.h"

typedef struct Experience Experience;
/* Заглушки не открывают файлы и не меняют данные. */
int experience_load(Experience *data, const char *path);
int experience_save(const Experience *data, const char *path);
#endif
