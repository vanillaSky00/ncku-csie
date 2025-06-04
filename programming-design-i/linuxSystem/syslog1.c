#include <syslog.h>
#include <stdio.h>
#include <fcntl.h>
#include <string.h>
#include <stdlib.h>
#include <unistd.h>

int main(int argc, char** argv){
    
    int fd = open(argv[1], O_WRONLY | O_TRUNC | O_CREAT, 0644);
    openlog("write", LOG_PID, LOG_USER);
    syslog (LOG_WARNING, "Log message");
    const char* writefile = (argc >= 2) ? argv[1] : "log.txt";
    const char* writestr = argv[2];

    if(fd == -1){
        syslog(LOG_ERR, "failed to open: %s", writefile);
        perror("open");
        closelog();
        close(fd);
        exit(1);
    }
    
    ssize_t bytes_writen = write(fd, writestr, strlen(writestr));

    if(bytes_writen == -1){
        syslog(LOG_ERR, "Failed to write");
        perror("write");
        closelog();
        close(fd);
        exit(2);
    }
    
    printf("write %zd btyes into the file %s", bytes_writen, writefile);
    closelog();
    close(fd);
    return 0;
}