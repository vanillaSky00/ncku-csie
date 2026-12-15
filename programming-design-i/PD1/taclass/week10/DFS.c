#include <stdio.h>
#include <stdlib.h>

int isSafe(int x, int y, int height, int width, int** matrix, int** visited) {
    return (x >= 0 && x < height && y >= 0 && y < width && matrix[x][y] == 1 && !visited[x][y]);
}

void DFS(int** matrix, int x, int y, int height, int width, int** visited, int* count) {
    // Arrays to represent possible movements (up, down, left, right)
    int row[] = { -1, 1, 0, 0 };
    int col[] = { 0, 0, -1, 1 };

    visited[x][y] = 1; // Mark the current cell as visited
    (*count)++; // Increment the count of the connected zone

    // Explore all possible movements
    for (int i = 0; i < 4; ++i) {
        int newX = x + row[i];
        int newY = y + col[i];

        // Check if the adjacent cell is safe to visit
        if (isSafe(newX, newY, height, width, matrix, visited)) {
            DFS(matrix, newX, newY, height, width, visited, count);
        }
    }
}

int findLargestConnectedZone(int height, int width, int** matrix) {
    int maxZone = 0; // Initialize the size of the largest connected zone

    // Allocate memory for the visited matrix and initialize it to 0
    int** visited = (int**)malloc(height * sizeof(int*));
    for (int i = 0; i < height; ++i) {
        visited[i] = (int*)calloc(width, sizeof(int));
    }

    // Traverse the matrix and perform DFS for each unvisited 1-cell
    for (int i = 0; i < height; ++i) {
        for (int j = 0; j < width; ++j) {
            if (matrix[i][j] == 1 && !visited[i][j]) {
                int count = 0;
                DFS(matrix, i, j, height, width, visited, &count);
                maxZone = (count > maxZone) ? count : maxZone;
            }
        }
    }

    // Free the memory allocated for the visited matrix
    for (int i = 0; i < height; ++i) {
        free(visited[i]);
    }
    free(visited);

    return maxZone;
}

int main() {
    int height, width;
    printf("Enter the height and width of the matrix: ");
    scanf("%d %d", &height, &width);

    // Allocate memory for the matrix
    int** matrix = (int**)malloc(height * sizeof(int*));
    for (int i = 0; i < height; ++i) {
        matrix[i] = (int*)malloc(width * sizeof(int));
    }

    printf("Enter the matrix values:\n");
    for (int i = 0; i < height; ++i) {
        for (int j = 0; j < width; ++j) {
            scanf("%d", &matrix[i][j]);
        }
    }

    int largestZone = findLargestConnectedZone(height, width, matrix);

    printf("%d\n", largestZone);

    // Free the allocated memory
    for (int i = 0; i < height; ++i) {
        free(matrix[i]);
    }
    free(matrix);

    return 0;
}
