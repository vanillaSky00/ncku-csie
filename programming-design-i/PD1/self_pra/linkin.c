#include<stdio.h>
#include<stdlib.h>

typedef struct node{
    int data;
    struct node *link;
}node;

void print_list(node *ptr)
{
    int count = 0;
    while(ptr){
        count++;
        printf("%d node |  data: %d\n", count, ptr->data);
        ptr = ptr->link;
    }
    
    printf("------------------------------------------------\n");   
}

void add_at_end(node *ptr, int data)
{
        node *temp = malloc(sizeof(node));
        temp->data = data;
        temp->link = NULL;
       
        while(ptr->link)
            ptr= ptr->link;

        ptr->link = temp;
}

void add_at_beg(node **head, int data)
{
    node *temp = malloc(sizeof(node));
    temp->data = data;
    temp->link = *head;
    *head = temp;
}

void add_at_pos(node **head, int pos, int data)
{
    node *temp = malloc(sizeof(node));
    temp->data = data;
    temp->link = NULL;
    
    node *ptr = *head;
    int count = 0;
    while(ptr){
        count++;
        ptr = ptr->link;
    }
    if((pos > count + 1) || pos <= 0){
       printf("Invalid position!\n");    
       exit(0);
    }
    
    if(pos==1){
        temp->link = *head;
        *head = temp;
    }   
    else{
        node *ptr = *head;
        pos=pos-2;

        while(pos > 0){
            pos--;
            ptr = ptr->link;
        }
        
        temp->link = ptr->link;
        ptr->link = temp;
    }
}


int main()
{
    node *head = malloc(sizeof(node));
    head->data = 10;
    head->link = NULL;
    
    add_at_end(head,20);
    add_at_end(head,30);
    add_at_end(head,40);
    add_at_beg(&head,0);
    add_at_beg(&head, -10);

    print_list(head);

    add_at_pos(&head, 9, 1000);
    
    print_list(head);

    return 0;
}
    
