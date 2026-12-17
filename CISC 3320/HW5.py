import os, subprocess, signal, shlex
from sys import exit

# class Job:
#     def __init__(self, pid, command, background):
#         self.pid = pid
#         self.command = command
#         self.background = background
#         self.status = "Running" # running, Stopped, Done
class memoryBlock: #memory created for memory allocation
    def __init__(self, address, size):
        self.address = address
        self.size = size
memory = {} # memory to be allocated
memory_blocks = [] # list of memory blocks
memory_blockA = [memoryBlock(1, 200)] # memory for size 200
memory_blockB = [memoryBlock(2, 300)] # memory for size 300
memory_blockC = [memoryBlock(3, 150)] # memory for size 150
memory_blocks = memory_blockA + memory_blockB + memory_blockC
policy = "FIFO" # default policy for memory allocation

usercommand = ">>>"
while True:
    usercommand = input(">>>")
    commands = shlex.split(usercommand)
    if commands and commands[0] == "exit":
        exit()
    elif commands[0] == "alloc":
        if len(commands) != 2:
            print("Usage: alloc <size>")
        size = int(commands[1])
        address = id(bytearray(size))
        memory[address] = bytearray(size)
        if(policy == "FIFO"):
            if commands [2] >= len(memory_blockA):
                memory_blockA.append(memoryBlock(address, size))
            elif commands [2] >= len(memory_blockB):
                memory_blockB.append(memoryBlock(address, size))
            elif commands [2] >= len(memory_blockC):
                memory_blockC.append(memoryBlock(address, size))
        if(policy == "bestfit"):
            if commands [2] <= len(memory_blockA) and commands [2] >=len(memeory_blockC):
                memory_blockA.append(memoryBlock(address, size))
            elif commands [2] >= len(memory_blockB):
                memory_blockB.append(memoryBlock(address, size))
            elif commands [2] >= len(memory_blockC):
                memory_blockC.append(memoryBlock(address, size))
        if(policy == "worstfit"):
            if (len(memory_blockB) == 0: #check if memory block B is empty
                memory_blockb.append(memoryBlock(address, size))
            elif commands [2] >= len(memory_blockB):
                memory_blockB.append(memoryBlock(address, size))
            elif commands [2] >= len(memory_blockC):
                memory_blockC.append(memoryBlock(address, size))
        print(f"Allocated {size} bytes at address {hex(address)}")
    elif commands[0] == "free":
        if len(commands) != 2:
            print("Usage: free <address>")
        address = int(commands[1], 16)
        if address in memory:
            del memory[address]
            print(f"Freed memory at address {hex(address)}")
        else:
            print(f"No allocated memory at address {hex(address)}")
    elif commands[0] == "stat":
        if len(commands) != 2:
            print("Usage: stat <address>")
        address = int(commands[1], 16)
        if address in memory:
            size = len(memory[address])
            print(f"Memory at address {hex(address)} has size {size} bytes")
        else:
            print(f"No allocated memory at address {hex(address)}")
    elif commands[0] == "policy":
        if len(commands) != 2:
            print("Usage: policy <policy>")
        policy = commands[1]
        if policy in ["FIFO"]:
            print(f"Swapping policy set to {policy}")
        else:
            print("Invalid policy. Valid policies are FIFO, LRU, LFU.")
    
exit()