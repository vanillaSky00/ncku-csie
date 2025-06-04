#include<unistd.h>
#include<string.h>
#include<fcntl.h>
#include<stdio.h>
#include<stdlib.h>

int main(){
    // printf("Process id: %d\n", getpid());
    // printf("Parent id: %d\n", getppid());
    // sleep(5);

    pid_t id;
    printf("The ID of the Parent Process is as: %d\n", getpid());
    id = fork();//start from here exists two places in the virtual memory
                //one is inside the parent process, and one is inside the child process
    if(id < 0){
        perror("fork");
        exit(EXIT_FAILURE);
    }
    else if ((id > 0)){//in parent process
        printf("The parent process has create a child process with PID: %d\n", id);
        wait(&id);
    }
    else{//in child process:0
        printf("I am the child process and my id is: %d\n", id);
        printf("Child process id via getpid(): %d\n", getpid());
        printf("The parent of this child id via getppid(): %d\n", getppid());
    }
    


    return 0;
}

/** Why getppid() in child process is always 1?
 *  Because parent process is finished by the time the child asks for its parent's pid.
 *  When a process finishes, all its children are reassigned as children of the init process, which pid is 1.
 *  Try using wait() in parent's code to wait for the child to execute. It should then work as you expect.
 */