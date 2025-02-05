import math


class Node:
    def __init__(self, spec):
        self.cores = spec["cores"]
        self.frequencies = spec["frequencies"]
        self.powers = spec["powers"]
        self.num_core_groups = 2 * self.cores - 1

    def get_base_power(self):
        return self.powers["BASE"][0]

    def get_groups(self, core_id):
        groups = []
        group = self.cores + core_id - 1
        while group > 0:
            groups.append(group)
            group = group // 2
        groups.reverse()
        return groups

    def get_group_width(self, group):
        return self.cores / 2 ** math.floor(math.log(group, 2))

    def get_groups_with_specific_width(self, width):
        if width > self.cores:
            return [1]
        pwr = math.floor(math.log(self.cores / width, 2))
        return [i for i in range(2 ** pwr, 2 ** (pwr + 1))]

    def get_max_makespan(self, total_workload):
        lower_bound = total_workload / (self.cores * self.frequencies[-1])
        upper_target = total_workload / (self.cores * self.frequencies[0])
        return (lower_bound + upper_target) / 2

    def get_task_runtime(self, task_workload, core_group, freq_lvl, parallel_efficiency):
        freq = self.frequencies[freq_lvl - 1]
        procs_alloc = self.get_group_width(core_group)
        return task_workload / (freq * procs_alloc * parallel_efficiency)

    def get_task_energy(self, task_workload, task_type, core_group, freq_lvl, parallel_efficiency):
        runtime = self.get_task_runtime(task_workload, core_group, freq_lvl, parallel_efficiency)
        return runtime * self.powers[task_type][freq_lvl - 1] * self.get_group_width(core_group)

    def get_max_power(self):
        max_computation_power = max(value[-1] for value in self.powers.values()) * self.cores
        max_power = self.get_base_power() + max_computation_power
        return max_power