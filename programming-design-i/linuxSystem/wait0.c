#include<unistd.h>
#include<string.h>
#include<fcntl.h>
#include<stdio.h>
#include<stdlib.h>


int main(){
    pid_t cpid;
    int status = 0;
    cpid = fork();
    
    if(cpid == -1){
        perror("fork");
        exit(-1);
    }
    if(cpid == 0){
        printf("The PID of the child process is: (%d)\n", getpid());
        sleep(15);
        printf("Priniting PID once more and then exiting: (%d)\n", getpid());
        exit(1);
    }
    else{
        printf("\n Parent executing before waite()\n");
        //cpid = wait(NULL); //wait has a problem that if child process end so quickly then the parent
                             //keeps hanging and waiting for what?
        //cpid = wait(&status);
        cpid = waitpid(cpid, &status,0);//record the status
        printf("wait() in parent done\nParent pid: %d\n", getpid());
        printf("cpid returned is: (%d)\n", cpid);
        printf("status is: (%d)", status);
    }

    return 0;
}