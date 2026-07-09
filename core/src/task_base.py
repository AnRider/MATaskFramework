# This file contains all data structures and base data clases 
# necessary for tasks description.

# IMPORT--------------------
from enum import Enum, auto


# ENUM ---------------------
class TaskStatus(Enum):
    PENDING = auto()
    ASSIGNED = auto()
    FINISHED = auto()

class TaskOutcome(Enum):
    UNSET = auto()
    FAILRE = auto()
    SUCCESS = auto()
    INTERRUPTED = auto()
    REJECTED = auto()

# STRUCTURES ----------------


# MAIN DATA CLASS -----------





# AUXILIAR DATA CLASES ------