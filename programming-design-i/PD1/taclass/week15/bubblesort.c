#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct student {
    char name[20];
    int id;
    int age;
} student;

typedef struct point {
    float x;
    float y;
} point;

void swap(void *a, void *b, size_t size) {
    void *tmp = malloc(size);
    memcpy(tmp, a, size);
    memcpy(a, b, size);
    memcpy(b, tmp, size);
    free(tmp);
}


void bubble_sort(void *ptr, size_t count, size_t size,
                 int (*comp)(const void *, const void *)) {
    int i, j;
    for(i=0; i< count; i++)
        for(j=i+1; j<count;j++){        
        if(comp(ptr + i*size  , ptr + j*size))
            swap(ptr + i*size , ptr + j*size, size);
    }
}

int cmp_student(const void *p1, const void *p2) {
    const student *stu1 = (const student*)p1;
    const student *stu2 = (const student*)p2;
    
    return (stu1->id > stu2->id) ? 1 : 0;  
}

int cmp_point(const void *p1, const void *p2) {
    const point *x1= (const point*)p1;
    const point *x2= (const point*)p2;   
    
    return(x1->x > x2->x) ? 1 : 0;
}

int main(){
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

    bubble_sort(students, sizeof(students)/sizeof(students[0]), sizeof(students[0]), cmp_student);
    bubble_sort(points, sizeof(points)/sizeof(points[0]), sizeof(points[0]), cmp_point);

    for (int i = 0; i < 10; i++) {
        printf("student(name=%s,id=%d,age=%d)\n", students[i].name, students[i].id, students[i].age);
    }

    printf("====================================\n");

    for (int i = 0; i < 10; i++) {
        printf("point(x=%f,y=%f)\n", points[i].x, points[i].y);
    }

    return 0;
}

