from enum import Enum


class Type(Enum):
    ILP = "ILP"
    ILP_ILP = "ILP_ILP"
    HEURISTIC_ILP = "HEURISTIC_ILP"
    LQ_HEURISTIC_ILP = "LQ_HEURISTIC_ILP"
    HQ_HEURISTIC_ILP = "HQ_HEURISTIC_ILP"
