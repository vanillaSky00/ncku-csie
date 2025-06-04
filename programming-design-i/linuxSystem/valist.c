#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <stdbool.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <fcntl.h>
#include <unistd.h>
//#include <syslog.h>

bool do_exec(int count, ...);
bool do_exec_redirect(char* outputfile, int count, ...);
bool do_system(const char *cmd);

int main(int args, char** argv){

    // /sbin/ping 8.8.8.8
    //do_exec(args-1, argv[1], argv[2]);

    // log.txt /sbin/ping 8.8.8.8
    //do_exec_redirect(argv[1], args-2, argv[2], argv[3]);
    //do_system(argv[1]);
    // int a = system(NULL);system only return -1 if fork failed, else
    // int b = system("ls");
    // int c = system("lssss");
    // printf("%d%d%d",a,b,c);
    return 0;
}

bool do_system(const char *cmd){
    int status = system(cmd);
    if(status == -1){
        perror("system");
        return false;
    }
    else{
        if(WIFEXITED(status) && (WEXITSTATUS(status) == 0)){
            return true;
        }
        else{
            fprintf(stderr,"The process did not exit normally with status %d\n", WEXITSTATUS(status));
            return false;
        }
    }
}

bool do_exec(int count, ...){
    if(count < 1) return false;
    va_list args;
    va_start(args, count);

    char* command[count + 1];
    for(int i=0; i<count; i++){
        command[i] = va_arg(args, char*);
    }
    command[count] = NULL;
    va_end(args);

    pid_t pid;
    int status;
    switch(pid = fork()){
        case -1:
            perror("fork");
            return false;
        case 0:
            //child
            execv(command[0], command);
            perror("execv");
            _exit(127);
        default:
            if(waitpid(pid, &status, 0) == -1){
                perror("waitpid");
                return false;
            }
            else{
                if(WIFEXITED(status) && (WEXITSTATUS(status) == 0)){
                    return true;
                }
                else{
                    fprintf(stderr, "Child process exited with status %d\n", WEXITSTATUS(status));
                    return false;
                }
            }
    }
}

bool do_exec_redirect(char* outputfile, int count, ...){
    va_list args;
    va_start(args, count);
    char* command[count+1];
    for(int i=0; i<count; i++){
        command[i] = va_arg(args, char*);
    }
    command[count] = NULL;

    pid_t pid;
    int status;
    int fd = open(outputfile, O_WRONLY | O_TRUNC | O_CREAT, 0644);

    switch(pid = fork()){
        case -1:
            perror("fork");
            //syslog
            return false;
        case 0:
            //redirect 
            if(dup2(fd, STDOUT_FILENO) < 0){
                perror("dup2");
                _exit(1);
            }
            close(fd);

            execv(command[0], command);
            perror("execv");
            _exit(2);
        default:
            close(fd);
            if(waitpid(pid, &status, 0) == -1){
                perror("waitpid failed");
                return false;
            }
            else{
                if(WIFEXITED(status) && (WEXITSTATUS(status) == 0)){
                    return true;
                }
                else{
                    fprintf(stderr, "Child process exit abnormally");
                    return false;
                }
            }
    }
}