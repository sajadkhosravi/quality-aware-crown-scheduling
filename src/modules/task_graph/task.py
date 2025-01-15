import math

import pandas as pd


class Task:

    def __init__(self, t_id, task_info, qualities, parallel_eff_per_quality):
        self.id = t_id
        self.type = task_info["task_type"]
        self.name = task_info["task_name"]
        self.out_degree = 0
        self.in_degree = 0
        self.num_versions = int(task_info["versions"])
        self.quality_list = [f for f in range(1, len(qualities) + 1)]
        self.qualities = qualities
        self.parallel_eff_per_quality = parallel_eff_per_quality
        wl = [float(w) for w in task_info["workload_list"].split(",")]
        mwl = [int(mw) for mw in task_info["max_width_list"].split(",")]
        available_workloads = [w for w in wl if w != -1]
        self.max_workload = max(available_workloads)
        self.min_workload = min(available_workloads)
        self.avg_workload = sum(available_workloads) / (len(available_workloads) or 1)
        self.workload_list = [[[] for _ in range(len(self.quality_list))] for _ in range(self.num_versions)]
        self.max_width_list = [[[] for _ in range(len(self.quality_list))] for _ in range(self.num_versions)]

        self.fvf_df = pd.DataFrame(
            columns=["task_id", "f_in", "f_in_quality", "version", "f_out", "f_out_quality", "workload"])

        for v in range(self.num_versions):
            for q_in_idx in range(len(self.quality_list)):
                for q_out_idx in range(len(self.quality_list)):
                    self.workload_list[v][q_in_idx].append(
                        wl[v * len(self.quality_list) * len(self.quality_list) + q_in_idx * len(self.quality_list) + q_out_idx])
                    self.max_width_list[v][q_in_idx].append(
                        mwl[v * len(self.quality_list) * len(self.quality_list) + q_in_idx * len(self.quality_list) + q_out_idx])

                    self.fvf_df.loc[len(self.fvf_df)] = [t_id,
                                                         self.quality_list[q_in_idx],
                                                         self.get_quality_value(self.quality_list[q_in_idx]),
                                                         v + 1,
                                                         self.quality_list[q_out_idx],
                                                         self.get_quality_value(self.quality_list[q_out_idx]),
                                                         wl[v * len(self.quality_list) * len(self.quality_list) + q_in_idx * len(
                                                                 self.quality_list) + q_out_idx]
                                                         ]

    def get_workload(self, version, input_quality, output_quality):
        return self.workload_list[version - 1][input_quality - 1][output_quality - 1]

    def get_max_width(self, version, input_quality, output_quality):
        return self.max_width_list[version - 1][input_quality - 1][output_quality - 1]

    def get_quality_value(self, quality_index):
        # TODO: Implement based on the QoE
        return math.log(self.qualities[quality_index - 1], 2) ** 2

    def get_measured_par_eff(self, quality, procs_alloc):
        return self.parallel_eff_per_quality[quality - 1][int(procs_alloc) - 1]
