#include <stdio.h>
#include <signal.h>

//crtl+z
void handle_sigtstp(int sig){
    printf("Stop not allowed!\n");
}

void handle_sigcont(int sig){
    printf("Input number:\n");
    fflush(stdout);
}

int main(int argc, char** argv){
    struct sigaction sa;
    sa.sa_handler = &handle_sigcont;
    sa.sa_flags = SA_RESTART;
    sigaction(SIGCONT, &sa, NULL);
    //signal(SIGTSTP, handle_sigtstp);//not recommend, because of portability
    int number;
    int c;
    printf("Input number:\n");
    while ((c = getchar()) != '\n' && c != EOF) {
        // clears all characters up to newline
        printf("char in buffer: %c\n", c);
    }
    scanf("%d", &number);


    printf("Result = %d * 5 = %d\n", number, number*5);
    
    return 0;
}