import heapq
from collections import deque
from pathlib import Path


class SimProcess:
    def __init__(self, pid, arrival_time, burst_time, priority=0):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.priority = priority
        self.start_time = None
        self.completion_time = None


def load_processes(filepath):
    processes = []

    with Path(filepath).open("r", encoding="utf-8") as workload_file:
        for line_number, line in enumerate(workload_file, start=1):
            line = line.strip()
            if not line:
                continue

            fields = [field.strip() for field in line.split(",")]
            if len(fields) not in (3, 4):
                raise ValueError(
                    f"Invalid workload on line {line_number}: expected "
                    "PID,arrival,burst[,priority]"
                )

            try:
                arrival_time = int(fields[1])
                burst_time = int(fields[2])
                priority = int(fields[3]) if len(fields) == 4 else 0
            except ValueError as error:
                raise ValueError(
                    f"Invalid numeric value on workload line {line_number}"
                ) from error

            if arrival_time < 0:
                raise ValueError(f"Negative arrival time on line {line_number}")
            if burst_time < 0:
                raise ValueError(f"Negative burst time on line {line_number}")

            processes.append(
                SimProcess(fields[0], arrival_time, burst_time, priority)
            )

    return processes


def scheduler(processes, algorithm="FCFS", quantum=None):
    algorithms = {
        "FCFS": FCFS,
        "SJF": SJF,
        "RR": RR,
        "PRIORITY": priority_scheduling,
        "MLFQ": MLFQ,
    }
    try:
        selected = algorithms[algorithm.upper()]
    except KeyError as error:
        raise ValueError(f"Unknown scheduling algorithm: {algorithm}") from error
    return selected(processes, quantum)


def FCFS(processes, quantum=None):
    ordered = sorted(processes, key=lambda process: process.arrival_time)
    current_time = 0
    timeline = []

    for process in ordered:
        process.remaining_time = process.burst_time
        process.start_time = None
        process.completion_time = None

        if current_time < process.arrival_time:
            current_time = process.arrival_time

        process.start_time = current_time
        process.completion_time = current_time + process.remaining_time
        timeline.append(
            (process.pid, process.start_time, process.completion_time)
        )
        current_time = process.completion_time
        process.remaining_time = 0
        print("PID   Arrival  Burst  Start  Completion  Waiting  Turnaround")
        while timeline:
            pid, start, completion = timeline.pop(0)
            turnaround = completion - process.arrival_time
            waiting = turnaround - process.burst_time
            print(
                f"{pid:<5} {process.arrival_time:<8} {process.burst_time:<6} "
                f"{start:<6} {completion:<11} "
                f"{waiting:<8} {turnaround}"
            )
        print("\nAverage Waiting Time:", sum(completion - process.arrival_time - process.burst_time for pid, start, completion in timeline) / len(timeline))
        print("Average Turnaround Time:", sum(completion - process.arrival_time for pid, start, completion in timeline) / len(timeline))

def SJF(processes, quantum=None):
    ordered = sorted(processes, key=lambda process: (process.arrival_time, process.burst_time))
    current_time = 0
    timeline = []

    for process in ordered:
        process.remaining_time = process.burst_time
        process.start_time = None
        process.completion_time = None

        if current_time < process.arrival_time:
            current_time = process.arrival_time

        process.start_time = current_time
        process.completion_time = current_time + process.remaining_time
        timeline.append(
            (process.pid, process.start_time, process.completion_time)
        )
        current_time = process.completion_time
        process.remaining_time = 0

    return timeline

def RR(processes, quantum):
    ordered = sorted(processes, key=lambda process: process.arrival_time)
    current_time = 0
    timeline = []
    queue = []
    index = 0

    while index < len(ordered) or queue:
        while index < len(ordered) and ordered[index].arrival_time <= current_time:
            queue.append(ordered[index])
            index += 1

        if not queue:
            current_time = ordered[index].arrival_time
            continue

        process = queue.pop(0)

        if process.start_time is None:
            process.start_time = current_time

        time_slice = min(quantum, process.remaining_time)
        process.remaining_time -= time_slice
        current_time += time_slice

        if process.remaining_time == 0:
            process.completion_time = current_time
            timeline.append(
                (process.pid, process.start_time, process.completion_time)
            )
        else:
            queue.append(process)

    return timeline

