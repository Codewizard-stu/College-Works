#!/usr/bin/env python
import os, subprocess, signal, shlex,multiprocessing, random
from sys import exit
from pathlib import Path

jobs = {} # jod_id->job
next_job_id = 1
usercommand = ">>>"
buffer = multiprocessing.Queue(maxsize=10)
class Job:
    def __init__(self, pid, command, background, arrival_time, burst_time, priority=0):
        self.pid = pid
        self.command = command
        self.background = background
        self.priority = 0 # priority can be used to implement scheduling policies
        self.status = "Running" # running, Stopped, Done
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.start_time = None
        self.completion_time = None
        self.waiting_time = 0
        self.turnaround_time = 0
    def __str__(self):
        return f"Job(pid={self.pid}, command='{self.command}', background={self.background}, priority={self.priority}, status='{self.status}', arrival_time={self.arrival_time}, burst_time={self.burst_time}, remaining_time={self.remaining_time}, start_time={self.start_time}, completion_time={self.completion_time}, waiting_time={self.waiting_time}, turnaround_time={self.turnaround_time})"
    def RR(self, time_quantum):
        # Implement Round Robin scheduling policy
        ordered = sorted(jobs.values(), key=lambda process: process.arrival_time)
        current_time = 0
        timeline = []
        queue = []
        index = 0

        while index < len(ordered) or queue:
            if not queue and index < len(ordered):
                current_time = max(current_time, ordered[index].arrival_time)

            while index < len(ordered) and ordered[index].arrival_time <= current_time:
                queue.append(ordered[index])
                index += 1

            process = queue.pop(0)
            if process.start_time is None:
                process.start_time = current_time

            time_slice = min(time_quantum, process.remaining_time)
            process.remaining_time -= time_slice
            current_time += time_slice

            while index < len(ordered) and ordered[index].arrival_time <= current_time:
                queue.append(ordered[index])
                index += 1

            if process.remaining_time == 0:
                process.completion_time = current_time
                process.turnaround_time = process.completion_time - process.arrival_time
                process.waiting_time = process.turnaround_time - process.burst_time
            else:
                queue.append(process)

            timeline.append((process.pid, current_time))
    def FCFS(self):
        # Implement First-Come, First-Served scheduling policy
        ordered = sorted(jobs.values(), key=lambda process: process.arrival_time)
        current_time = 0
        timeline = []

        for process in ordered:
            if current_time < process.arrival_time:
                current_time = process.arrival_time
            process.start_time = current_time
            current_time += process.burst_time
            process.completion_time = current_time
            process.turnaround_time = process.completion_time - process.arrival_time
            process.waiting_time = process.turnaround_time - process.burst_time

            timeline.append((process.pid, current_time))

while True:
    usercommand = input(">>>")
    commands = shlex.split(usercommand)
    if usercommand == "exit":
        break
    for currentjob in jobs.values():
        if(currentjob.status == "Running"):
            finished_pid, status = os.waitpid(currentjob.pid, os.WNOHANG)
            currentjob.remaining_time -= 1  # Decrement remaining time
            if currentjob.remaining_time <= 0:
                currentjob.status = "Done"
                currentjob.completion_time = os.times()[4]  # Record completion time
            if finished_pid:
                currentjob.status = "Done"
                currentjob.completion_time = os.times()[4]  # Record completion time       
    if (len(commands) > 0 and commands[-1] == '&'):
        commands.pop()
        background = True
    else:
        background = False
    
    pid = os.fork()
    if(commands[0] == "jobs"):
        for job_id, job in jobs.items():
            print(f"[{job_id}] {job.status}\t{job.command}")
        
    elif commands[0] == "kill":
        if commands[1] in jobs:
            os.kill(jobs[commands[1]].pid, signal.SIGKILL)
            jobs[commands[1]].status = "Terminated"
            jobs[commands[1]].completion_time = os.times()[4]  # Record completion time
        
    elif commands[0] == "fg":
        if commands[1] in jobs:
            os.waitpid(jobs[commands[1]].pid, 0)
            jobs[commands[1]].status = "Done"
            jobs[commands[1]].completion_time = os.times()[4]  # Record completion time
    elif(commands[0] == "Policy"):
        if commands[1] == "RR":
            time_quantum = int(commands[2])
            Job.RR(Job, time_quantum)
            print("Round Robin scheduling applied.")
        elif commands[1] == "FCFS":
            Job.FCFS(Job)
            print("First-Come, First-Served scheduling applied.")
        else:
            print("Unknown scheduling policy.")
    elif(commands[0] == "schedule"):
        print("Scheduling Policy: Round Robin")
        print("Job ID\tPID\tCommand\tStatus\tArrival Time\tBurst Time\tRemaining Time\tStart Time\tCompletion Time\tWaiting Time\tTurnaround Time")
        for job_id, job in jobs.items():
            print(f"{job_id}\t{job.pid}\t{job.command}\t{job.status}\t{job.arrival_time}\t{job.burst_time}\t{job.remaining_time}\t{job.start_time}\t{job.completion_time}\t{job.waiting_time}\t{job.turnaround_time}")
    elif(commands[0] == "memstat"):
        mem_info = subprocess.run(["free", "-h"], capture_output=True, text=True)
        print(mem_info.stdout)
    elif(commands[0] == "fsstat"):
        fs_info = subprocess.run(["df", "-h"], capture_output=True, text=True)
        print(fs_info.stdout)
    elif pid == 0:
        try:
            os.execvp(commands[0],commands)
        except FileNotFoundError:
            print(f"{commands[0]}: command not found")
            os._exit(1)
    elif background:
        jobs[next_job_id] = Job(pid,usercommand, background, os.times()[4], 10)
        print(f"[{next_job_id}]{pid}")
        next_job_id +=1
    else:
        os.waitpid(pid,0)
            
    #Handling a signal your own process receives
    #def handle_sigchld(signum, frame):
    #   os.waitpid(-1, os.WNOHANG) #reap without blocking
    #signal.signal(signal.SIGCHLD, handle_sigchld)
exit()