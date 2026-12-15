#include<unistd.h>
#include<string.h>
#include<fcntl.h>
#include<stdio.h>
#include<stdlib.h>


int main(){

    int fd, i;
    char buf[100];
    char buf2[2] = {'\n'};

    fd = open("log.txt", O_RDWR | O_SYNC);

    for(i = 0; i < 99; i++){
        buf[i] = 'b';
    }

    for(i = 0; i < 5; i++){
        (void)write(fd, buf, 99);
        (void)write(fd, buf2, 1);
    }
    printf("\nProgram2 exited\n");
    close(fd);


    return 0;
}