#include<stdio.h>

/*
struct{
    char *engine;
}car1, car2;

int main(void)
{
    car1.engine = "This is car1";
    car2.engine = "This is car2";
    printf("%s\n", car1.engine);
    printf("%s", car2.engine);
    
    return 0;
}
*/

struct{
    char a;
    char b;
    int c;
}var;

int main(void)
{
    printf("%d", sizeof(var));
}
