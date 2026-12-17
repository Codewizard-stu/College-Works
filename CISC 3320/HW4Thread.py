import collections, time, random, threading

MAX_LEN = 10
buff = collections.deque(maxlen=MAX_LEN)
lock = threading.Lock()

def producer(file):
    while True:
        data = file.readline()
        with lock:
            buff.append(data)
            if len(buff) == MAX_LEN:
                print("Producer: The buff is full, waiting...")
                time.sleep(10)
        print("Producer made a new item")

def consumer():
    while True:
        with lock:
            if len(buff) == 0:
                print("Consumer: The buff is empty, waiting...")
                time.sleep(10)
            else:
                buff.pop()
                print("Consumer consumed an item")
if __name__ == "__main__":
    f = open("Processes.txt")
    t1 = threading.Thread(target=producer, args=(f,))
    t2 = threading.Thread(target=consumer)
    t1.start().join()
    t2.start().join()
    f.close()