#include<stdio.h>

int main()
{    
    FILE *file = fopen("example.txt", "r");
    char line[256];
        while(fgets(line, sizeof(line), file) != NULL)
            printf("%s", line);

        printf("-------------------------------");
char  num1[256];
FILE *file2 = fopen("example.txt", "r");
//讀取到變數中
while (fscanf(file2, "%s", num1) != EOF) {
    printf("Read: %s\n", num1);
}
}     

