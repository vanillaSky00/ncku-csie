linux-time-lab/
├── Makefile
├── time_lab.h          # shared helpers
├── main.c              # CLI front-end (./time-lab <command> ...)
├── clocks.c            # clock_gettime / clock_settime / adjtime
├── sleep_demo.c        # sleep1 / sleep2 + duration measurement
├── alarm_demo.c        # SIGALRM one-shot rocket example
└── posix_timer_demo.c  # 10-ms periodic timer using SIGEV_THREAD
