#include<stdio.h>

void SpiralMatrix(int n,  int (*matrix)[n])
{
    int top = 0, bottom = n-1;
    int left = 0, right = n-1;
    int number = 1;

    while(top <= bottom  && left <= right)
    {
        for(int i=left; i<=right; i++)
            matrix[i][top] = number++;
        top++;

        for(int i=top; i<=bottom; i++)
            matrix[right][i] = number++;
        right--;

        for(int i=right; i>=left; i--)
            matrix[i][bottom] = number++;
        bottom--;

        for(int i=bottom; i>=top; i--)
            matrix[left][i] = number++;
        left++;
    }
}

int main()
{
	int n;
	
	scanf("%d", &n);
	
	int matrix[n][n];

	for(int i = 0 ; i < n ; i++)
		for(int j = 0 ; j < n ; j++)
			matrix[i][j] = -1;
	
	SpiralMatrix(n, matrix);
    
	for (int i = 0; i < n; i++) {
            for (int j = 0; j < n; j++) 
                printf("%3d ", matrix[i][j]);
            printf("\n");
	}
    
	return 0;
}
