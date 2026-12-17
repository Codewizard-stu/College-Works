import collections, time, random, threading

MAX_LEN = 10
buff = collections.deque(maxlen=MAX_LEN)
lock = threading.Lock()


class ProducerConsumer(threading.Thread):
    def __init__(self):
        self.counter =0
        self.lock = threading.Lock()
    def Producer(self, file):
        while True:
            self.lock.acquire()
            self.counter+=1
            data = file.readline()
            buff.append(data)
            if len(buff) == MAX_LEN:
             print("Producer: The buff is full, waiting...")
             time.sleep(10)
            print("Producer made a new item")
            buff.append(random.randint(1, 9))
            self.lock.release()
    def Consumer(self):
        while True:
            self.lock.acquire()
            self.counter+=1
            print("Consumer: hi")
            if len(buff) == 0:
                print("Consumer: The buff is empty, waiting...")
                time.sleep(10)
            buff.pop()
            print("Consumer consumed an item")
            self.lock.release()
            

    def run(self):
        while True:
            data = self.file.readline()
            self.lock.acquire()
            buff.append(data)
            if len(buff) == MAX_LEN:
                print("Producer: The buff is full, waiting...")
                time.sleep(10)
            buff.append(random.randint(1, 9))
            print("Producer made a new item")
            self.lock.release()
                


if __name__ == "__main__":
    f = open(r"C:\Users\manof\Documents\GitHub\College-Works\CISC 3320\demoprocesses.txt", "r", encoding="utf-8")
    threading.Thread(target=ProducerConsumer().Producer, args=(f,)).start().join()
    threading.Thread(target=ProducerConsumer().Consumer).start().join()
    f.close()