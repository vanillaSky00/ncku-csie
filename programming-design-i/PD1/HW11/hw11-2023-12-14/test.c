#include<stdio.h>
#include<stdlib.h>
//#include"clock.c"

int count[33] = {0};
int total = 0;
int d;
typedef struct node{
    long long buffer[4];
    long long binary;
    long long back;
    long long prefix_length;
    struct node *link;
}node;

void input(node *head, FILE *file, int d);
void length_distribution(node *head);
void segment(int d, node *head, node **array);
void prefix_insert(FILE *, node **);
void prefix_delete(FILE *, node **);
void  prefix_search(FILE *, node **);
void add_end_node(node **ptr);
void seg_insert(node *head, node **array_head);
void datacount(node *);

int main(int argc, char *argv[])
{
    FILE *routing = fopen("routing_table.txt", "r");
    FILE *trace = fopen("trace_file.txt", "r");
    FILE *insert = fopen("inserted_prefixes.txt", "r");
    FILE *delete = fopen("deleted_prefixes.txt", "r");
    int bit =  *(argv[argc-1]) - '0'; d = bit;
    if(routing == NULL || trace == NULL || insert == NULL) return EXIT_FAILURE;

    //make linked list of the three files
    node *head_routing = malloc(sizeof(node)); head_routing->link = NULL;
    input(head_routing, routing, d);
    length_distribution(head_routing);
    printf("here");
    datacount(head_routing);
//    prefix_insert(insert, &head_routing);
//    datacount(head_routing);
    
    
    
    
//    prefix_delete(delete, &head_routing);
//    datacount(head_routing);

    node **array = calloc((1<<d) + 1, sizeof(node *));
    for(int i=0; i<(1<<d) + 1; i++){
        array[i] = malloc(sizeof(node));
        array[i]->link = NULL;
    }

//    segment(d, head_routing, array);
    
//    prefix_search(trace, array);

    if(fclose(routing) || fclose(trace) || fclose(insert)) {printf("error in closing the file!"); return EXIT_FAILURE;}

    return EXIT_SUCCESS;
}

void input(node *head, FILE *file, int d)
{
    node *ptr = head;
    while(fscanf(file, "%lld.%lld.%lld.%lld/%lld\n", &(ptr->buffer[0]), &(ptr->buffer[1]),
               &(ptr->buffer[2]), &(ptr->buffer[3]), &(ptr->prefix_length)) >= 4){
        if(ptr->prefix_length == 0)
            length_distribution(ptr);

        //Convert to binary first
        ptr->binary = (ptr->buffer[0] << 24) | (ptr->buffer[1] << 16) | (ptr->buffer[2] << 8) | ptr->buffer[3];
        //Save the specified d bit         
        ptr->back = (ptr->binary) >> (32-d);
        add_end_node(&ptr);
    }
}

void length_distribution(node *head)
{
    while(head->link != NULL){
        if(head->prefix_length == 0){
            if(head->buffer[1]==0 && head->buffer[2] == 0 && head->buffer[3] == 0)
                {count[8]++; head->prefix_length = 8;}  
            else if(head->buffer[2] == 0 && head->buffer[3] == 0)
                {count[16]++; head->prefix_length = 16;} 
            else if(head->buffer[3] == 0)
                {count[24]++; head->prefix_length = 24;}  
            else 
                {count[32]++; head->prefix_length = 32;}  
        }
        else
            count[head->prefix_length]++;
        head = head->link;   
    }
    for(int i=1; i<33; i++){
        total += count[i];
    }
}

void segment(int d, node *head, node **array)
{
    int checkp = 0;
    long long last = 1 << d; 
    int group_pre[last + 1];
        for(int i=0; i<=last; i++)
            group_pre[i] = 0;
    long long save;
    node *ptr = head;
    while(head->link != NULL){
        if((head->prefix_length) < d){
            seg_insert(head, &(array[last]));
            group_pre[last]++;
        }
        else{
            seg_insert(head, &(array[head->back]));
            group_pre[head->back]++;
        }
        head = head->link;
    }
    //printf("The total number of prefixes in the input file is : %d.\n", total);
    //for(int i=0; i<last; i++)
    //printf("The number of prefixes in group %d = %d\n", i ,group_pre[i]);
}

