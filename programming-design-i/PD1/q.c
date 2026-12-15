#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 比较两个字符串的函数
int cmpstr(void* v1, void* v2) {
    char *a1 = *(char**)v1;
    char *a2 = *(char**)v2;
    return strcmp(a1, a2);
}

// 比较两个整数的函数
int cmpnum(void* s1, void* s2) {
    int *a = (int*)s1;
    int *b = (int*)s2;
    if ((*a) > (*b))
        return 1;
    else if ((*a) < (*b))
        return -1;
    else
        return 0;
}

// 交换两个元素的函数
void swap(void* v1, void* v2, int size) {
    char buffer[size];
    memcpy(buffer, v1, size);
    memcpy(v1, v2, size);
    memcpy(v2, buffer, size);
}

// 快速排序函数
void _qsort(void* v, int size, int left, int right, int (*comp)(void*, void*)) {
    void *vt, *v3;
    int i, last, mid = (left + right) / 2;
    if (left >= right)
        return;

    void* vl = (char*)(v + (left * size));
    void* vr = (char*)(v + (mid * size));
    swap(vl, vr, size);
    last = left;

    for (i = left + 1; i <= right; i++) {
        vt = (char*)(v + (i * size));
        if ((*comp)(vl, vt) > 0) {
            ++last;
            v3 = (char*)(v + (last * size));
            swap(vt, v3, size);
        }
    }

    v3 = (char*)(v + (last * size));
    swap(vl, v3, size);
    _qsort(v, size, left, last - 1, comp);
    _qsort(v, size, last + 1, right, comp);
}

int main() {
    char* a[] = {"bbc", "xcd", "ede", "def", "afg", "hello", "hmmm", "okay", "how"};
    int b[] = {45, 78, 89, 65, 70, 23, 44};
    int* p = b;

    // 对字符串数组 a 进行排序
    _qsort(a, sizeof(char*), 0, 8, (int (*)(void*, void*))(cmpstr));

    // 对整数数组 b 进行排序
    _qsort(p, sizeof(int), 0, 6, (int (*)(void*, void*))(cmpnum));

    // 输出排序后的结果
    for (int i = 0; i < 9; i++)
        printf("%s ", a[i]);
    printf("\n");

    for (int i = 0; i < 7; i++)
        printf("%d ", b[i]);

    return 0;
}
