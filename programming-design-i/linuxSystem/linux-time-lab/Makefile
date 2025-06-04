CC      = gcc
CFLAGS  = -Wall -Wextra -O2 -pthread
SRC     = main.c clocks.c sleep_demo.c alarm_demo.c posix_timer_demo.c
OBJ     = $(SRC:.c=.o)

time-lab: $(OBJ)
	$(CC) $(CFLAGS) $^ -o $@

clean:
	rm -f $(OBJ) time-lab