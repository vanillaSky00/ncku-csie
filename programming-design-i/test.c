#include<stdio.h>


int main(){
    int len=3;
    int a[3][3] = {};
    int b[3][3] = {};
    int c[3][3] = {};

    for(int i=0; i<len; i++){
        for(int j=0; j<len; j++){
            c[i][j] = 0;
        }
    }
    printf("a\n");
    for(int i=0; i<len; i++){
        for(int j=0; j<len; j++){
            a[i][j] = i+j;
            printf("%d ", a[i][j]);
        }
        printf("\n");
    }
    printf("b\n");
    for(int i=0; i<len; i++){
        for(int j=0; j<len; j++){
            b[i][j] = i-j;
            printf("%d ", b[i][j]);
        }
        printf("\n");
    }

    for(int i=0; i<len; i++){
        for(int j=0; j<len; j++){
            for(int k=0; k<len; k++){
                c[i][j] = c[i][j] + a[i][k] * b[k][j];
            }
        }
    }

    printf("c\n");
    for(int i=0; i<len; i++){
        for(int j=0; j<len; j++){
            printf("%d ", c[i][j]);
        }
        printf("\n");
    }
}