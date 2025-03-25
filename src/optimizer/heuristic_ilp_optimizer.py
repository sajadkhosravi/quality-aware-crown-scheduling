from src.optimizer.optimizer import Optimizer
from src.modules.optimizer.optimizer_status import Status as OPT_STATUS
from src.modules.optimizer.optimizer_type import Type as OPT_TYPE

from queue import Queue, LifoQueue
import gurobipy as grb
import pandas as pd
import time


class HeuristicILPOptimizer(Optimizer):

    def __init__(self, node, task_graph, disabled_quality_list, timeout, opt_type=OPT_TYPE.HQ_HEURISTIC_ILP,
                 min_quality=-1, max_makespan_eff=1, setup=0):
        super().__init__(node, task_graph, disabled_quality_list, min_quality, max_makespan_eff, setup)
        self.opt_type = opt_type
        self.ilp_timeout = timeout



    def get_available_fvf_df_list(self):
        available_fvf_list = []
        sink_tasks = self.task_graph.get_sink_tasks()
        for task in self.task_graph.tasks:
            fvf_df = task.fvf_df[(task.fvf_df["workload"] != -1)]
            if task.id in sink_tasks:
                fvf_df = fvf_df[
                    (fvf_df["f_out_quality"] >= self.min_quality) & (~fvf_df["f_out"].isin(self.disabled_quality_list))]

            fvf_df = fvf_df.sort_values(by=['workload'], ascending=[True])
            fvf_df["is_active"] = True

            if len(fvf_df) == 0:
                return []

            available_fvf_list.append(fvf_df)

        return available_fvf_list

    def get_highest_available_fvf(self, available_fvf_df):
        df = available_fvf_df[available_fvf_df["is_active"]].sort_values(by=['f_out', 'workload'],
                                                                         ascending=[False, True])
        if len(df) == 0:
            return tuple([-1, -1, -1])
        row = df.iloc[0]
        return tuple([row["f_in"], row["version"], row["f_out"]])

    def get_lowest_available_fvf(self, available_fvf_df):
        df = available_fvf_df[available_fvf_df["is_active"]].sort_values(by=['f_out', 'workload'], ascending=[True, True])
        if len(df) == 0:
            return tuple([-1, -1, -1])
        row = df.iloc[0]
        return tuple([row["f_in"], row["version"], row["f_out"]])

    def remove_unreachable_fvf(self, root_task_id, available_fvf_list):
        predecessors = self.task_graph.get_predecessors(root_task_id)
        dfs_stack = LifoQueue()
        for p in predecessors:
            dfs_stack.put(p.id)
        while not dfs_stack.empty():
            task_id = dfs_stack.get()
            successors = self.task_graph.get_successors(task_id)
            successors_f_in = list(set(available_fvf_list[successors[0].id - 1]["f_in"].tolist()))
            for s_idx in range(1, len(successors)):
                successors_f_in = list(
                    set(successors_f_in) & set(available_fvf_list[successors[s_idx].id - 1]["f_in"].tolist()))

            successors_f_in = list(set(successors_f_in) & set(available_fvf_list[task_id - 1]["f_out"].tolist()))

            if len(successors_f_in) == 0:
                return []

            available_fvf_list[task_id - 1] = available_fvf_list[task_id - 1].loc[
                available_fvf_list[task_id - 1]["f_out"].isin(successors_f_in)]

            if len(available_fvf_list[task_id - 1]) == 0:
                return []

            predecessors = self.task_graph.get_predecessors(task_id)
            for p in predecessors:
                dfs_stack.put(p.id)

        return available_fvf_list

    def clone_available_fvf_list(self, available_fvf_list):
        available_fvf_list_copy = []
        for item in available_fvf_list:
            available_fvf_list_copy.append(item.copy(deep=True))

        return available_fvf_list_copy

    def optimize_step_one(self):
        selected_fvf_list = [(-1, -1, -1) for _ in range(self.task_graph.num_tasks)]
        available_fvf_list = self.get_available_fvf_df_list()
        bfs_queue = Queue()

        if len(available_fvf_list) == 0:
            return [], OPT_STATUS.INFEASIBLE

        sink_tasks = self.task_graph.get_sink_tasks()
        for sink_task_id in sink_tasks:
            bfs_queue.put(sink_task_id)

        while not bfs_queue.empty():
            task_id = bfs_queue.get()
            is_finalized = False
            while not is_finalized:
                if self.opt_type == OPT_TYPE.LQ_HEURISTIC_ILP.value:
                    selected_fvf_list[task_id - 1] = self.get_lowest_available_fvf(available_fvf_list[task_id - 1])
                else:
                    selected_fvf_list[task_id - 1] = self.get_highest_available_fvf(available_fvf_list[task_id - 1])
                if selected_fvf_list[task_id - 1] == (-1, -1, -1):
                    return [], OPT_STATUS.INFEASIBLE
                available_fvf_list_copy = self.clone_available_fvf_list(available_fvf_list)
                available_fvf_list_copy[task_id - 1] = available_fvf_list_copy[task_id - 1].loc[
                    (available_fvf_list_copy[task_id - 1]["f_in"] == selected_fvf_list[task_id - 1][0])
                    & (available_fvf_list_copy[task_id - 1]["version"] == selected_fvf_list[task_id - 1][1])
                    & (available_fvf_list_copy[task_id - 1]["f_out"] == selected_fvf_list[task_id - 1][2])
                    ]
                available_fvf_list_copy = self.remove_unreachable_fvf(task_id, available_fvf_list_copy)
                if len(available_fvf_list_copy) == 0:
                    # Backtracking
                    available_fvf_list[task_id - 1].loc[
                        (available_fvf_list[task_id - 1]["f_in"] == selected_fvf_list[task_id - 1][0])
                        & (available_fvf_list[task_id - 1]["version"] == selected_fvf_list[task_id - 1][1])
                        & (available_fvf_list[task_id - 1]["f_out"] == selected_fvf_list[task_id - 1][2])
                        , "is_active"] = False
                    continue
                else:
                    available_fvf_list = available_fvf_list_copy
                    is_finalized = True

            predecessors = self.task_graph.get_predecessors(task_id)
            for p in predecessors:
                bfs_queue.put(p.id)

        for tid in range(self.task_graph.num_tasks):
            if selected_fvf_list[tid] == (-1, -1, -1):
                return [], OPT_STATUS.INFEASIBLE

        return selected_fvf_list, OPT_STATUS.FEASIBLE

    def optimize_step_two(self):
        self.I = range(1, self.node.num_core_groups + 1)
        self.J = range(1, self.task_graph.num_tasks + 1)


        max_makespan = self.node.get_max_makespan(self.task_graph.total_workload) * self.max_makespan_eff


        self.x_vars = {
            (i, j, k): self.opt_model.addVar(vtype=grb.GRB.BINARY, name="x_{0}_{1}_{2}".format(i, j, k))
            for i in self.I for j in self.J for k in self.K}

        # z_c = 1 iff node u must be active, i.e. if at least one task is mapped to node u
        self.z_vars = {(c): self.opt_model.addVar(vtype=grb.GRB.BINARY, name="z_{0}".format(c)) for c in
                       range(1, self.node.cores + 1)}

        for j in self.J:
            self.opt_model.addConstr(
                grb.quicksum(self.x_vars[i, j, k] for i in self.I for k in self.K) == 1,
                name="constraint_task_{0}_mapped".format(j)
            )

        for c in range(1, self.node.cores + 1):
            self.opt_model.addConstr(
                grb.quicksum(self.x_vars[i, j, k] * self.node.get_task_runtime(
                    self.task_graph.tasks[j - 1].get_workload(
                        int(self.y_df.loc[self.y_df["task"] == j].iloc[0]["version"]),
                        int(self.y_df.loc[self.y_df["task"] == j].iloc[0]["input_quality"]),
                        int(self.y_df.loc[self.y_df["task"] == j].iloc[0]["output_quality"])),
                    i,
                    k,
                    self.task_graph.tasks[j - 1].get_measured_par_eff(
                        int(self.y_df.loc[self.y_df["task"] == j].iloc[0]["version"]),
                        int(self.y_df.loc[self.y_df["task"] == j].iloc[0]["output_quality"]),
                        self.node.get_group_width(i), self.setup)) for i in
                             self.node.get_groups(c) for j in self.J for k in self.K) <= max_makespan,
                name="constraint_core_{0}_not_overload".format(c)
            )

        for c in range(1, self.node.cores + 1):
            for j in self.J:
                self.opt_model.addConstr(
                    self.z_vars[c] >= grb.quicksum(
                        self.x_vars[i, j, k] for i in self.node.get_groups(c) for k in self.K),
                    name="constraint_core_{0}_status_based_on_task_{1}".format(c, j)
                )

            self.opt_model.addConstr(
                self.z_vars[c] <= grb.quicksum(
                    self.x_vars[i, j, k] for i in self.node.get_groups(c) for j in self.J for k in self.K),
                name="constraint_core_{0}_status".format(c)
            )

        # Objective function: energy

        objective = grb.quicksum(self.x_vars[i, j, k] * self.node.get_task_energy(
            self.task_graph.tasks[j - 1].get_workload(int(self.y_df.loc[self.y_df["task"] == j].iloc[0]["version"]),
                                                      int(self.y_df.loc[self.y_df["task"] == j].iloc[0][
                                                              "input_quality"]), int(
                    self.y_df.loc[self.y_df["task"] == j].iloc[0]["output_quality"])),
            self.task_graph.tasks[j - 1].type, i, k, self.task_graph.tasks[j - 1].get_measured_par_eff(
                int(self.y_df.loc[self.y_df["task"] == j].iloc[0]["version"]),
                int(self.y_df.loc[self.y_df["task"] == j].iloc[0]["output_quality"]), self.node.get_group_width(i), self.setup)) for
                                 i in self.I for j in self.J for k in self.K) + grb.quicksum(
            (self.z_vars[c] / self.node.cores) * self.node.get_base_power() * max_makespan for c in
            range(1, self.node.cores + 1))

        self.opt_model.ModelSense = grb.GRB.MINIMIZE
        self.opt_model.setObjective(objective)
        start_time = time.perf_counter()
        self.opt_model.optimize()
        end_time = time.perf_counter()

        optimization_time = end_time - start_time
        status = OPT_STATUS.INFEASIBLE
        if self.opt_model.status == 9:
            status = OPT_STATUS.TIMEOUT
        elif self.opt_model.SolCount > 0 and status != OPT_STATUS.TIMEOUT:
            status = OPT_STATUS.FEASIBLE

        return {
            "status": status,
            "opt_time": optimization_time
        }

    def optimize(self, alpha=0.001):
        step2_res = {
            "status": OPT_STATUS.INFEASIBLE,
            "opt_time": 0.0
        }
        optimization_time_step_one = 0.0
        overall_time = 0.0
        for i in range(len(self.task_graph.quality_list)):
            self.F = self.task_graph.quality_list
            self.I = []
            self.J = []
            self.K = range(1, len(self.node.frequencies) + 1)
            self.x_vars = {}
            self.z_vars = {}
            self.visited_task_stack = LifoQueue()
            self.y_df = pd.DataFrame()

            # ---------------- Load Optimizer -----------------
            self.opt_model = grb.Model(name="MIP Model")
            self.opt_model.setParam('TimeLimit', self.ilp_timeout)
            # =================================================

            start_time_step_one = time.perf_counter()
            selected_fvf_list, status_step_one = self.optimize_step_one()
            end_time_step_one = time.perf_counter()
            optimization_time_step_one = end_time_step_one - start_time_step_one

            overall_time += optimization_time_step_one
            if status_step_one == OPT_STATUS.INFEASIBLE:
                return {
                    "status": OPT_STATUS.INFEASIBLE,
                    "opt_time": overall_time
                }

            self.y_df = pd.DataFrame(selected_fvf_list, columns=['input_quality', 'version', 'output_quality'])
            self.y_df.insert(0, 'task', self.y_df.index + 1)

            step2_res = self.optimize_step_two()

            overall_time += step2_res["opt_time"]

            if step2_res["status"] != OPT_STATUS.INFEASIBLE or self.opt_type == OPT_TYPE.LQ_HEURISTIC_ILP:
                break

            self.disabled_quality_list.append(self.task_graph.quality_list[len(self.task_graph.quality_list) - 1 - i])

        return {
            "status": step2_res["status"],
            "opt_time": overall_time
        }

    def get_results(self, status, opt_time):
        if self.opt_model.SolCount > 0:
            status = OPT_STATUS.FEASIBLE
            x_df = pd.DataFrame.from_dict(self.x_vars, orient="index", columns=["variable_object"])
            x_df.index = pd.MultiIndex.from_tuples(x_df.index, names=["group", "task", "frequency"])
            x_df.reset_index(inplace=True)
            x_df["solution_value"] = x_df["variable_object"].apply(lambda item: item.X)
            x_df.drop(columns=["variable_object"], inplace=True)
            x_df.sort_values(by=["task"], inplace=True)
            x_df = pd.merge(x_df, self.y_df, on='task', how='outer')
            mapping_df = x_df[x_df.solution_value > 0.5]

            sink_task_quality_df = mapping_df.loc[x_df["task"].isin(self.task_graph.get_sink_tasks())]

            z_df = pd.DataFrame.from_dict(self.z_vars, orient="index", columns=["variable_object"])
            z_df = z_df.reset_index(names="core")
            z_df["solution_value"] = z_df["variable_object"].apply(lambda item: item.X)
            z_df.drop(columns=["variable_object"], inplace=True)
            z_df.sort_values(by=["core"], inplace=True)

            tc = {}
            for c in range(1, self.node.cores + 1):
                tc[c] = 0
                for i in self.node.get_groups(c):
                    for idx in range(len(mapping_df[mapping_df.group == i])):
                        row = mapping_df[mapping_df.group == i].iloc[idx]
                        tc[c] += self.node.get_task_runtime(
                            self.task_graph.tasks[int(row.task) - 1].get_workload(int(row.version),
                                                                                  int(row.input_quality),
                                                                                  int(row.output_quality)),
                            i,
                            int(row.frequency),
                            self.task_graph.tasks[int(row.task) - 1].get_measured_par_eff(int(row.version),
                                                                                          int(row.output_quality),
                                                                                          self.node.get_group_width(i),
                                                                                          self.setup)
                        )

            core_time_df = pd.DataFrame(tc.items(), columns=["core_id", "time"])

            makespan = core_time_df['time'].max()
            print(makespan)

            execution_energy_sum = 0
            for idx in range(len(mapping_df)):
                row = mapping_df.iloc[idx]
                execution_energy_sum += self.node.get_task_energy(
                    self.task_graph.tasks[int(row.task) - 1].get_workload(int(row.version),
                                                                          int(row.input_quality),
                                                                          int(row.output_quality)),
                    self.task_graph.tasks[int(row.task) - 1].type,
                    int(row.group),
                    int(row.frequency),
                    self.task_graph.tasks[int(row.task) - 1].get_measured_par_eff(int(row.version),
                                                                                  int(row.output_quality),
                                                                                  self.node.get_group_width(
                                                                                      int(row.group)),
                                                                                  self.setup)
                )

            max_makespan = self.node.get_max_makespan(self.task_graph.total_workload) * self.max_makespan_eff
            base_energy = 0
            for c in range(1, self.node.cores + 1):
                base_energy += (z_df[z_df.core == c].iloc[
                                    0].solution_value / self.node.cores) * self.node.get_base_power() * max_makespan

            energy_df = pd.DataFrame({
                "execution": [execution_energy_sum],
                "idle": [0.0],
                "base": [base_energy],
                "total": [execution_energy_sum + base_energy]
            })

            time_df = pd.DataFrame({
                "time": [opt_time],
                "status": [status.value],
                "objective_value": [self.opt_model.objVal],
                "min_sink_quality": [int(sink_task_quality_df["output_quality"].min())],
                "avg_sink_quality": [int(sink_task_quality_df["output_quality"].mean())],
                "min_sink_quality_value": [
                    self.task_graph.tasks[0].get_quality_value(int(sink_task_quality_df["output_quality"].min()))],
                "avg_sink_quality_value": [
                    self.task_graph.tasks[0].get_quality_value(int(sink_task_quality_df["output_quality"].mean()))],
                "energy": [execution_energy_sum + base_energy]
            })
            return {
                "status": status,
                "mapping_df": mapping_df,
                "energy_df": energy_df,
                "core_time_df": core_time_df,
                "opt_time_df": time_df,
                "core_status_df": z_df,
                "sink_task_quality_df": sink_task_quality_df
            }

        else:
            time_df = pd.DataFrame({
                "time": [opt_time],
                "status": [status.value],
                "objective_value": [0.0],
                "min_sink_quality": [0],
                "avg_sink_quality": [0],
            })
            return {
                "status": OPT_STATUS.INFEASIBLE,
                "opt_time_df": time_df,
            }
