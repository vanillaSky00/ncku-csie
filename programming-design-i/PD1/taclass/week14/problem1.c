#include <stdio.h>
#include <stdlib.h>
void fa(int **ptrInt, int i) {
  (*ptrInt)[i] = (100 + i);
  printf("\n---go to fa---\n");
  printf("fa, ptrInt: %d\n", ptrInt);
  printf("(*ptrInt)+%d: %d\n",i, (*ptrInt)+i);
  printf("&(*ptrInt)[%d]: %d\n", i,&(*ptrInt)[i]);
  
}

int main() {
  int *ptr000 = malloc(sizeof(int));
  int *ptr = malloc(2 * sizeof(int)); // vs
  
      // Initialize each element to 1
  for (int i = 0; i < 2; i++) {
      ptr[i] = 1;
  }
  printf("%d\n",sizeof(ptr000));
  printf("%d\n",sizeof(ptr));
  printf("main ptr: %d\n", ptr);
  printf("main &(ptr[0]): %d\n", &(ptr[0]));
  printf("main &(ptr[1]): %d\n", &(ptr[1]));
  printf("main &ptr: %d\n", &ptr);

  fa(&ptr,0);
  printf("*ptr : %d\n", *ptr);
  printf("*(ptr+1) : %d\n", *(ptr+1));
  printf("ptr[1] : %d\n", ptr[1]);

  fa(&ptr,1);
  printf("*ptr : %d\n", *ptr);
  printf("*(ptr+1) : %d\n", *(ptr+1));
  printf("ptr[1] : %d\n", ptr[1]);
  free(ptr);
  return 0;
}
