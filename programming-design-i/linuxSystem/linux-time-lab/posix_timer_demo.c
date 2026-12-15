/* posix_timer_demo.c */
#include "time_lab.h"
#include <pthread.h>
#include <signal.h>

struct thread_data { pthread_mutex_t lock; unsigned long count; } g_td = {PTHREAD_MUTEX_INITIALIZER,0};

static void timer_thread(union sigval sv)
{
    struct thread_data *td = sv.sival_ptr;
    pthread_mutex_lock(&td->lock);
    td->count++;
    pthread_mutex_unlock(&td->lock);
}

int cmd_ptimer(int argc, char **argv)
{
    (void)argc;(void)argv;
    timer_t id;
    struct sigevent sev = { .sigev_notify          = SIGEV_THREAD,
                            .sigev_value.sival_ptr = &g_td,
                            .sigev_notify_function = timer_thread };

    if (timer_create(CLOCK_MONOTONIC, &sev, &id)!=0) DIE("timer_create");

    struct itimerspec its = { .it_interval = {0,10*1000*1000},   /* 10 ms */
                              .it_value    = {0,10*1000*1000} };
    timer_settime(id,0,&its,NULL);

    puts("running 2 s at 10 ms …");
    struct timespec ts={2,0};
    nanosleep(&ts,NULL);

    timer_delete(id);

    printf("handler ran %lu times (expected ~200)\n", g_td.count);
    return 0;
}
