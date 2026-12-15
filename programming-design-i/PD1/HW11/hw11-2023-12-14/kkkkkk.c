#include<stdio.h>
#include<stdlib.h>
//#include"clock.c"

int count[33] = {0};
int total = 0;

typedef struct node{
    long long buffer[4];
    long long binary;
    long long back;
    long long prefix_length;
    struct node *link;
}node;

void input(node *, FILE *, int);
void length_distribution(node *);
void segment(node *, node **, int);
void PREFIX_INSERT(FILE *, node**, int);
void prefix_delete(FILE *, node **, int);
void prefix_search(FILE *, node**, int);

void prefix_insert(node *, node **);//restruct routing table

int main(int argc, char *argv[])
{

   FILE *routing = fopen("routing_table.txt", "r");
   FILE *trace = fopen("trace_file.txt", "r");
   FILE *insert = fopen("inserted_prefixes.txt", "r");
   FILE *delete = fopen("deleted_prefixes.txt", "r"); 

   /* FILE *routing = fopen(argv[1], "r");
    FILE *insert = fopen(argv[2], "r");
    FILE *delete = fopen(argv[3], "r");
    FILE *trace = fopen(argv[4], "r");*/
    int d =  *(argv[argc-1]) - '0'; 
    
    if(routing == NULL || trace == NULL || insert == NULL) return EXIT_FAILURE;

    //make linked list of routing table files
    node *head_routing = malloc(sizeof(node)); head_routing->link = NULL;
    input(head_routing, routing, d);
    length_distribution(head_routing);

    //create a array that stores many pointers pointing to a struct which cause dummy head
    node **array = calloc((1<<d) + 1, sizeof(node *));
    for(int i=0; i<(1<<d) + 1; i++){
        array[i] = malloc(sizeof(node));
        array[i]->link = NULL;
    }
     
    segment(head_routing, array, d);
    
    PREFIX_INSERT(insert, array, d);
    
//    prefix_delete(delete, array, d);
    
//    prefix_search(trace, array, d);
    
    //printf the whole data structure
    for(int i=0; i<257; i++){
        if(array[i] != NULL){
           // printf("a[i]->link: %p", array[i]->link);
            node *hi = array[i];
        while(hi != NULL){
            printf("%p ->" , hi->link);
            hi = hi->link;
        }
        printf("\n");
        }   
    }   

    if(fclose(routing) || fclose(trace) || fclose(insert)) {printf("error in closing the file!"); return EXIT_FAILURE;}

    return EXIT_SUCCESS;
}

void add_end_node(node **ptr)
{
    (*ptr)->link = malloc(sizeof(node));
    (*ptr)->link->link = NULL;
    *ptr = (*ptr)->link;
}
//-------------------------------------------------------------------------------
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

/*void input(node *head, FILE *routing, int d)
{
    long long ip[4];
    long long len;
    while(fscanf(routing, "%lld.%lld.%lld.%lld/%lld\n", &ip[0], &ip[1],
               &ip[2], &ip[3], &len) >= 4){
                             
        node *temp = malloc(sizeof(node));
        for(int i=0; i<4; i++)
            temp->buffer[i]=ip[i];
        
        if(len == 0)
            length_distribution(temp);

        temp->link = NULL;
        //Convert to binary first
        temp->binary = (temp->buffer[0] << 24) | (temp->buffer[1] << 16) | (temp->buffer[2] << 8) | temp->buffer[3];
        //Save the specified d bit
        temp->back = (temp->binary) >> (32-d);
        
        head->link = temp;
        head = head->link;
        }
}*/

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

void segment(node *head, node **array, int d)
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
            prefix_insert(head, &(array[last]));
            group_pre[last]++;
        }
        else{
            prefix_insert(head, &(array[head->back]));
            group_pre[head->back]++;
        }
        head = head->link;
    }
   // printf("The total number of prefixes in the input file is : %d.\n", total);
   // for(int i=0; i<last; i++)
   //     printf("The number of prefixes in group %d = %d\n", i ,group_pre[i]);
}

