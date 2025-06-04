#include <stdio.h>
#include<stdlib.h>
/* void decompose(double x, long *int_part, double *frac_part)
{
    *int_part = (long)x;
    *frac_part = x - *int_part;
}

    int main(void)
{   
    
   // long i; 
   // double j;
   // decompose(3.14159, &i, &j);
   // printf("%ld   %lf", i, j);
    int i, *p;
    p = &i;
    scanf("%d", p);
    printf("p:%p, i:%d, *p:%d\n",(void *)p, i, *p);
    
}

*/

// find the largest and the lowest number in an array

/* find the largest and the lowest
void search(int a[], int len, int *largest, int *lowest)
{
    *largest = a[0]; *lowest = a[0];
    printf("%d:%d", *largest, *lowest);
    for(int i = 1; i<len; i++){
        if(a[i]>*largest)
            *largest = a[i];
        else if(a[i]<*lowest)
            *lowest = a[i];
    }
}

int main(void)
{
    int buffer[10]; int max; int min;
    int len = sizeof(buffer)/sizeof(int);
    for(int i = 0; i<10; i++)
        scanf("%d", &buffer[i]);

    search(buffer, len, &max, &min);
    printf("MAX: %d  MIN: %d", max, min);
}
*/



/* find the first ande second largest value of a VLA 
void find_two_largest(int a[], int n, int *first, int *second)
{
    *first = a[0]; *second = a[0];
    for(int j=1; j<n; j++)
        if(*first < a[j])
            *first = a[j];
        
    for (int k=1; k<n; k++)
        if(*second < a[k] && a[k] != *first)
            *second = a[k];
}

int main(void)
{
    int len, the_largest, the_second_largest; 
    scanf("%d", &len);
    int input[len];

    for(int i=0; i<len; i++)
        scanf("%d", &input[i]);

    find_two_largest(input,len,&the_largest,&the_second_largest);
    printf("The largest: %d\nThe second largest: %d\n", the_largest, the_second_largest);
    return 0;
}
*/


/*how to return address , still not yet know
int *final;

int *find_address_largest(int a[], int n)
{
    *final = a[0];
    for(int j=1; j<n; j++)
        if(*final < a[j])
            *final = a[j];
    return final;
}

int main(void)
{
    int len;
    scanf("%d", &len);
    int input[len];
    
    for(int i=0; i<len; i++)
        scanf("%d", &input[i]);

    printf("The address: %p\n",(void *)find_address_largest(input, len));
    printf("The element: %d\n", *final);

    return 0;
}
*/
/*
// sizeof and malloc prac
#include <stdlib.h>
int main(void)
{
    char a[5];
    char b;
    int c;
    double d;
    long f;
    long long g;
    unsigned h;
    unsigned long i;
    int *p;

    printf("char array: %lu\nchar: %lu\nint: %lu\ndouble: %lu\nlong: %lu\nlong long: %lu\nunsigned: %lu\nunsigned long: %lu\nint *p: %lu\n",sizeof(a),sizeof(b),sizeof(c),sizeof(d),sizeof(f),sizeof(g),sizeof(h),sizeof(i),sizeof(p));



    int size = 5;
    printf("%p\n", p);
    p = &size;
    printf("%p\n", p);
    p = (int *)malloc(size * sizeof(int));
    printf("%p\n", p);
}
*/

/*
#define N 10

int main(void)
{
    int number[10] = {1,2,3,4,5,6,7,8,9,10};
    int *p; 
    int total = 0;
   
    for(p = number; p < & number[N]; p++)
        total += *p;

    printf("%d", total);
}
*/

/*
int main(void)
{
    int *x;
    int size = 5;
    printf("ORG:%p\n", x);
    x = (int *)malloc(5*sizeof(int));

    printf("%p", x);

}
*/

/*
int main(void)
{
    int a[]={1,2,3,4};
    int *p = a;
    
   // printf("{1,2,3,4}\n");
   // printf("*p++: %d\n", *p++);
   // p=a;  printf("*(p++): %d\n", *(p++));
   // p=a;  printf("(*p)++: %d\n", (*p)++);
   // p=a;  printf("*++p: %d\n", *++p);
   // p=a;  printf("*(++p):%d\n", *(++p));
   // p=a;  printf("++*p: %d\n", ++*p);
   // p=a;  printf("++(*p):%d\n", ++(*p));

}
*/
/*
#define N 10

int main(void)
{
    int arr[N];
    int *p = arr;
    for(p = arr; p < arr + N; p++)
        scanf("%d", p);
    
    for(p= arr + N -1; p >= arr; p--)
        printf("%d:", *p);

}
*/

/*
#define N 3
int main(void)
{
    
    int a[N][N], *p = &a[0][0], sum = 0, count = 0;

    for(p = &a[0][0]; p <= &a[N-1][N-1]; p++)
        scanf("%d", p);

    for(p = &a[N-1][N-1]; p >= &a[0][0]; p--){
        if(count%N == 0)
            printf("\n");

        printf("%d ", *p);
        sum += *p;
        count++;
    }

    printf("%d", sum);
}
*/

/*
#define N 3

int largest;

void find_largest(int *p)
{ 
    int *save = p;
    largest = *p;
    for(p = p+1; p < save + N*N; p++)
        if(largest < *p)
            largest = *p;
}

int main(void)
{
    int a[N][N] = {{1,2,3},{4,5,6},{7,8,9}};
    find_largest(&a[0][0]);

    printf("%d", largest);
}
*/

int *test(void)
{
    int *a = (int*)malloc(100*sizeof(int));
    return a;
}
int main(void)
{
    int *p = test();
    printf("%p", p);
    printf("%p", p+1);
    free(p);
}

