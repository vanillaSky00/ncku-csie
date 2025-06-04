#include<sys/types.h>
#include<unistd.h>
#include<fcntl.h>
#include<stdio.h>
#include<string.h>
//SEEK_CUR
//<0/0=current file position/>0

//SEEK_END
//SEEK_SET

int main(){
    int fd = open("sample.txt", O_RDONLY);
    off_t ret;
    ret = lseek(fd, (off_t)18, SEEK_SET);
    //ret = lseek(fd, 0, SEEK_CUR);
    //ret = lseek(fd, 0, SEEK_END);
    if(ret == (off_t) -1){
        perror("lseek");
    }
    char buf[100];
    ssize_t read_byte = read(fd, buf, sizeof(buf) - 1);
    //printf("%lld", ret);
    printf("%s", buf);
    //the sample:
    /**
     * All too well:
       I walked through the door with you
     */
    //read from base + 18 bytes:
    /**
     * lked
     */
}