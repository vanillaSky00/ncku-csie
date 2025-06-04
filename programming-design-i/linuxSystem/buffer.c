#include <stdio.h>

int main(void)
{
  fputs("s",stdout);
  fputs("e",stderr);
  //output es because stderr is not buffered but stdout does
  
  printf("\nwith fflush(stdout):\n");
  fputs("s",stdout);
  fflush(stdout);
  fputs("e",stderr);
}