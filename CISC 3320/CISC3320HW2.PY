#!/usr/bin/env python
import os, subprocess, signal, shlex
from sys import exit


class Job:
    def __init__(self, pid, command, background):
        self.pid = pid
        self.command = command
        self.background = background
        self.status = "Running" # running, Stopped, Done
        
jobs = {} # jod_id->job
next_job_id = 1
usercommand = ">>>"
while True:
    usercommand = input(">>>")
    commands = shlex.split(usercommand)
    if usercommand == "exit":
        break
    for currentjob in jobs.values():
        if(currentjob.status == "Running"):
            finished_pid, status = os.waitpid(currentjob.pid, os.WNOHANG)
            if finished_pid:
                currentjob.status = "Done"       
    if (commands.size >0 && commands[-1]=='&'):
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
        
    elif commands[0] == "fg":
        if commands[1] in jobs:
            os.waitpid(jobs[commands[1]].pid, 0)
            jobs[commands[1]].status = "Done"
    elif pid == 0:
        try:
            os.execvp(commands[0],commands)
        except FileNotFoundError:
            print(f"{commands[0]}: command not found")
            os._exit(1)
    elif background:
        jobs[next_job_id] = Job(pid,usercommand, background)
        print(f"[{next_job_id}]{pid}")
        next_job_id +=1
    else:
        os.waitpid(pid,0)
            
    
    


#Handling a signal your own process receives
    #def handle_sigchld(signum, frame):
     #   os.waitpid(-1, os.WNOHANG) #reap without blocking
    #signal.signal(signal.SIGCHLD, handle_sigchld)



exit()
