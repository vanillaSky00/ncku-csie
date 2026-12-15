#include<stdio.h>
#include<stdlib.h>
struct LinkedList
{
	int data;
	struct LinkedList *next; 
};

void Insert(struct LinkedList** head,int newData)
{
    struct LinkedList *temp = malloc(sizeof(struct LinkedList));
    temp->data = newData;
    temp->next = *head;

    *head = temp;
}

void Reverse(struct LinkedList** head)
{
    struct LinkedList *pre = NULL, *next = NULL;
    while(*head){
        next = (*head)->next;
        (*head)->next = pre;
        pre = (*head);
        (*head) = next;
    }
    *head = pre;
}

void printLinkedList(struct LinkedList* head) {
    while (head != NULL) {
        printf("%d -> ", head->data);
        head = head->next;
    }
    printf("NULL\n");
}

int main()
{
    struct LinkedList *head = NULL;

    Insert(&head,3);
    Insert(&head,7);
    Insert(&head,10);
    Insert(&head, 100);

    printf("before:\n");
    printLinkedList(head);

    printf("after:\n");
    Reverse(&head);
    printLinkedList(head);
}
