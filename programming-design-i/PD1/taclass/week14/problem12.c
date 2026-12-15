#include <stdio.h>

typedef struct color
{
    int unionType;
    union {
        char description[6];
        struct{
            unsigned char r;
            unsigned char g;
            unsigned char b;
        }rgb;
    }data;
}color;

int main(void) {
  color red = {.unionType = 1, .data.description = "red"};
  color green = {.unionType = 2, .data.rgb = {124, 252, 0}};
  color blue = {.unionType = 1, .data.description = "blue"};
  color beige = {.unionType = 2, .data.rgb = {245, 245, 220}};

  color colors[] = {red, blue, beige, green};

  for (size_t i = 0; i < 4; i++) {
    if (colors[i].unionType == 1) {
      printf("%s\n", colors[i].data.description);
    } else {
      printf("(%u, %u, %u)\n", colors[i].data.rgb.r, colors[i].data.rgb.g,
             colors[i].data.rgb.b);
    }
  }

  return 0;
}
