#include<stdio.h>
#include<stdlib.h>
#include<string.h>

typedef struct student{
    char name[10];
    int id;
    int old;
}student;

typedef struct point{
    float a;
    float b;
}point;

void swap(void *a, void *b, size_t size)
{
    void *tmp = malloc(size);
    memcpy(tmp, a, size);
    memcpy(a, b, size);
    memcpy(b, tmp, size);
    free(tmp);
}

int cmp_student(void const *p1, void const *p2)
{
    student *st1 = (student *)p1;
    student *st2 = (student *)p2;
    return (st1 -> id > st2 -> id) ? 1 : 0;
}

int cmp_point(void const *p1, void const *p2)
{
    point *po1 = (point *)p1;
    point *po2 = (point *)p2;
    return (po1 -> a > po2 -> a) ? 1 : 0;
}

void bubblesort(void *ptr, size_t count, size_t size,
                int (*comp)(void const*, void const*))
{
    int i, j;
    for(i=0; i<count; i++)
        for(j=i+1; j<count; j++){
            if(comp(ptr + i*size, ptr + j*size))
                swap(ptr + i*size, ptr + j*size, size);
        }

}

int main()
{
    student students[10] = {
         {"Henry", 8, 25},
         {"Alice", 1, 18},
         {"David", 4, 21},
         {"Eason", 5, 22},
         {"Jason", 10, 27},
         {"Bob", 2, 19},
         {"Frank", 6, 23},
         {"Cindy", 3, 20},
         {"Iris", 9, 26},
         {"Gina", 7, 24}
    };

    point points[10] = {
         {19.0, 20.0},
         {1.0, 2.0},
         {5.0, 6.0},
         {3.0, 4.0},
         {13.0, 14.0},
         {9.0, 10.0},
         {15.0, 16.0},
         {11.0, 12.0},
         {17.0, 18.0},
         {7.0, 8.0}
    };
    
    size_t  count = sizeof(students)/sizeof(students[0]);
    bubblesort(students, count, sizeof(students[0]), cmp_student);
    bubblesort(points, count, sizeof(points[0]), cmp_point);

    for(size_t i=0; i<count; i++)
        printf("Name:%6s  Id:%2d  Old:%3d\n", students[i].name, students[i].id, students[i].old);

    printf("----------------------------------------------------------------\n");
    
    for(size_t i=0; i<count; i++)
        printf("x:%4.1f  y=%4.1f\n", points[i].a, points[i].b);

    return 0;
}    
