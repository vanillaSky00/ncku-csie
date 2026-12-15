#include <stdio.h>
#include <stdlib.h>

void fa(int *ptrInt) {
  *ptrInt = 999;
  printf("\n---go to fa---\n");
  printf("fa, ptrInt: %d\n", ptrInt);
  printf("fa, val: %d\n", *ptrInt);

  ptrInt = NULL;
  printf("leave fa addr: %d\n", ptrInt);
}

int main() {
  int *ptr = malloc(1);
  printf("main addr: %d\n", ptr);
  fa(ptr);

  printf("\nmain addr: %d\n", ptr);
  printf("main val: %d\n", *ptr);
  free(ptr);
  return 0;
}
