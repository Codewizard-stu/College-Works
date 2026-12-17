import os, mmap, tracemalloc, sys
print(hex(id(os)))
with open("/proc/self/maps") as f:
    for line in list(f)[:8]:
        print(line.rstrip())
def mem_kb(pid):
    with open(f"/proc/{pid}/status") as f:
        info = {}
        for line in f:
            if line.startswith(("VmSize", "VmRSS")):
                key, val = line.split(":")
                info[key] = int(val.split()[0])      # value is in kB
    return info
print(mem_kb("self"))
with open("data.txt", "r+b") as f:
    mm = mmap.mmap(f.fileno(), 0)    # map the whole file into memory

    print(mm[:5])                    # read like a bytes object
    mm[0:5] = b"HELLO"               # write: the file changes too
    print(mm.find(b"world"))         # search without reading it all
    mm.flush()                       # force dirty pages to disk
    mm.close()
tracemalloc.start()

x = [i for i in range(1_000_000)]
current, peak = tracemalloc.get_traced_memory()
print(f"{current / 1e6:.1f} MB")      # about 40 MB
print(sys.getsizeof(x) // 1024, "KB") # the list object alone: ~8 MB

del x                                  # refcount -> 0, freed
print(tracemalloc.get_traced_memory()[0])   # ~0 bytes still traced

def rss_mb():
    for line in open('/proc/self/status'):
        if line.startswith('VmRSS'):
            return int(line.split()[1]) // 1024

print(rss_mb())          # ~8 MB    fresh interpreter
x = [i for i in range(1_000_000)]
print(rss_mb())          # ~47 MB   resident set grew
del x
print(rss_mb())          # ~10 MB   most memory returned
