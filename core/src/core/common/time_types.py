from dataclasses import dataclass, field

@dataclass
class Time:
    seconds : float = 0.0

@dataclass
class TimeWindow:
    initial_time : Time
    deadline_time : Time