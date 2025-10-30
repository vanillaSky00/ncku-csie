#include <iostream>
#include <vector>
#include <cmath>
#include <algorithm>
#include <mpi.h>
#include <iomanip>
#include <fstream>
#include <string>

using namespace std;

#define UPPER_BOUND 1e6

static constexpr int TAG_PIVOT = 42;

long long solver(vector<vector<int>>& prev, int n, int t) {

    long long res = 0;
    vector<vector<int>> curr(n+2, vector<int>(n+2, 0));

    while(t-- > 0) {

        for (int i = 1; i <= n; i++) {
            for (int j = 1; j <= n; j++) {
                int v = prev[i][j] / 2 + (prev[i+1][j] + prev[i-1][j] + prev[i][j+1] + prev[i][j-1]) / 4;
                if (v > UPPER_BOUND) v = UPPER_BOUND;
                curr[i][j] = v;
            }
        }
        swap(prev, curr);
    }

    for (int i = 1; i <= n; i++) {
        for (int j = 1; j <= n; j++) {
            res += (long long)prev[i][j];
        }
    }

    return res;
}

int main(int argc, char *argv[]) {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(0);
    MPI_Init(&argc, &argv);
    
    int world_size, world_rank;
    MPI_Comm_size(MPI_COMM_WORLD, &world_size);
    MPI_Comm_rank(MPI_COMM_WORLD, &world_rank);

    int n = 0, t = 0;
    vector<vector<int>> A;

    if (world_rank == 0) {
        string file_name;
        cin >> file_name;
        ifstream file(file_name);

        file >> n >> t;
        A.assign(n + 2, vector<int>(n + 2, 0));  

        for (int i = 1; i <= n; ++i) {
            for (int j = 1; j <= n; ++j) {
                file >> A[i][j];
            }
        }
    }

    MPI_Bcast(&n, 1, MPI_INT, 0, MPI_COMM_WORLD);
    MPI_Bcast(&t, 1, MPI_INT, 0, MPI_COMM_WORLD);
    
    if (n == 0) {
        MPI_Finalize();
        return 0; // Exit if file reading failed
    }

    if (world_rank != 0) {
        A.assign(n+2, vector<int>(n+2));
    }

    vector<int> flat((n+2)*(n+2));
    if (world_rank == 0) {
        for (int i = 1; i <= n; i++) {
            for (int j = 1; j <= n; j++) {
                flat[i * n + j] = A[i][j];
            }
        }
    }
    MPI_Bcast(flat.data(), (n+2)*(n+2), MPI_INT, 0, MPI_COMM_WORLD);

    if (world_rank != 0) {
        for (int i = 1; i <= n; i++) {
            for (int j = 1; j <= n; j++) {
                A[i][j] = flat[i * n + j];
            }
        }
    }

    long long res = solver(A, n, t);

    if (world_rank == 0) {
        cout << res << "\n"; 
    }

    MPI_Finalize();
    return 0;
}