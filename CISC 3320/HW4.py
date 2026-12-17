import multiprocessing, random
from pathlib import Path


MAX_LEN = 10


def producer(file_path, buff):
    try:
        with Path(file_path).open("r", encoding="utf-8") as file:
            for _ in file:
                buff.put(random.randint(1, 9))
                print("Producer made a new item")
    finally:
        buff.put(None)


def consumer(buff):
    while True:
        item = buff.get()
        if item is None:
            break
        print("Consumer: hi")
        print("Consumer consumed an item")


if __name__ == '__main__':
    buff = multiprocessing.Queue(maxsize=MAX_LEN)
    file_path = Path(__file__).with_name("demoprocesses.txt")
    producer_process = multiprocessing.Process(
        target=producer, args=(str(file_path), buff)
    )
    consumer_process = multiprocessing.Process(target=consumer, args=(buff,))

    producer_process.start()
    consumer_process.start()
    producer_process.join()
    consumer_process.join()
    buff.close()
    buff.join_thread()

    if producer_process.exitcode != 0:
        raise RuntimeError("Producer process failed")
    if consumer_process.exitcode != 0:
        raise RuntimeError("Consumer process failed")
