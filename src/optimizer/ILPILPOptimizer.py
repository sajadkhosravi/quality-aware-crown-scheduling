from src.optimizer.optimizer import Optimizer
from data.config import ILP_CONFIG as config
from src.modules.optimizerStatus import Status as OPT_STATUS

import gurobipy as grb
import pandas as pd
import time


class ILPILPOptimizer(Optimizer):

    def __init__(self, resources, task_graph_handler, disabled_quality_list, min_quality=-1, max_makespan_eff=1):
        super().__init__(resources, task_graph_handler, disabled_quality_list, min_quality, max_makespan_eff)

        # ---------------- Load Optimizer -----------------
        self.opt_model_step1 = grb.Model(name="MIP Model")
        self.opt_model_step1.setParam('TimeLimit', config["OPTIMIZER_TIME_OUT"])

        self.opt_model_step2 = grb.Model(name="MIP Model")
        self.opt_model_step2.setParam('TimeLimit', config["OPTIMIZER_TIME_OUT"])
        # =================================================
        self.I = []
        self.J = []
        self.V = []
        self.F = []
        self.V_FIN_FOUT = []
        self.K = range(1, len(self.resources["frequencies"]) + 1)
        self.x_vars = {}
        self.z_vars = {}
        self.y_vars = {}

    def optimize_step_one(self):
        self.J = range(1, self.task_graph_handler.num_tasks + 1)
        self.V = [range(1, t.num_versions + 1) for t in self.task_graph_handler.tasks]
        self.F = self.task_graph_handler.quality_list

        self.y_vars = {
            (j, f_in, v, f_out): self.opt_model_step1.addVar(vtype=grb.GRB.BINARY,
                                                       name="y_{0}_{1}_{2}_{3}".format(j, f_in, v, f_out))
            for j in self.J for v in self.V[j - 1] for f_in in self.F for f_out in self.F}

        for j in self.J:
            for v in self.V[j - 1]:
                for f_in in self.F:
                    for f_out in self.F:
                        if self.task_graph_handler.tasks[j - 1].get_workload(v, f_in, f_out) == -1:
                            self.opt_model_step1.addConstr(
                                lhs=self.y_vars[j, f_in, v, f_out],
                                sense=grb.GRB.EQUAL,
                                rhs=0,
                                name="constraint_task_{0}_unavailable_qualities".format(j)
                            )

        for j in self.J:
            self.opt_model_step1.addConstr(
                lhs=grb.quicksum(
                    self.y_vars[j, f_in, v, f_out] for v in self.V[j - 1] for f_in in self.F for f_out in self.F),
                sense=grb.GRB.EQUAL,
                rhs=1,
                name="constraint_task_{0}_quality_selection".format(j)
            )

        for e in self.task_graph_handler.edges:
            for fprime in self.F:
                self.opt_model_step1.addConstr(
                    lhs=grb.quicksum(
                        self.y_vars[e.src, f_in, v, fprime] for v in self.V[e.src - 1] for f_in in self.F),
                    sense=grb.GRB.EQUAL,
                    rhs=grb.quicksum(
                        self.y_vars[e.dest, fprime, vprime, f_out] for vprime in self.V[e.dest - 1]
                        for f_out in self.F),
                    name="constraint_task_{0}_generate_required_format_for_task_{1}".format(e.src, e.dest)
                )

        for sink_task in self.task_graph_handler.get_sink_tasks():
            self.opt_model_step1.addConstr(
                lhs=grb.quicksum(
                    self.task_graph_handler.tasks[sink_task - 1].get_quality_value(f_out) * self.y_vars[
                        sink_task, f_in, v, f_out] for v in self.V[sink_task - 1] for f_in in self.F for f_out in self.F
                ),
                sense=grb.GRB.GREATER_EQUAL,
                rhs=self.min_quality,
                name="constraint_minimum_quality"
            )

            for v in self.V[sink_task - 1]:
                for f_in in self.F:
                    for f_out_d in self.disabled_quality_list:
                        self.opt_model_step1.addConstr(
                            lhs=self.y_vars[sink_task, f_in, v, f_out_d],
                            sense=grb.GRB.EQUAL,
                            rhs=0,
                            name="constraint_task_{0}_disabled_qualities".format(sink_task)
                        )

        objective = grb.quicksum(
            self.y_vars[j, f_in, v, f_out] * self.task_graph_handler.tasks[j - 1].get_workload(v, f_in, f_out) for j
            in self.J for v in self.V[j - 1] for f_in in self.F for f_out in self.F)

        self.opt_model_step1.ModelSense = grb.GRB.MINIMIZE
        self.opt_model_step1.setObjective(objective)
        start_time = time.perf_counter()
        self.opt_model_step1.optimize()
        end_time = time.perf_counter()

        optimization_time = end_time - start_time
        status = OPT_STATUS.INFEASIBLE
        if self.opt_model_step1.status == 9:
            status = OPT_STATUS.TIMEOUT
        elif self.opt_model_step1.SolCount > 0 and status != OPT_STATUS.TIMEOUT:
            status = OPT_STATUS.FEASIBLE

        return {
            "status": status,
            "opt_time": optimization_time
        }

    def optimize_step_two(self, r=1):
        self.I = range(1, self.get_num_groups() + 1)
        self.J = range(1, self.task_graph_handler.num_tasks + 1)
        self.V = [range(1, t.num_versions + 1) for t in self.task_graph_handler.tasks]
        self.F = self.task_graph_handler.quality_list

        max_makespan = self.get_max_makespan(self.task_graph_handler.total_workload) * self.max_makespan_eff

        self.x_vars = {
            (i, j, k): self.opt_model_step2.addVar(vtype=grb.GRB.BINARY, name="x_{0}_{1}_{2}".format(i, j, k))
            for i in self.I for j in self.J for k in self.K}

        # z_c = 1 iff node u must be active, i.e. if at least one task is mapped to node u
        self.z_vars = {(c): self.opt_model_step2.addVar(vtype=grb.GRB.BINARY, name="z_{0}".format(c)) for c in
                       range(1, self.get_num_cores() + 1)}

        for j in self.J:
            self.opt_model_step2.addConstr(
                lhs=grb.quicksum(
                    self.x_vars[i, j, k] for i in self.I for k in self.K),
                sense=grb.GRB.EQUAL,
                rhs=1,
                name="constraint_task_{0}_mapped".format(j)
            )

        for c in range(1, self.get_num_cores() + 1):
            self.opt_model_step2.addConstr(
                lhs=grb.quicksum(
                    self.x_vars[i, j, k] * self.get_task_runtime(self.task_graph_handler.tasks[j - 1], i,
                                                                 int(self.y_df.loc[self.y_df["task"] == j].iloc[0][
                                                                         "version"]),
                                                                 int(self.y_df.loc[self.y_df["task"] == j].iloc[0][
                                                                         "input_quality"]),
                                                                 int(self.y_df.loc[self.y_df["task"] == j].iloc[0][
                                                                         "output_quality"]), k) for i in
                    self.get_groups(c) for j in self.J for k in self.K),
                sense=grb.GRB.LESS_EQUAL,
                rhs=r * max_makespan,
                name="constraint_core_{0}_not_overload".format(c)
            )

        for c in range(1, self.get_num_cores() + 1):
            for i in self.get_groups(c):
                for j in self.J:
                    for k in self.K:
                        self.opt_model_step2.addConstr(
                            lhs=self.z_vars[c],
                            sense=grb.GRB.GREATER_EQUAL,
                            rhs=self.x_vars[i, j, k]
                        )

            self.opt_model_step2.addConstr(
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
        ) + grb.quicksum((self.z_vars[c] / self.get_num_cores()) * self.get_base_power() * max_makespan for c in
                         range(1, self.get_num_cores() + 1))

        self.opt_model_step2.ModelSense = grb.GRB.MINIMIZE
        self.opt_model_step2.setObjective(objective)
        start_time = time.perf_counter()
        self.opt_model_step2.optimize()
        end_time = time.perf_counter()

        optimization_time = end_time - start_time
        status = OPT_STATUS.INFEASIBLE
        if self.opt_model_step2.status == 9:
            status = OPT_STATUS.TIMEOUT
        elif self.opt_model_step2.SolCount > 0 and status != OPT_STATUS.TIMEOUT:
            status = OPT_STATUS.FEASIBLE

        return {
            "status": status,
            "opt_time": optimization_time
        }

    def optimize(self, r=1):
        step1_res = self.optimize_step_one()
        if step1_res["status"] == OPT_STATUS.INFEASIBLE:
            return step1_res
        elif step1_res["status"] == OPT_STATUS.TIMEOUT:
            return {
                "status": OPT_STATUS.INFEASIBLE,
                "opt_time": step1_res["opt_time"]
            }

        self.y_df = pd.DataFrame.from_dict(self.y_vars, orient="index", columns=["variable_object"])
        self.y_df.index = pd.MultiIndex.from_tuples(self.y_df.index,
                                                    names=["task", "input_quality", "version", "output_quality"])
        self.y_df.reset_index(inplace=True)
        self.y_df["solution_value"] = self.y_df["variable_object"].apply(lambda item: item.X)
        self.y_df.drop(columns=["variable_object"], inplace=True)
        self.y_df.sort_values(by=["task"], inplace=True)
        self.y_df = self.y_df[self.y_df.solution_value > 0.5]
        self.y_df.drop(columns=["solution_value"], inplace=True)

        step2_res = self.optimize_step_two(r)

        return {
            "status": step2_res["status"],
            "opt_time": step1_res["opt_time"] + step2_res["opt_time"]
        }

    def get_results(self, status):
        energy_df = pd.DataFrame(columns=["core_id", "execution", "idle", "base", "total"])
        time_df = pd.DataFrame()
        mapping_df = pd.DataFrame()
        z_df = pd.DataFrame()

        if self.opt_model_step2.SolCount > 0:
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
                total_energy += (z_df[z_df.core == c].iloc[0].solution_value / self.get_num_cores()) * max_makespan * \
                                self.resources["base_power"]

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
            "core_status": z_df
        }
