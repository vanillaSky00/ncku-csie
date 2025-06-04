#include <stdio.h>
#include <stdlib.h>

/*
int main(void)
{
    int i, n;
    printf("Please enter the number of integer: ");
    scanf("%d", &n);
    int *ptr = (int* )malloc(n*sizeof(int));

    if(ptr == NULL){
        printf("Memory not available");
        exit(1);
    }
    for(i = 0; i<n; i++){
        printf("Please enter a integer: ");
        scanf("%d", ptr+i);
    }
    for(i = 0; i<n; i++)
        printf("%d", *(ptr+i));
}
*/

int main(void)
{
    int i;
    int *ptr=(int* )malloc(2*sizeof(int));

    if(ptr == NULL){
        printf("Memory not available!");
        exit(1);
    }
    printf("Please enter two integers: ");
    for(i=0; i<2; i++)
        scanf("%d", ptr+i);

    ptr = (int* )realloc(ptr, 4*sizeof(int));
    if(ptr == NULL){
        printf("Memory not available!");
        exit(1);
    }
    printf("Please enter two more integers: ");
    for(i=2; i<4; i++)
        scanf("%d", ptr+i);
    
    ptr = (int* )realloc(ptr, 8*sizeof(int));
    if(ptr == NULL){
        printf("Memory not available!");
        exit(1);
    }
    printf("Please enter two more integers: ");
    for(i=4; i<6; i++)
        scanf("%d", ptr+i);
    
    for(i=0; i<8; i++)
        printf("%d:", *(ptr+i));

    return 0;
}

