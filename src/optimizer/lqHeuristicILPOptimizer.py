from queue import Queue, LifoQueue

from src.optimizer.optimizer import Optimizer
from data.config import ILP_CONFIG as config
from src.modules.optimizerStatus import Status as OPT_STATUS

import gurobipy as grb
import pandas as pd
import time


class LQHeuristicILPOptimizer(Optimizer):

    def __init__(self, resources, task_graph_handler, disabled_quality_list, min_quality=-1, max_makespan_eff=1):
        super().__init__(resources, task_graph_handler, disabled_quality_list, min_quality, max_makespan_eff)
        self.F = self.task_graph_handler.quality_list
        self.I = []
        self.J = []
        self.K = range(1, len(self.resources["frequencies"]) + 1)
        self.x_vars = {}
        self.z_vars = {}
        self.visited_task_stack = LifoQueue()

        # ---------------- Load Optimizer -----------------
        self.opt_model = grb.Model(name="MIP Model")
        self.opt_model.setParam('TimeLimit', config["OPTIMIZER_TIME_OUT"])
        # =================================================

    def get_available_fvf_df_list(self):
        available_fvf_list = []
        sink_tasks = self.task_graph_handler.get_sink_tasks()
        for task in self.task_graph_handler.tasks:
            fvf_df = task.fvf_df[(task.fvf_df["workload"] != -1)]
            if task.task_id in sink_tasks:
                fvf_df = fvf_df[
                    (fvf_df["f_out_quality"] >= self.min_quality) & (~fvf_df["f_out"].isin(self.disabled_quality_list))]

            fvf_df = fvf_df.sort_values(by=['workload'], ascending=[True])
            fvf_df["is_active"] = True

            if len(fvf_df) == 0:
                return []

            available_fvf_list.append(fvf_df)

        return available_fvf_list

    def get_cheapest_available_fvf(self, available_fvf_df):
        df = available_fvf_df[available_fvf_df["is_active"]].sort_values(by=['workload'], ascending=[True])
        if len(df) == 0:
            return tuple([-1, -1, -1])
        row = df.iloc[0]
        return tuple([row["f_in"], row["version"], row["f_out"]])

    def remove_unreachable_fvf(self, root_task_id, available_fvf_list):
        predecessors = self.task_graph_handler.get_predecessors(root_task_id)
        dfs_stack = LifoQueue()
        for p in predecessors:
            dfs_stack.put(p.task_id)
        while not dfs_stack.empty():
            task_id = dfs_stack.get()
            successors = self.task_graph_handler.get_successors(task_id)
            successors_f_in = list(set(available_fvf_list[successors[0].task_id - 1]["f_in"].tolist()))
            for s_idx in range(1, len(successors)):
                successors_f_in = list(
                    set(successors_f_in) & set(available_fvf_list[successors[s_idx].task_id - 1]["f_in"].tolist()))

            successors_f_in = list(set(successors_f_in) & set(available_fvf_list[task_id - 1]["f_out"].tolist()))

            if len(successors_f_in) == 0:
                return []

            available_fvf_list[task_id - 1] = available_fvf_list[task_id - 1].loc[
                available_fvf_list[task_id - 1]["f_out"].isin(successors_f_in)]

            if len(available_fvf_list[task_id - 1]) == 0:
                return []

            predecessors = self.task_graph_handler.get_predecessors(task_id)
            for p in predecessors:
                dfs_stack.put(p.task_id)

        return available_fvf_list

    def clone_available_fvf_list(self, available_fvf_list):
        available_fvf_list_copy = []
        for item in available_fvf_list:
            available_fvf_list_copy.append(item.copy(deep=True))

        return available_fvf_list_copy

    def optimize_step_one(self):
        selected_fvf_list = [(-1, -1, -1) for _ in range(self.task_graph_handler.num_tasks)]
        available_fvf_list = self.get_available_fvf_df_list()

        bfs_queue = Queue()
        if len(available_fvf_list) == 0:
            return [], OPT_STATUS.INFEASIBLE

        sink_tasks = self.task_graph_handler.get_sink_tasks()
        for sink_task_id in sink_tasks:
            bfs_queue.put(sink_task_id)

        while not bfs_queue.empty():
            task_id = bfs_queue.get()
            is_finalized = False
            while not is_finalized:
                selected_fvf_list[task_id - 1] = self.get_cheapest_available_fvf(available_fvf_list[task_id - 1])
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

            predecessors = self.task_graph_handler.get_predecessors(task_id)
            for p in predecessors:
                bfs_queue.put(p.task_id)

        for tid in range(self.task_graph_handler.num_tasks):
            if selected_fvf_list[tid] == (-1, -1, -1):
                return [], OPT_STATUS.INFEASIBLE

        return selected_fvf_list, OPT_STATUS.FEASIBLE

    def optimize_step_two(self, r=1):
        self.I = range(1, self.get_num_groups() + 1)
        self.J = range(1, self.task_graph_handler.num_tasks + 1)
        self.V = [range(1, t.num_versions + 1) for t in self.task_graph_handler.tasks]
        self.F = self.task_graph_handler.quality_list

        max_makespan = self.get_max_makespan(self.task_graph_handler.total_workload) * self.max_makespan_eff

        self.x_vars = {
            (i, j, k): self.opt_model.addVar(vtype=grb.GRB.BINARY, name="x_{0}_{1}_{2}".format(i, j, k))
            for i in self.I for j in self.J for k in self.K}

        # z_c = 1 iff node u must be active, i.e. if at least one task is mapped to node u
        self.z_vars = {(c): self.opt_model.addVar(vtype=grb.GRB.BINARY, name="z_{0}".format(c)) for c in
                       range(1, self.get_num_cores() + 1)}

        for j in self.J:
            self.opt_model.addConstr(
                lhs=grb.quicksum(
                    self.x_vars[i, j, k] for i in self.I for k in self.K),
                sense=grb.GRB.EQUAL,
                rhs=1,
                name="constraint_task_{0}_mapped".format(j)
            )

        for c in range(1, self.get_num_cores() + 1):
            self.opt_model.addConstr(
                lhs=grb.quicksum(
                    self.x_vars[i, j, k] * self.get_task_runtime(self.task_graph_handler.tasks[j - 1], i,
                                                                 int(self.y_df.loc[self.y_df["task"] == j].iloc[0][
                                                                         "version"]),
                                                                 int(self.y_df.loc[self.y_df["task"] == j].iloc[0][
                                                                         "input_quality"]),
                                                                 int(self.y_df.loc[self.y_df["task"] == j].iloc[0][
                                                                         "output_quality"]), k) for i in
                    self.get_groups(c)
                    for j in self.J for k in self.K),
                sense=grb.GRB.LESS_EQUAL,
                rhs=r * max_makespan,
                name="constraint_core_{0}_not_overload".format(c)
            )

        for c in range(1, self.get_num_cores() + 1):
            for i in self.get_groups(c):
                for j in self.J:
                    for k in self.K:
                        self.opt_model.addConstr(
                            lhs=self.z_vars[c],
                            sense=grb.GRB.GREATER_EQUAL,
                            rhs=self.x_vars[i, j, k]
                        )

            self.opt_model.addConstr(
                lhs=self.z_vars[c],
                sense=grb.GRB.LESS_EQUAL,
                rhs=grb.quicksum(
                    self.x_vars[i, j, k] for i in self.get_groups(c) for j in self.J for k in self.K
                )
            )

        # Objective function: energy

        objective = grb.quicksum(
            self.x_vars[i, j, k] * self.get_execution_energy(self.task_graph_handler.tasks[j - 1], i,
                                                             int(self.y_df.loc[self.y_df["task"] == j].iloc[0][
                                                                     "version"]),
                                                             int(self.y_df.loc[self.y_df["task"] == j].iloc[0][
                                                                     "input_quality"]),
                                                             int(self.y_df.loc[self.y_df["task"] == j].iloc[0][
                                                                     "output_quality"]), k) for i in self.I for j
            in self.J for k in self.K
        ) + grb.quicksum(
            (self.z_vars[c] / self.get_num_cores()) * self.get_base_power() * max_makespan for c in range(1, self.get_num_cores() + 1))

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

    def optimize(self, energy_budget, max_power, r=1):
        start_time_step_one = time.perf_counter()
        selected_fvf_list, status_step_one = self.optimize_step_one()
        end_time_step_one = time.perf_counter()
        optimization_time_step_one = end_time_step_one - start_time_step_one
        if status_step_one == OPT_STATUS.INFEASIBLE:
            return {
                "status": OPT_STATUS.INFEASIBLE,
                "opt_time": optimization_time_step_one
            }

        self.y_df = pd.DataFrame(selected_fvf_list, columns=['input_quality', 'version', 'output_quality'])
        self.y_df.insert(0, 'task', self.y_df.index + 1)

        step2_res = self.optimize_step_two(r)

        return {
            "status": step2_res["status"],
            "opt_time": optimization_time_step_one + step2_res["opt_time"]
        }

    def get_results(self, status):
        energy_df = pd.DataFrame(columns=["core_id", "execution", "idle", "base", "total"])
        time_df = pd.DataFrame()
        mapping_df = pd.DataFrame()
        z_df = pd.DataFrame()
        sink_task_quality_df = pd.DataFrame()

        if self.opt_model.SolCount > 0:
            if status == OPT_STATUS.TIMEOUT:
                # TODO: Check the solution is feasible
                return {}
            status = OPT_STATUS.FEASIBLE
            x_df = pd.DataFrame.from_dict(self.x_vars, orient="index", columns=["variable_object"])
            x_df.index = pd.MultiIndex.from_tuples(x_df.index, names=["group", "task", "frequency"])
            x_df.reset_index(inplace=True)
            x_df["solution_value"] = x_df["variable_object"].apply(lambda item: item.X)
            x_df.drop(columns=["variable_object"], inplace=True)
            x_df.sort_values(by=["task"], inplace=True)
            x_df = pd.merge(x_df, self.y_df, on='task', how='outer')
            mapping_df = x_df[x_df.solution_value > 0.5]
            sink_task_quality_df = mapping_df.loc[x_df["task"].isin(self.task_graph_handler.get_sink_tasks())]

            z_df = pd.DataFrame.from_dict(self.z_vars, orient="index", columns=["variable_object"])
            z_df = z_df.reset_index(names="core")
            z_df["solution_value"] = z_df["variable_object"].apply(lambda item: item.X)
            z_df.drop(columns=["variable_object"], inplace=True)
            z_df.sort_values(by=["core"], inplace=True)

            tc = {}
            for c in range(1, self.get_num_cores() + 1):
                tc[c] = 0
                for i in self.get_groups(c):
                    for idx in range(len(mapping_df[mapping_df.group == i])):
                        row = mapping_df[mapping_df.group == i].iloc[idx]
                        tc[c] += self.get_task_runtime(self.task_graph_handler.tasks[int(row.task) - 1], i,
                                                       int(row.version), int(row.input_quality),
                                                       int(row.output_quality), int(row.frequency))

            time_df = pd.DataFrame(tc.items(), columns=["core_id", "time"])

            makespan = time_df['time'].max()
            print(makespan)

            for c in range(1, self.get_num_cores() + 1):
                energy = 0
                for i in self.get_groups(c):
                    for idx in range(len(mapping_df[mapping_df.group == i])):
                        row = mapping_df[mapping_df.group == i].iloc[idx]
                        energy += self.get_execution_energy(self.task_graph_handler.tasks[int(row.task) - 1], i,
                                                            int(row.version), int(row.input_quality),
                                                            int(row.output_quality), int(row.frequency))
                core_energy = pd.DataFrame(
                    {"core_id": [c], "execution": [energy], "idle": [0.0], "base": [0.0], "total": [energy]})

                dfs_to_concat = [df for df in [energy_df, core_energy] if not df.empty and not df.isna().all().all()]
                energy_df = pd.concat(dfs_to_concat, ignore_index=True)

            execution_energy_sum = energy_df['execution'].sum()

            max_makespan = self.get_max_makespan(self.task_graph_handler.total_workload)
            total_energy = execution_energy_sum
            for c in range(1, self.get_num_cores() + 1):
                total_energy += (z_df[z_df.core == c].iloc[0].solution_value / self.get_num_cores()) * max_makespan * self.resources[
                    "base_power"]

            system_energy = pd.DataFrame({
                "core_id": ['system'],
                "execution": [execution_energy_sum],
                "idle": 0.0,  # [(max_makespan - makespan) * self.resources["idle_power"]],
                "base": [makespan * self.resources["base_power"]],
                "total": total_energy
            })

            energy_df = pd.concat([energy_df, system_energy], ignore_index=True)

        return {
            "status": status,
            "energy": energy_df,
            "time": time_df,
            "mapping": mapping_df,
            "core_status": z_df,
            "sink_task_quality": sink_task_quality_df
        }
