#include <stdio.h>



int main(void){
    int num;
    char ch;

    printf("Input integer:\n");
    scanf("%d", &num);
    //need fflush the buffer
    fflush(stdin);
    printf("Input character:\n");
    scanf("%c", &ch);



    printf("Your integer: %d\n", num);
    printf("Your character: %c\n", ch);
    return 0;
}