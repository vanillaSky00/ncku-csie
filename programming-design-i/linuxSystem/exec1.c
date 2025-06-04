#include<stdio.h>
#include<unistd.h>
#include<fcntl.h>
#include<sys/wait.h>

int main(){

    pid_t cpid;
    cpid = fork();

    if(cpid == -1){
        perror("fork");
    }
    else if (cpid == 0)
    {
        printf("Child Process before execl\n");
        execl("./exec2", "arg1", "arg2", NULL);//execl overwrite child process not output the code below
        printf("Child Process after execl\n");
    }
    else{
        printf("I am the Parent Process\n");
    }
    

}