def priority_scheduling(processes, quantum=None):
    if quantum is not None:
         time_slice = quantum
    else:
        time_slice = 1

    ordered = sorted(
        processes,
        key=lambda process: (process.arrival_time, str(process.pid)),
    )
    current_time = 0
    timeline = []
    ready = []
    arrival_index = 0

    for process in ordered:
        process.remaining_time = process.burst_time
        process.start_time = None
        process.completion_time = None
        process.waiting_time = 0

    while arrival_index < len(ordered) or ready:
        while (
            arrival_index < len(ordered)
            and ordered[arrival_index].arrival_time <= current_time
        ):
            ready.append(ordered[arrival_index])
            arrival_index += 1

        if not ready:
            current_time = ordered[arrival_index].arrival_time
            continue

        heap = []
        for ready_index, process in enumerate(ready):
            effective_priority = process.priority - (process.waiting_time // 5)
            heapq.heappush(
                heap,
                (effective_priority, process.arrival_time, str(process.pid), ready_index, process),
            )

        _, _, _, ready_index, process = heapq.heappop(heap)
        ready.pop(ready_index)

        if process.start_time is None:
            process.start_time = current_time

        run_time = min(time_slice, process.remaining_time)
        process.remaining_time -= run_time
        current_time += run_time

        for waiting_process in ready:
            waiting_process.waiting_time += run_time

        if process.remaining_time == 0:
            process.completion_time = current_time
            timeline.append(
                (process.pid, process.start_time, process.completion_time)
            )
        else:
            process.waiting_time = 0
            ready.append(process)
        print("PID   Arrival  Burst  Start  Completion  Waiting  Turnaround")
        while timeline:
            pid, start, completion = timeline.pop(0)
            turnaround = completion - process.arrival_time
            waiting = turnaround - process.burst_time
            print(
                f"{pid:<5} {process.arrival_time:<8} {process.burst_time:<6} "
                f"{start:<6} {completion:<11} "
                f"{waiting:<8} {turnaround}"
            )
def print_process_metrics(processes):
    print("PID   Arrival  Burst  Start  Completion  Waiting  Turnaround")

    total_waiting = 0
    total_turnaround = 0

    for process in processes:
        turnaround = process.completion_time - process.arrival_time
        waiting = turnaround - process.burst_time
        total_waiting += waiting
        total_turnaround += turnaround
        print(
            f"{process.pid:<5} {process.arrival_time:<8} {process.burst_time:<6} "
            f"{process.start_time:<6} {process.completion_time:<11} "
            f"{waiting:<8} {turnaround}"
        )

    if processes:
        average_waiting = total_waiting / len(processes)
        average_turnaround = total_turnaround / len(processes)
    else:
        average_waiting = 0
        average_turnaround = 0

    print(f"\nAverage Waiting Time:    {average_waiting:.2f}")
    print(f"Average Turnaround Time: {average_turnaround:.2f}")


def MLFQ(processes, quantum=None):
    if quantum is not None:
        if not isinstance(quantum, int) or quantum <= 0:
            raise ValueError("quantum must be a positive integer")
        q0_quantum = quantum
    else:
        q0_quantum = 4

    q1_quantum = q0_quantum * 2
    queues = [deque(), deque(), deque()]
    ordered = sorted(processes, key=lambda process: (process.arrival_time, str(process.pid)))
    arrival_index = 0
    current_time = 0
    timeline = []

    for process in ordered:
        process.remaining_time = process.burst_time
        process.start_time = None
        process.completion_time = None

    print("Time   PID   Queue   Action")

    while arrival_index < len(ordered) or any(queues):
        while (
            arrival_index < len(ordered)
            and ordered[arrival_index].arrival_time <= current_time
        ):
            queues[0].append(ordered[arrival_index])
            arrival_index += 1

        queue_index = next(
            (index for index, queue in enumerate(queues) if queue),
            None,
        )

        if queue_index is None:
            current_time = ordered[arrival_index].arrival_time
            continue

        process = queues[queue_index].popleft()

        if process.start_time is None:
            process.start_time = current_time

        if queue_index == 0:
            run_time = min(q0_quantum, process.remaining_time)
        elif queue_index == 1:
            run_time = min(q1_quantum, process.remaining_time)
        else:
            run_time = process.remaining_time

        process.remaining_time -= run_time
        end_time = current_time + run_time

        if process.remaining_time == 0:
            process.completion_time = end_time
            timeline.append((process.pid, process.start_time, process.completion_time))
            print(f"{current_time:<6} {process.pid:<5} Q{queue_index:<5} Finishes at t={end_time}")
        elif queue_index < 2:
            queues[queue_index + 1].append(process)
            print(
                f"{current_time:<6} {process.pid:<5} Q{queue_index:<5} "
                f"Runs full quantum ({run_time}) -> demoted to Q{queue_index + 1}"
            )
        else:
            queues[2].append(process)

        current_time = end_time

    print()
    print_process_metrics(ordered)
    return timeline


def main():
    import argparse

    parser = argparse.ArgumentParser(description="CPU scheduling simulator")
    parser.add_argument("--workload", required=True, help="Path to a workload CSV file")
    parser.add_argument(
        "--algo",
        required=True,
        choices=("fcfs", "sjf", "rr", "priority", "mlfq"),
        help="Scheduling algorithm",
    )
    parser.add_argument("--quantum", type=int, default=None, help="Round-robin quantum")
    args = parser.parse_args()

    processes = load_processes(args.workload)
    algorithms = {
        "fcfs": "FCFS",
        "sjf": "SJF",
        "rr": "RR",
        "priority": "PRIORITY",
        "mlfq": "MLFQ",
    }
    scheduler(processes, algorithms[args.algo], args.quantum)


if __name__ == "__main__":
    main()
