#include<stdio.h>
#include<stdlib.h>

struct LinkedList
{
	int data;
	struct LinkedList *next; 
};

void Insert(struct LinkedList** head,int newData)
{
    if(!(*head)){
        *head = malloc(sizeof(struct LinkedList));
        (*head)->next = NULL;
        (*head)->data = newData;
    }
    else{
        struct LinkedList *temp = malloc(sizeof(struct LinkedList));
        temp->data = newData;
        temp->next = NULL;
    
        struct LinkedList *ptr = *head;
        while(ptr->next)
            ptr = ptr->next;
    
        ptr->next = temp;
    }
}

void Delete(struct LinkedList** head,int delData)
{
    struct LinkedList *ptr = *head;
    struct LinkedList *del = NULL;
    int count = 0;
    while(ptr->data != delData){
        ptr = ptr->next;
        count++;
    }
    
    if(count == 0){
        ptr = *head;
        *head = ptr->next;
        free(ptr);
        ptr = NULL;
    }
    else{
        ptr = *head;
        while(count > 1){
            count--;
            ptr = ptr->next;
        }        
        del = ptr->next;
        ptr->next = del->next;
        free(del);
        del = NULL;
    }
}

void printLinkedList(struct LinkedList* head) 
{
    while (head != NULL) {
        printf("%d -> ", head->data);
        head = head->next;
    }
    printf("NULL\n");
}

int main()
{
    struct LinkedList *head=NULL;
    int i,del_num;
    
    
    for(i=0; i<10; i++)
        Insert(&head,i);
             
    printLinkedList(head);
	
    printf("Enter del_num:");
    scanf("%d",&del_num);	
    Delete(&head,del_num);
    printLinkedList(head);	
}
