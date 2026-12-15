#pragma once
#define _POSIX_C_SOURCE 200809L
#include <time.h>
#include <stdio.h>
#include <errno.h>
#include <string.h>

static inline double diff_ms(struct timespec a, struct timespec b){
    return (a.tv_sec - b.tv_sec) * 1000 + (a.tv_nsec - b.tv_nsec) / 1e6;
}

#define DIE(msg) do { perror(msg); return 1;} while (0)




/**
 * static → visible only inside each .c file that includes the header.
 * inline  → the compiler may embed the math right in the caller (no call overhead).
 * 
 * Wrapping in do{ … }while(0) makes it behave like a single statement, 
 * so you can safely write if (fail) DIE("foo"); without braces.
 */