#include<unistd.h>
#include<string.h>
#include<fcntl.h>
#include<stdio.h>
#include<stdlib.h>

int main(){
     int fd, sz, seek_pos;

     char buff[100] = {0};

     fd = open("output2.txt", O_RDONLY);

     if(fd == -1){
        perror("open");
        close(fd);
        exit(EXIT_FAILURE);
     }

     sz = read(fd, buff, 30);

     if(sz == -1){
        perror("read");
        close(fd);
        exit(EXIT_FAILURE);
     }
     printf("Read %d characters: %s\n", sz, buff);
     close(fd);

     fd = open("writeIntoIt", O_RDWR | O_CREAT, S_IRWXU | S_IRGRP);
     int wr = write(fd, buff, strlen(buff));

     printf("Write %d characters\n", wr);
     close(fd);


     char auff[200];
     fd = open("output2.txt", O_RDWR);

     seek_pos = lseek(fd, 5, SEEK_SET);
     sz = read(fd, auff, 10);

     printf("Read bytes are as follow: %s\n", auff);

     seek_pos = lseek(fd, 0, SEEK_END);
     strcpy(auff,"\nI have added this line using the lskeek function with seek_set");
     sz = write(fd, auff, strlen(auff));
     close(fd);
}