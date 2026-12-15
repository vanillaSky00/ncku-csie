void* thread_function(void* thread_params) {
    struct thread_data* thread_args = (struct thread_data*)thread_params;

    // 1. wait for [wait_us] microseconds
    usleep(thread_args->wait_us);

    // 2. try to obtain mutex lock
    pthread_mutex_lock(thread_args->mutex);

    // 3. after successfully getting mutex lock:
    //    append [write_string] to "./threading_output.txt"
    int fd = open(FILE_PATH, O_WRONLY | O_APPEND | O_CREAT, 0644);
    if (fd != -1) {
        write(fd, thread_args->write_string, thread_args->write_length);
        write(fd, "\n", 1); // optional: newline for readability
        close(fd);
    }

    //    wait [hold_us] microseconds, then release mutex
    usleep(thread_args->hold_us);
    pthread_mutex_unlock(thread_args->mutex);

    // free thread_args
    free(thread_args);

    return NULL;
}