void prefix_insert(node *head, node **array_head)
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

void PREFIX_INSERT(FILE *insert, node **ARRAY, int d)
{
    if(insert == NULL) printf("file is empty");
    node *array = NULL;
    long long ip[5];
    while(fscanf(insert, "%lld.%lld.%lld.%lld/%lld\n", &ip[0], &ip[1], 
                &ip[2], &ip[3], &ip[4]) >= 4){
        
        node *temp = malloc(sizeof(node));
        for(int i=0; i<4; i++)
            temp->buffer[i] = ip[i];
        temp->binary = (ip[0] << 24) | (ip[1] << 16) | (ip[2] << 8) | ip[3];
        temp->back = (temp->binary) >> (32-d);
        temp->prefix_length = ip[4];
        temp->link = NULL;
        
       // printf("binary: %lld\n", temp->binary);
        array = ARRAY[temp->back];
    
        while(array->link != NULL)
            if(array->binary < temp->binary) break;
            else               array = array->link;
        
        
        if(array->link == NULL)
            array->link = temp;
           // printf("array->binary: %lld, temp->binary: %lld\n", array->binary, temp->binary);
        else{
            temp->link = array->link;
            array->link = temp;
        }
    }
}

void prefix_delete(FILE *delete, node **ARRAY, int d)
{
    if(delete == NULL) printf("file is empty");
    fseek(delete, 0, SEEK_SET);
    node *array = NULL;
    long long binary, back, ip[5];
    int count =0; 
    while(fscanf(delete, "%lld.%lld.%lld.%lld/%lld\n", &ip[0], &ip[1],
                &ip[2], &ip[3], &ip[4]) >= 4){
        //printf("IN WHILE\n");
         if(ip[4] == 0) ip[4] = 8;

         //Convert to binary first
         binary = (ip[0] << 24) | (ip[1] << 16) | (ip[2] << 8) | ip[3];
         //Save the specified d bit
         back = binary >> (32-d);
       
        //if not found
        if(ARRAY[back]->link == NULL){ printf("NULL\n"); continue;}
        array = ARRAY[back];
        
        if(array->link == NULL)
         printf("array->link is null");

        if(array == NULL) printf("array is null\n");
        while(array->link != NULL){
            if(array->link->binary == binary) break;
            else array = array->link;
        }

        //if not found
        if(array->link == NULL) {printf("NULL\n"); continue;}
     
        node *del = array->link;
        array->link = del->link;
        free(del);     
    }
}

void prefix_search(FILE *trace, node **ARRAY, int d)
{
    int last = 1 << d;
    if(trace== NULL){printf("file is empty"); return;}
    fseek(trace, 0, SEEK_SET);
    node *array = NULL;
    long long binary, len, back, ip[5];
    while(fscanf(trace, "%lld.%lld.%lld.%lld", &(ip[0]), &(ip[1]),
               &(ip[2]), &(ip[3])) >= 3){
        
        //prefix_length         
        if(ip[1]==0 && ip[2] == 0 && ip[3] == 0)    len = 8;
             else if(ip[2] == 0 && ip[3] == 0)      len = 16;
             else if(ip[3] == 0)                    len = 24;
             else                                   len = 32;        

        //convert to binary
        binary = (ip[0] << 24) + (ip[1] << 16) + (ip[2] << 8) + ip[3];
        back = binary >> (32-d);  
//        if(ARRAY[back]->link == NULL) {printf("NOT FOUND\n"); continue;}
        if(ARRAY[back]->link == NULL) continue;

        if(len < d)
            array = ARRAY[last];
        else
            array = ARRAY[back];

        if(array->link == NULL)
//        printf("array->link is null");

//        if(array == NULL) printf("array is null\n");
        while(array->link != NULL){
            if(array->link->binary == binary) break;
            else array = array->link;
        }

//        if(array->link == NULL){printf("NOT FOUND\n"); continue;}
        if(array->link == NULL) continue;
//        if(array->link->binary == binary) printf("Found Successfully!\n");
    }
}
