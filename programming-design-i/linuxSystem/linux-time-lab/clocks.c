/* clocks.c */
#include "time_lab.h"
#include <sys/time.h>
#include <unistd.h>

int cmd_list(void)
{
    struct { clockid_t id; const char *name; } clocks[] = {
        {CLOCK_REALTIME,           "CLOCK_REALTIME"},
        {CLOCK_MONOTONIC,          "CLOCK_MONOTONIC"},
        {CLOCK_PROCESS_CPUTIME_ID, "CLOCK_PROCESS_CPUTIME_ID"},
        {CLOCK_THREAD_CPUTIME_ID,  "CLOCK_THREAD_CPUTIME_ID"},
    };

    for (size_t i = 0; i < sizeof(clocks)/sizeof(clocks[0]); ++i) {
        struct timespec ts;
        if (clock_gettime(clocks[i].id, &ts) == 0)
            printf("%-25s  %ld.%09ld\n", clocks[i].name, ts.tv_sec, ts.tv_nsec);
        else
            printf("%-25s  (not supported)\n", clocks[i].name);
    }
    return 0;
}

/* ./time-lab set YYYY-MM-DDThh:mm:ss  */
int cmd_set(int argc, char **argv)
{
    if (argc < 1) { puts("need ISO-8601 date"); return 1; }
    struct tm tm = {0};
    if (strptime(argv[0], "%Y-%m-%dT%H:%M:%S", &tm) == NULL) { puts("bad date"); return 1; }

    struct timespec ts = { .tv_sec = timegm(&tm), .tv_nsec = 0 };
    if (clock_settime(CLOCK_REALTIME, &ts) != 0) DIE("clock_settime (need root or CAP_SYS_TIME)");
    puts("wall clock set!");
    return 0;
}

/* ./time-lab adj <delta_seconds>  (positive or negative, fractional ok) */
int cmd_adj(int argc, char **argv)
{
    if (argc < 1) { puts("need delta"); return 1; }
    double delta = atof(argv[0]);
    struct timeval tv = { .tv_sec = (time_t)delta,
                          .tv_usec = (suseconds_t)((delta - (time_t)delta)*1e6) };
    if (adjtime(&tv, NULL) != 0) DIE("adjtime");
    printf("adjusting clock by %+f seconds (slewing)\n", delta);
    return 0;
}
