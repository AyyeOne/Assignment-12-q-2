import time
import random
from threading import Thread, current_thread, Condition

# Condition is used to synchronize the generator and archiver threads so they
# take turns safely accessing the shared log buffer. It lets a thread wait
# until the buffer is in the correct state, then continue when notified.

# is_empty maintains the buffer state by tracking whether a log is currently
# stored in the shared buffer. If is_empty is True, the generator may write.
# If is_empty is False, the archiver may process the log.

class LogBuffer:
    def __init__(self):
        self.current_log = None
        self.is_empty = True
        self.condition = Condition()

    def write_log(self, log_msg):
        with self.condition:
            while not self.is_empty:
                print(f"{current_thread().name} waiting, buffer is full.")
                self.condition.wait()

            print(f"{current_thread().name} wrote log: {log_msg}")
            self.current_log = log_msg
            self.is_empty = False

            self.condition.notify_all()

    def archive_log(self):
        with self.condition:
            while self.is_empty:
                print(f"{current_thread().name} waiting, buffer is empty.")
                self.condition.wait()

            log_msg = self.current_log
            print(f"{current_thread().name} archived log: {log_msg}")
            self.current_log = None
            self.is_empty = True

            self.condition.notify_all()
            return log_msg


class LogGenerator(Thread):
    def __init__(self, buffer, log_count):
        super().__init__(name="LogGenerator")
        self.buffer = buffer
        self.log_count = log_count

    def run(self):
        for i in range(1, self.log_count + 1):
            time.sleep(random.random())
            log_msg = f"Log entry #{i}"
            self.buffer.write_log(log_msg)


class LogArchiver(Thread):
    def __init__(self, buffer, log_count):
        super().__init__(name="LogArchiver")
        self.buffer = buffer
        self.log_count = log_count

    def run(self):
        for _ in range(self.log_count):
            time.sleep(random.random())
            self.buffer.archive_log()


def main():
    LOG_COUNT = 5
    buffer = LogBuffer()

    gen = LogGenerator(buffer, LOG_COUNT)
    arc = LogArchiver(buffer, LOG_COUNT)

    gen.start()
    arc.start()

    gen.join()
    arc.join()

    print("\nLog Maintenance Complete.")


if __name__ == "__main__":
    main()