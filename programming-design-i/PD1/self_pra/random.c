#include <stdio.h>
#include <stdlib.h>
#include <time.h>

int main(int argc, char* argv[]) {
    if (argc != 4) {
        printf("Usage: myrandom n min max\n");
        return 1;
    }

    int n = atoi(argv[1]);
    int min = atoi(argv[2]);
    int max = atoi(argv[3]);

    // Set seed for random number generation
    srand(time(NULL));

    // Generate and print n random numbers
    for (int i = 0; i < n; ++i) {
        int randomNum = rand() % (max - min + 1) + min;
        printf("%d\n", randomNum);
    }

    return 0;
}

