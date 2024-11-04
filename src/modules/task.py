import pandas as pd


class Task:

    def __init__(self, task_id, task_type, task_name, num_versions, workload_list_str, max_width_list_str,
                 quality_list):
        self.task_id = task_id
        self.task_type = task_type
        self.task_name = task_name
        self.out_degree = 0
        self.in_degree = 0
        self.num_versions = int(num_versions)
        self.quality_list = quality_list
        wl = [float(w) for w in workload_list_str.split(",")]
        mwl = [int(mw) for mw in max_width_list_str.split(",")]
        available_workloads = [w for w in wl if w != -1]
        self.max_workload = max(available_workloads)
        self.min_workload = min(available_workloads)
        self.avg_workload = sum(available_workloads) / (len(available_workloads) or 1)
        self.workload_list = [[[] for _ in range(len(quality_list))] for v in range(self.num_versions)]
        self.max_width_list = [[[] for _ in range(len(quality_list))] for v in range(self.num_versions)]

        self.fvf_df = pd.DataFrame(
            columns=["task_id", "f_in", "f_in_quality", "version", "f_out", "f_out_quality", "workload"])

        for v in range(self.num_versions):
            for q_in_idx in range(len(quality_list)):
                for q_out_idx in range(len(quality_list)):
                    self.workload_list[v][q_in_idx].append(
                        wl[v * len(quality_list) * len(quality_list) + q_in_idx * len(quality_list) + q_out_idx])
                    self.max_width_list[v][q_in_idx].append(
                        mwl[v * len(quality_list) * len(quality_list) + q_in_idx * len(quality_list) + q_out_idx])

                    self.fvf_df.loc[len(self.fvf_df)] = [task_id,
                                                         quality_list[q_in_idx],
                                                         self.get_quality_value(quality_list[q_in_idx]),
                                                         v + 1,
                                                         quality_list[q_out_idx],
                                                         self.get_quality_value(quality_list[q_out_idx]),
                                                         wl[v * len(quality_list) * len(quality_list) + q_in_idx * len(
                                                                 quality_list) + q_out_idx]
                                                         ]

    def get_workload(self, version, input_quality, output_quality):
        return self.workload_list[version - 1][input_quality - 1][output_quality - 1]

    def get_max_width(self, version, input_quality, output_quality):
        return self.max_width_list[version - 1][input_quality - 1][output_quality - 1]

    def get_quality_value(self, quality_index):
        # TODO: Implement based on the QoE
        return quality_index
