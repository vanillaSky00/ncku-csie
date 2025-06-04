#include <stdio.h>
#include <stdlib.h>

void fa(int *ptrInt) {
  *ptrInt = 999;
  printf("\n---go to fa---\n");
  printf("fa, ptrInt: %d\n", ptrInt);
  printf("fa, val: %d\n", *ptrInt);
  free(ptrInt);
  ptrInt = NULL;
  printf("leave fa addr: %d\n", ptrInt);
}
void fb(int *ptrInt) {
  *ptrInt = 666;
  printf("\n--there is fb--\n");
  printf("fb, ptrInt: %d\n", ptrInt);
  printf("fb, val: %d\n", *ptrInt);
  free(ptrInt);
  ptrInt = NULL;
  printf("leave fb addr: %d\n", ptrInt);
}
int main() {
  int *ptr = malloc(1);
  printf("%d\n", ptr);
  fa(ptr);
  printf("\naddr: %d\n", ptr);
  printf("\n%d\n", *ptr);
  fb(ptr);
  printf("\naddr: %d\n", ptr);
  printf("\n%d\n", *ptr);

  return 0;
}
