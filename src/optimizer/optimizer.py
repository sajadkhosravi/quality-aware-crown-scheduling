from src.modules.optimizer.optimizer_status import Status as OPT_STATUS
import math
import os


class Optimizer:

    def __init__(self, node, task_graph, disabled_quality_list, min_quality, max_makespan_eff, setup):
        self.node = node
        self.task_graph = task_graph
        self.min_quality = min_quality
        self.max_makespan_eff = max_makespan_eff
        self.disabled_quality_list = disabled_quality_list
        self.setup = setup

    def optimize(self, alpha=0.001):
        pass

    def get_results(self, status, opt_time):
        pass