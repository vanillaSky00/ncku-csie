#include<stdio.h>

int main(void)
{
    int a[6] = {1,2,3,4,5,6};

    int (*p)[6] = &a;
    int i;
    for(i=0; i<6; i++)
        printf("%d", *(*p + i));
}
