import pandas as pd
import math
import os


class Task:

    def __init__(self, t_id, task_info, qualities, parallel_eff_per_quality, workload_path, quality_values):
        self.id = t_id
        self.type = task_info["task_type"]
        self.name = task_info["task_name"]
        self.out_degree = 0
        self.in_degree = 0
        self.num_versions = int(task_info["versions"])
        self.quality_list = [f for f in range(1, len(qualities) + 1)]
        self.qualities = qualities
        self.quality_values = quality_values
        self.parallel_eff_per_quality = parallel_eff_per_quality
        self.workload_list = [[[] for _ in range(len(self.quality_list))] for _ in range(self.num_versions)]
        if self.type == "READIMG" or self.type == "WRITEIMG":
            self.max_width = 1
        else:
            self.max_width = 1024
        available_workloads = []
        if workload_path != "":
            for v in range(self.num_versions):
                workload_file_path = os.path.join(workload_path, "workload_{}_v{}.csv".format(self.type, v + 1))
                workload_csv = pd.read_csv(workload_file_path)
                for q_in_idx in range(len(workload_csv)):
                    for q_out in self.qualities:
                        self.workload_list[v][q_in_idx].append(workload_csv.iloc[q_in_idx][q_out])
                        if workload_csv.iloc[q_in_idx][q_out] != -1:
                            available_workloads.append(workload_csv.iloc[q_in_idx][q_out])
        else:
            wl = [float(w) for w in task_info["workload_list"].split(",")]
            for v in range(self.num_versions):
                for q_in_idx in range(len(self.quality_list)):
                    for q_out_idx in range(len(self.qualities)):
                        self.workload_list[v][q_in_idx].append(wl[v * len(self.quality_list) * len(
                            self.quality_list) + q_in_idx * len(self.quality_list) + q_out_idx])
                        if wl[v * len(self.quality_list) * len(self.quality_list) + q_in_idx * len(
                                self.quality_list) + q_out_idx] != -1:
                            available_workloads.append(wl[v * len(self.quality_list) * len(
                                self.quality_list) + q_in_idx * len(self.quality_list) + q_out_idx])

        self.max_workload = max(available_workloads)
        self.min_workload = min(available_workloads)
        self.avg_workload = sum(available_workloads) / (len(available_workloads) or 1)
        self.fvf_df = pd.DataFrame(
            columns=["task_id", "f_in", "f_in_quality", "version", "f_out", "f_out_quality", "workload"])

        for v in range(self.num_versions):
            for q_in_idx in range(len(self.quality_list)):
                for q_out_idx in range(len(self.quality_list)):
                    self.fvf_df.loc[len(self.fvf_df)] = [t_id,
                                                         self.quality_list[q_in_idx],
                                                         self.get_quality_value(self.quality_list[q_in_idx]),
                                                         v + 1,
                                                         self.quality_list[q_out_idx],
                                                         self.get_quality_value(self.quality_list[q_out_idx]),
                                                         self.workload_list[v][q_in_idx][q_out_idx]
                                                         ]

    def get_workload(self, version, input_quality, output_quality):
        return self.workload_list[version - 1][input_quality - 1][output_quality - 1]

    def get_max_width(self, version, input_quality, output_quality):
        return self.max_width

    def get_quality_value(self, quality_index):
        if len(self.quality_values) == 0:
            return math.log2(self.qualities[quality_index - 1])
        else:
            return self.quality_values.iloc[0][self.qualities[quality_index - 1]]

    def get_measured_par_eff(self, version, quality, procs_alloc, setup):
        procs_alloc = int(procs_alloc)
        if setup == 0:
            if len(self.quality_values) == 0:
                return self.parallel_eff_per_quality[0][quality - 1][procs_alloc - 1]
            else:
                return self.parallel_eff_per_quality[version - 1][quality - 1][procs_alloc - 1]
        else:
            if procs_alloc <= len(self.parallel_eff_per_quality[0][quality - 1]):
                if len(self.quality_values) == 0:
                    return self.parallel_eff_per_quality[0][quality - 1][procs_alloc - 1]
                else:
                    return self.parallel_eff_per_quality[version - 1][quality - 1][procs_alloc - 1]
            elif self.max_width == 1:
                return 1 / procs_alloc
            else:
                if len(self.quality_values) == 0:
                    diff = 1.0 - self.parallel_eff_per_quality[0][quality - 1][-1]
                    measured_data_arr_size = len(self.parallel_eff_per_quality[0][quality - 1])
                else:
                    diff = 1.0 - self.parallel_eff_per_quality[version - 1][quality - 1][-1]
                    measured_data_arr_size = len(self.parallel_eff_per_quality[version - 1][quality - 1])
                value = 1.0 - ((diff * procs_alloc) / measured_data_arr_size)
                return value if value > 0 else 0.000001