void prefix_insert(FILE *insert, node **head_routing)
{
    int count = 0;
    long long buffer[4];
    long long binary, prefix_length;
    node *ptr = *head_routing; if(ptr == NULL){printf("ptr is null"); return;}
    while(fscanf(insert, "%lld.%lld.%lld.%lld/%lld\n", &(buffer[0]), &(buffer[1]),
                &(buffer[2]), &(buffer[3]), &(prefix_length)) >= 4){

    node *temp = malloc(sizeof(node));
    temp->link = NULL;
    for(int i=0; i<4; i++){
        temp->buffer[i] = buffer[i];
        temp->prefix_length = prefix_length;
    }
    //Convert to binary first
    binary = (temp->buffer[0] << 24) | (temp->buffer[1] << 16) | (temp->buffer[2] << 8) | temp->buffer[3];
        while(binary < ptr->binary){
            ptr = ptr->link;
            count++;
            if(ptr == NULL) break;
        }
        if(ptr == NULL)
            ptr = temp;
        else if(binary < (*head_routing)->binary){
            temp->link = (*head_routing)->link;
            (*head_routing)->link = temp;
        }
        else{
            temp->link = ptr->link;
            ptr->link = temp;
        }

   // printf("count = %d\n", count);
    ptr = *head_routing;
    }
}

void prefix_delete(FILE *delete, node **head_routing)
{
    fseek(delete,0,SEEK_SET);
    if(delete == NULL){printf("file is null"); return;}
    int count = 0;
    long long buffer[4];
    long long binary, prefix_length;
    node *next = (*head_routing)->link; 
    node *ptr = *head_routing; if(ptr == NULL){printf("ptr is null"); return;} 
    while(fscanf(delete, "%lld.%lld.%lld.%lld/%lld\n", &(buffer[0]), &(buffer[1]),
                &(buffer[2]), &(buffer[3]), &(prefix_length)) >= 4){
    binary = (buffer[0] << 24) | (buffer[1] << 16) | (buffer[2] << 8) | buffer[3];
            
        while(ptr->link != NULL ){
            if((*head_routing)->binary == binary) break;
            if(ptr->link->binary == binary)       break;
            else                        ptr = ptr->link; 
        }

        if(ptr->link == NULL){
            if(ptr->binary == 0){
            ptr = *head_routing;
            continue;
            }
        }    
        else if((*head_routing)->binary == binary){
            (*head_routing)->link = ptr->link;
            free(ptr);
            count++;
        }
        else{
            node *del = ptr->link;
            ptr->link = del->link;
            free(del);
            del = NULL;
            count++;
        }
        ptr = *head_routing;
    }
}

void prefix_search(FILE *trace, node **ARRAY)
{   
    int count =0;
    if(trace== NULL){printf("file is empty"); return;}
    long long buffer[4];
    long long binary, prefix_length, back;
    node *array = NULL;
    while(fscanf(trace, "%lld.%lld.%lld.%lld\n", &(buffer[0]), &(buffer[1]),
                &(buffer[2]), &(buffer[3])) >= 3){
    binary = (buffer[0] << 24) | (buffer[1] << 16) | (buffer[2] << 8) | buffer[3];
    back = binary >> (32-d); if(binary == 0) continue;
    array = ARRAY[back];
//    printf("%lld\n", back); 
    
    while(array != NULL ){
             if(array->binary == binary) break;
             else                        array = array->link;
         }
   // if(array != NULL)printf("Search Successfully!\n");
   // else printf("ERROR!!\n");
    array = *ARRAY;  
    count ++;
    }
   // printf("COUNT: %d", count);
}

//-----------------------------------------------------
void datacount(node *head)
{
    node *ptr = head;
    int SUM = 0;
    while(ptr->link != NULL){
        SUM++;
        printf("binary: %lld\n", ptr->binary);
        ptr = ptr->link;
    }
    printf("SUM = %d\n", SUM);
}

void seg_insert(node *head, node **array_head)
{
     node *ptr = *array_head;
     node *temp = malloc(sizeof(node));
     for(int i=0; i<4; i++)
         temp->buffer[i] = head->buffer[i];
     temp->binary = head->binary;
     temp->back = head->back;
     temp->link = NULL;

     if(ptr == NULL){ ptr->link = temp; return;}
     // if insert behind the array_head
     if(temp->binary < array_head[0]->binary){
         temp->link = array_head[0]->link;
         array_head[0]->link = temp;
     }

     while((ptr->link != NULL)){
        if(ptr->binary < ptr->link->binary)
             ptr = ptr->link;
         else break;
     }

     if(ptr->link == NULL)
         ptr->link = temp;
     else{
         temp->link = ptr->link;
        ptr->link = temp;
    }
}

void add_end_node(node **ptr)
{
    (*ptr)->link = malloc(sizeof(node));
    (*ptr)->link->link = NULL;
    *ptr = (*ptr)->link;
}
