#include<stdio.h>

int main(){

    int count=0;


    for(int i=1; i<100000; i++){
        int num = i;
        int sum_of_digits = 0;
        while(num != 0){
            sum_of_digits += num % 10;
            num /= 10;
        }

        if(sum_of_digits == 10){
            count++;
        }
        // printf("%d\n", sum_of_digits);
    }
    printf("count: %d\n",count);

    return 0;
}