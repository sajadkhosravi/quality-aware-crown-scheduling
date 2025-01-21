from src.modules.optimizer.optimizer_status import Status as OPT_STATUS
import math
import os


class Optimizer:

    def __init__(self, node, task_graph, disabled_quality_list, min_quality, max_makespan_eff):
        self.node = node
        self.task_graph = task_graph
        self.min_quality = min_quality
        self.max_makespan_eff = max_makespan_eff
        self.disabled_quality_list = disabled_quality_list

    # def get_num_cores(self):
    #     return self.resources["cores"]
    #
    # def get_num_groups(self):
    #     return self.resources["cores"] * 2 - 1
    #
    # def get_base_power(self):
    #     return self.resources["base_power"]
    #
    # def get_idle_power(self):
    #     return self.resources["idle_power"]
    #
    # def get_groups(self, core_id):
    #     groups = []
    #     group = self.resources["cores"] + core_id - 1
    #     while group > 0:
    #         groups.append(group)
    #         group = group // 2
    #     groups.reverse()
    #     return groups
    #
    # def get_group_width(self, group):
    #     return self.resources["cores"] / 2 ** math.floor(math.log(group, 2))
    #
    # def get_groups_with_specific_width(self, width):
    #     if width > self.resources["cores"]:
    #         return [1]
    #     pwr = math.floor(math.log(self.resources["cores"] / width, 2))
    #     return [i for i in range(2 ** pwr, 2 ** (pwr + 1))]
    #
    # def get_par_eff(self, max_width, procs_alloc):
    #     R = 0.3
    #     if procs_alloc == 1:
    #         return 1.0
    #     if procs_alloc > 1 and procs_alloc <= max_width:
    #         return 1.0 - R * procs_alloc ** 2 / max_width ** 2
    #     return 0.000001
    #
    # def get_measured_par_eff(self, task_type, quality, procs_alloc):
    #     return self.resources["parallel_eff_per_quality"][self.resources["resolutions"][quality - 1]][task_type][
    #         int(procs_alloc) - 1]

    # def get_task_runtime(self, task, core_group, version, input_quality, output_quality, freq_lvl):
    #     freq = self.resources["frequencies"][freq_lvl - 1]
    #     procs_alloc = self.get_group_width(core_group)
    #     return task.get_workload(version, input_quality, output_quality) / (
    #             freq * procs_alloc * self.get_measured_par_eff(task.task_type, input_quality, procs_alloc))
    #
    # def get_execution_energy(self, task, core_group, version, input_quality, output_quality, freq_lvl):
    #     runtime = self.get_task_runtime(task, core_group, version, input_quality, output_quality, freq_lvl)
    #     return runtime * self.resources["powers"][task.task_type][freq_lvl - 1] * self.get_group_width(core_group)
    #
    # def get_max_makespan(self, total_workload):
    #     cores = self.resources["cores"]
    #     lower_bound = total_workload / (cores * self.resources["frequencies"][-1])
    #     upper_target = total_workload / (cores * self.resources["frequencies"][0])
    #     return (lower_bound + upper_target) / 2

    def optimize(self, energy_budget, max_power, r=1):
        pass

    def get_results(self, status, opt_time, energy_budget):
        pass