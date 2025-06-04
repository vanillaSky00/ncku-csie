#include <stdio.h>
#include <stdlib.h>
#include <time.h>
void quicksort(int v[], int n);
void swap(int v[], int i, int j);

int main(void)
{   
    srand((unsigned)time(NULL));
    int v[11]={2,453,23,43,2,5,3,2,15,657,34};
    quicksort(v, 11);
    for(int i = 0; i<11; i++)
        printf("%d:", v[i]); 
    return 0;
}

/* quicksort: sort v[O]..v[n-1] into increasing order */ 
void quicksort(int v[], int n)
{
    int i, last;
    if(n <= 1)      /*nothing to do */
        return;
    swap(v, 0, rand() % n);     /* move pivot elem to v[0] */
    last = 0;
    for(i = 1; i < n; i++)      /* partition */
        if(v[i] < v[0])
            swap(v, ++last, i);
    swap(v, 0, last);       /* restore pitvot */
    quicksort(v, last);     /* recursively sort */
    quicksort(v+last+1, n-last-1);      /* each part*/
}

/* swap: interchange v[i] and v[j] */
void swap(int v[], int i, int j)
{
    int temp;
    temp = v[i];
    v[i] = v[j];
    v[j] = temp;
}

