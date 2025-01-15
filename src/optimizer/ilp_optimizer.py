from src.optimizer.optimizer import Optimizer
from src.modules.optimizer.optimizer_status import Status as OPT_STATUS

import gurobipy as grb
import pandas as pd
import time


class ILPOptimizer(Optimizer):

    def __init__(self, node, task_graph, disabled_quality_list, timeout, min_quality=0, max_makespan_eff=1):
        super().__init__(node, task_graph, disabled_quality_list, min_quality, max_makespan_eff)

        # ---------------- Load Optimizer -----------------
        self.opt_model = grb.Model(name="MIP Model")
        self.opt_model.setParam('TimeLimit', timeout)
        # =================================================

    # def optimize(self, r=1):
    #     self.I = range(1, self.get_num_groups() + 1)
    #     self.J = range(1, self.task_graph_handler.num_tasks + 1)
    #     self.V = [range(1, t.num_versions + 1) for t in self.task_graph_handler.tasks]
    #     self.F = self.task_graph_handler.quality_list
    #
    #     max_makespan = self.get_max_makespan(self.task_graph_handler.total_workload) * self.max_makespan_eff
    #
    #     self.x_vars = {
    #         (i, j, (f_in, v, f_out), k): self.opt_model.addVar(vtype=grb.GRB.BINARY,
    #                                                            name="x_{0}_{1}_{2}_{3}".format(i, j, (f_in, v, f_out),
    #                                                                                            k))
    #         for i in self.I for j in self.J for v in self.V[j - 1] for f_in in self.F for f_out in self.F for k in
    #         self.K}
    #
    #     # z_c = 1 iff node u must be active, i.e. if at least one task is mapped to node u
    #     self.z_vars = {(c): self.opt_model.addVar(vtype=grb.GRB.BINARY, name="z_{0}".format(c)) for c in
    #                    range(1, self.get_num_cores() + 1)}
    #
    #     # TODO: edit paper
    #     for j in self.J:
    #         for v in self.V[j - 1]:
    #             for f_in in self.F:
    #                 for f_out in self.F:
    #                     if self.task_graph_handler.tasks[j - 1].get_workload(v, f_in, f_out) == -1:
    #                         for i in self.I:
    #                             for k in self.K:
    #                                 self.opt_model.addConstr(
    #                                     lhs=self.x_vars[i, j, (f_in, v, f_out), k],
    #                                     sense=grb.GRB.EQUAL,
    #                                     rhs=0,
    #                                     name="constraint_task_{0}_unavailable_qualities".format(j)
    #                                 )
    #
    #     for j in self.J:
    #         self.opt_model.addConstr(
    #             lhs=grb.quicksum(
    #                 self.x_vars[i, j, (f_in, v, f_out), k] for i in self.I for v in self.V[j - 1] for f_in in self.F for
    #                 f_out in self.F for k in self.K),
    #             sense=grb.GRB.EQUAL,
    #             rhs=1,
    #             name="constraint_task_{0}_mapped".format(j)
    #         )
    #
    #     for c in range(1, self.get_num_cores() + 1):
    #         self.opt_model.addConstr(
    #             lhs=grb.quicksum(
    #                 self.x_vars[i, j, (f_in, v, f_out), k] * self.get_task_runtime(self.task_graph_handler.tasks[j - 1],
    #                                                                                i, v, f_in, f_out, k) for i in
    #                 self.get_groups(c) for j in self.J for v in self.V[j - 1] for f_in in self.F for f_out in self.F for
    #                 k in self.K
    #             ),
    #             sense=grb.GRB.LESS_EQUAL,
    #             rhs=r * max_makespan,
    #             name="constraint_core_{0}_not_overload".format(c)
    #         )
    #     for e in self.task_graph_handler.edges:
    #         for fprime in self.F:
    #             self.opt_model.addConstr(
    #                 lhs=grb.quicksum(
    #                     self.x_vars[i, e.src, (f_in, v, fprime), k] for i in self.I for v in self.V[e.src - 1] for
    #                     f_in in self.F for k in self.K),
    #                 sense=grb.GRB.EQUAL,
    #                 rhs=grb.quicksum(
    #                     self.x_vars[iprime, e.dest, (fprime, vprime, f_out), kprime] for iprime in self.I for
    #                     vprime in self.V[e.dest - 1] for f_out in self.F for kprime in self.K),
    #                 name="constraint_task_{0}_generate_required_format_for_task_{1}".format(e.src, e.dest)
    #             )
    #
    #     for c in range(1, self.get_num_cores() + 1):
    #         for i in self.get_groups(c):
    #             for j in self.J:
    #                 for v in self.V[j - 1]:
    #                     for f_in in self.F:
    #                         for f_out in self.F:
    #                             for k in self.K:
    #                                 self.opt_model.addConstr(
    #                                     lhs=self.z_vars[c],
    #                                     sense=grb.GRB.GREATER_EQUAL,
    #                                     rhs=self.x_vars[i, j, (f_in, v, f_out), k]
    #                                 )
    #
    #         self.opt_model.addConstr(
    #             lhs=self.z_vars[c],
    #             sense=grb.GRB.LESS_EQUAL,
    #             rhs=grb.quicksum(
    #                 self.x_vars[i, j, (f_in, v, f_out), k] for i in self.get_groups(c) for j in self.J for v in
    #                 self.V[j - 1] for f_in in self.F for f_out in self.F for k in self.K
    #             )
    #         )
    #
    #     for sink_task in self.task_graph_handler.get_sink_tasks():
    #         self.opt_model.addConstr(
    #             lhs=grb.quicksum(
    #                 self.task_graph_handler.tasks[sink_task - 1].get_quality_value(f_out) * self.x_vars[
    #                     i, sink_task, (f_in, v, f_out), k] for i in self.I for v in
    #                 self.V[sink_task - 1] for f_in in self.F for f_out in self.F for k in self.K
    #             ),
    #             sense=grb.GRB.GREATER_EQUAL,
    #             rhs=self.min_quality,
    #             name="constraint_minimum_quality"
    #         )
    #
    #         for v in self.V[sink_task - 1]:
    #             for f_in in self.F:
    #                 for f_out_d in self.disabled_quality_list:
    #                     for i in self.I:
    #                         for k in self.K:
    #                             self.opt_model.addConstr(
    #                                 lhs=self.x_vars[i, sink_task, (f_in, v, f_out_d), k],
    #                                 sense=grb.GRB.EQUAL,
    #                                 rhs=0,
    #                                 name="constraint_task_{0}_disabled_qualities".format(sink_task)
    #                             )
    #
    #     # Objective function: energy
    #     objective = grb.quicksum(
    #         self.x_vars[i, j, (f_in, v, f_out), k] * self.get_execution_energy(self.task_graph_handler.tasks[j - 1], i,
    #                                                                            v, f_in, f_out, k) for i in self.I for j
    #         in self.J for v in self.V[j - 1] for f_in in self.F for f_out in self.F for k in self.K
    #     ) + grb.quicksum(
    #         (self.z_vars[c] / self.get_num_cores()) * self.get_base_power() * max_makespan for c in
    #         range(1, self.get_num_cores() + 1))
    #
    #     self.opt_model.ModelSense = grb.GRB.MINIMIZE
    #     self.opt_model.setObjective(objective)
    #     start_time = time.perf_counter()
    #     self.opt_model.optimize()
    #     end_time = time.perf_counter()
    #
    #     optimization_time = end_time - start_time
    #     status = OPT_STATUS.INFEASIBLE
    #     if self.opt_model.status == 9:
    #         status = OPT_STATUS.TIMEOUT
    #     elif self.opt_model.SolCount > 0 and status != OPT_STATUS.TIMEOUT:
    #         status = OPT_STATUS.FEASIBLE
    #
    #     return {
    #         "status": status,
    #         "opt_time": optimization_time
    #     }

    def optimize(self, energy_budget, max_power, r=1):
        self.K = range(1, len(self.node.frequencies) + 1)
        self.x_vars = {}
        self.z_vars = {}
        self.I = range(1, self.node.num_core_groups + 1)
        self.J = range(1, self.task_graph.num_tasks + 1)
        self.V = [range(1, task.num_versions + 1) for task in self.task_graph.tasks]
        self.F = self.task_graph.quality_list

        max_makespan = self.node.get_max_makespan(self.task_graph.total_workload) * self.max_makespan_eff

        self.x_vars = {(i, (j, v, f, fprime), k): self.opt_model.addVar(vtype=grb.GRB.BINARY,
                                                                        name="x_{0}_{1}_{2}".format(i,
                                                                                                    (j, v, f, fprime),
                                                                                                    k)) for i in self.I
                       for j in self.J for v in self.V[j - 1] for f in self.F for fprime in self.F for k in self.K}

        # z_c = 1 iff node u must be active, i.e. if at least one task is mapped to node u
        self.z_vars = {(c): self.opt_model.addVar(vtype=grb.GRB.BINARY, name="z_{0}".format(c)) for c in
                       range(1, self.node.cores + 1)}

        # TODO: edit paper
        for j in self.J:
            for v in self.V[j - 1]:
                for f in self.F:
                    for fprime in self.F:
                        if self.task_graph.tasks[j - 1].get_workload(v, f, fprime) == -1:
                            for i in self.I:
                                for k in self.K:
                                    self.x_vars[i, (j, v, f, fprime), k].setAttr(grb.GRB.Attr.UB, 0.0)
                                    self.x_vars[i, (j, v, f, fprime), k].setAttr(grb.GRB.Attr.LB, 0.0)
                                    # self.opt_model.addConstr(
                                    #     lhs=self.x_vars[i, j, (f_in, v, f_out), k],
                                    #     sense=grb.GRB.EQUAL,
                                    #     rhs=0,
                                    #     name="constraint_task_{0}_unavailable_qualities".format(j)
                                    # )

        for j in self.J:
            self.opt_model.addConstr(
                grb.quicksum(
                    self.x_vars[i, (j, v, f, fprime), k] for i in self.I for v in self.V[j - 1] for f in self.F for
                    fprime in self.F for k in self.K) == 1,
                name="constraint_task_{0}_mapped".format(j)
            )

            # self.opt_model.addConstr(
            #     lhs=grb.quicksum(
            #         self.x_vars[i, (j, v, f, fprime), k] for i in self.I for v in self.V[j - 1] for f in self.F for
            #         fprime in self.F for k in self.K),
            #     sense=grb.GRB.EQUAL,
            #     rhs=1,
            #     name="constraint_task_{0}_mapped".format(j)
            # )

        for c in range(1, self.node.cores + 1):
            self.opt_model.addConstr(
                grb.quicksum(self.x_vars[i, (j, v, f, fprime), k] * self.node.get_task_runtime(
                    self.task_graph.tasks[j - 1].get_workload(v, f, fprime), i, k,
                    self.task_graph.tasks[j - 1].get_measured_par_eff(fprime, self.node.get_group_width(i))) for i in
                             self.node.get_groups(c) for j in self.J for v in self.V[j - 1] for f in self.F for
                             fprime in self.F for k in self.K) <= r * max_makespan,
                name="constraint_core_{0}_not_overload".format(c)
            )
            # self.opt_model.addConstr(
            #     lhs=grb.quicksum(self.x_vars[i, (j, v, f, fprime), k] * self.node.get_task_runtime(
            #         self.task_graph.tasks[j - 1].get_workload(v, f, fprime), i, k,
            #         self.task_graph.parallel_eff_per_quality[self.task_graph.tasks[j - 1].type][f - 1]) for i in
            #                      self.node.get_groups(c) for j in self.J for v in self.V[j - 1] for f in self.F for
            #                      fprime in self.F for k in self.K),
            #     sense=grb.GRB.LESS_EQUAL,
            #     rhs=r * max_makespan,
            #     name="constraint_core_{0}_not_overload".format(c)
            # )
        for e in self.task_graph.edges:
            for fprime in self.F:
                self.opt_model.addConstr(
                    grb.quicksum(
                        self.x_vars[i, (e.src, v, f, fprime), k] for i in self.I for v in self.V[e.src - 1] for f in
                        self.F for k in self.K) == grb.quicksum(
                        self.x_vars[iprime, (e.dest, vprime, fprime, fdprime), kprime] for iprime in self.I for vprime
                        in self.V[e.dest - 1] for fdprime in self.F for kprime in self.K),
                    name="constraint_task_{0}_generate_required_format_for_task_{1}".format(e.src, e.dest)
                )
                # self.opt_model.addConstr(
                #     lhs=grb.quicksum(
                #         self.x_vars[i, e.src, (f_in, v, fprime), k] for i in self.I for v in self.V[e.src - 1] for
                #         f_in in self.F for k in self.K),
                #     sense=grb.GRB.EQUAL,
                #     rhs=grb.quicksum(
                #         self.x_vars[iprime, e.dest, (fprime, vprime, f_out), kprime] for iprime in self.I for
                #         vprime in self.V[e.dest - 1] for f_out in self.F for kprime in self.K),
                #     name="constraint_task_{0}_generate_required_format_for_task_{1}".format(e.src, e.dest)
                # )

        for c in range(1, self.node.cores + 1):
            for j in self.J:
                self.opt_model.addConstr(
                    self.z_vars[c] >= grb.quicksum(
                        self.x_vars[i, (j, v, f, fprime), k] for i in self.node.get_groups(c) for v in self.V[j - 1] for
                        f in self.F for fprime in self.F for k in self.K),
                    name="constraint_core_{0}_status_based_on_task_{1}".format(c, j)
                )
                # for i in self.node.get_groups(c):
                #     for v in self.V[j - 1]:
                #         for f in self.F:
                #             for fprime in self.F:
                #                 for k in self.K:
                # self.opt_model.addConstr(
                #     lhs=self.z_vars[c],
                #     sense=grb.GRB.GREATER_EQUAL,
                #     rhs=self.x_vars[i, j, (f_in, v, f_out), k]
                # )

            self.opt_model.addConstr(
                self.z_vars[c] <= grb.quicksum(
                    self.x_vars[i, (j, v, f, fprime), k] for i in self.node.get_groups(c) for j in self.J for v in
                    self.V[j - 1] for f in self.F for fprime in self.F for k in self.K),
                name="constraint_core_{0}_status".format(c)
            )
            # self.opt_model.addConstr(
            #     lhs=self.z_vars[c],
            #     sense=grb.GRB.LESS_EQUAL,
            #     rhs=grb.quicksum(
            #         self.x_vars[i, j, (f_in, v, f_out), k] for i in self.get_groups(c) for j in self.J for v in
            #         self.V[j - 1] for f_in in self.F for f_out in self.F for k in self.K
            #     )
            # )

        self.opt_model.addConstr(
            grb.quicksum(self.task_graph.tasks[sink_task - 1].get_quality_value(fprime) * self.x_vars[
                i, (sink_task, v, f, fprime), k] for sink_task in self.task_graph.get_sink_tasks() for i in self.I for v
                         in self.V[sink_task - 1] for f in self.F for fprime in self.F for k in self.K
                         ) >= self.min_quality * len(self.task_graph.get_sink_tasks()),
        )
        # self.opt_model.addConstr(
        #     lhs=grb.quicksum(
        #         self.task_graph_handler.tasks[sink_task - 1].get_quality_value(f_out) * self.x_vars[
        #             i, sink_task, (f_in, v, f_out), k] for sink_task in self.task_graph_handler.get_sink_tasks() for i
        #         in self.I for v in self.V[sink_task - 1] for f_in in self.F for f_out in self.F for k in self.K
        #     ),
        #     sense=grb.GRB.GREATER_EQUAL,
        #     rhs=self.min_quality * len(self.task_graph_handler.get_sink_tasks()),
        #     name="constraint_minimum_quality"
        # )

        for sink_task in self.task_graph.get_sink_tasks():
            for v in self.V[sink_task - 1]:
                for f in self.F:
                    for fprime_disabled in self.disabled_quality_list:
                        for i in self.I:
                            for k in self.K:
                                self.x_vars[i, (sink_task, v, f, fprime_disabled), k].setAttr(grb.GRB.Attr.UB, 0.0)
                                self.x_vars[i, (sink_task, v, f, fprime_disabled), k].setAttr(grb.GRB.Attr.LB, 0.0)
                                # self.opt_model.addConstr(
                                #     lhs=self.x_vars[i, sink_task, (f_in, v, f_out_d), k],
                                #     sense=grb.GRB.EQUAL,
                                #     rhs=0,
                                #     name="constraint_task_{0}_disabled_qualities".format(sink_task)
                                # )

        self.opt_model.addConstr(
            grb.quicksum(self.x_vars[i, (j, v, f, fprime), k] * self.node.get_task_energy(
                self.task_graph.tasks[j - 1].get_workload(v, f, fprime), self.task_graph.tasks[j - 1].type, i, k,
                self.task_graph.tasks[j - 1].get_measured_par_eff(fprime, self.node.get_group_width(i))) for i in self.I
                         for j in self.J for v in self.V[j - 1] for f in self.F for fprime in self.F for k in
                         self.K) + grb.quicksum(
                (self.z_vars[c] / self.node.cores) * self.node.get_base_power() * max_makespan for c in
                range(1, self.node.cores + 1)) <= energy_budget,
            name="constraint_energy_budget"
        )
        # self.opt_model.addConstr(
        #     lhs=grb.quicksum(
        #         self.x_vars[i, j, (f_in, v, f_out), k] * self.get_execution_energy(self.task_graph_handler.tasks[j - 1],
        #                                                                            i, v, f_in, f_out, k) for i in self.I
        #         for j in self.J for v in self.V[j - 1] for f_in in self.F for f_out in self.F for k in
        #         self.K) + grb.quicksum(
        #         (self.z_vars[c] / self.get_num_cores()) * self.get_base_power() * max_makespan for c in
        #         range(1, self.get_num_cores() + 1)),
        #     sense=grb.GRB.LESS_EQUAL,
        #     rhs=energy_budget
        # )
        # Objective function: energy
        # objective = grb.quicksum(
        #     self.x_vars[i, j, (f_in, v, f_out), k] * self.get_execution_energy(self.task_graph_handler.tasks[j - 1], i,
        #                                                                        v, f_in, f_out, k) for i in self.I for j
        #     in self.J for v in self.V[j - 1] for f_in in self.F for f_out in self.F for k in self.K
        # ) + grb.quicksum(
        #     (self.z_vars[c] / self.get_num_cores()) * self.get_base_power() * max_makespan for c in
        #     range(1, self.get_num_cores() + 1))

        max_quality = self.task_graph.tasks[0].get_quality_value(
            len(self.task_graph.quality_list))  # * len(self.task_graph.get_sink_tasks())
        max_energy = max_power * max_makespan

        objective = ((grb.quicksum(
            self.x_vars[i, (sink, v, f, fprime), k] * self.task_graph.tasks[sink - 1].get_quality_value(fprime) for sink
            in self.task_graph.get_sink_tasks() for i in self.I for v in self.V[sink - 1] for f in self.F for fprime in
            self.F for k in self.K) / len(self.task_graph.get_sink_tasks())) / max_quality) - ((grb.quicksum(
            self.x_vars[i, (j, v, f, fprime), k] * self.node.get_task_energy(
                self.task_graph.tasks[j - 1].get_workload(v, f, fprime), self.task_graph.tasks[j - 1].type, i, k,
                self.task_graph.tasks[j - 1].get_measured_par_eff(fprime, self.node.get_group_width(i))) for i in self.I
            for j in self.J for v in self.V[j - 1] for f in self.F for fprime in self.F for k in
            self.K) + grb.quicksum(
            (self.z_vars[c] / self.node.cores) * self.node.get_base_power() * max_makespan for c in
            range(1, self.node.cores + 1))) / max_energy)

        # objective = (grb.quicksum(
        #     self.x_vars[i, sink, (f_in, v, f_out), k] * self.task_graph_handler.tasks[sink - 1].get_quality_value(f_out)
        #     for sink in self.task_graph_handler.get_sink_tasks() for i in self.I for v in self.V[sink - 1] for f_in in
        #     self.F for f_out in self.F for k in self.K) / self.task_graph_handler.tasks[0].get_quality_value(
        #     len(self.F) - 1) * len(self.task_graph_handler.get_sink_tasks())) - ((grb.quicksum(
        #     self.x_vars[i, j, (f_in, v, f_out), k] * self.get_execution_energy(self.task_graph_handler.tasks[j - 1],
        #                                                                        i, v, f_in, f_out, k) for i in self.I
        #     for j in self.J for v in self.V[j - 1] for f_in in self.F for f_out in self.F for k in
        #     self.K) + grb.quicksum(
        #     (self.z_vars[c] / self.get_num_cores()) * self.get_base_power() * max_makespan for c in
        #     range(1, self.get_num_cores() + 1))) / (max_power * max_makespan))

        self.opt_model.ModelSense = grb.GRB.MAXIMIZE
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

    def get_results(self, status, opt_time, energy_budget):
        if self.opt_model.SolCount > 0:
            if status == OPT_STATUS.TIMEOUT:
                # TODO: Check the solution is feasible
                pass
            status = OPT_STATUS.FEASIBLE
            x_df = pd.DataFrame.from_dict(self.x_vars, orient="index", columns=["variable_object"])
            x_df.index = pd.MultiIndex.from_tuples(x_df.index, names=["group", "task_incarnation", "frequency"])
            x_df.reset_index(inplace=True)
            x_df["solution_value"] = x_df["variable_object"].apply(lambda item: item.X)
            x_df.drop(columns=["variable_object"], inplace=True)
            x_df[['task', 'version', 'input_quality', 'output_quality']] = pd.DataFrame(
                x_df['task_incarnation'].tolist(), index=x_df.index)
            x_df.sort_values(by=["task"], inplace=True)
            x_df = x_df.drop(columns=['task_incarnation'])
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
                            self.task_graph.tasks[int(row.task) - 1].get_measured_par_eff(int(row.output_quality),
                                                                                          self.node.get_group_width(i))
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
                    self.task_graph.tasks[int(row.task) - 1].get_measured_par_eff(int(row.output_quality),
                                                                                  self.node.get_group_width(
                                                                                      int(row.group)))
                )
            # for i in self.I:
            #     for idx in range(len(mapping_df[mapping_df.group == i])):
            #         row = mapping_df[mapping_df.group == i].iloc[idx]
            #         execution_energy_sum += self.node.get_task_energy(
            #             self.task_graph.tasks[int(row.task) - 1].get_workload(int(row.version),
            #                                                                   int(row.input_quality),
            #                                                                   int(row.output_quality)),
            #             self.task_graph.tasks[int(row.task) - 1].type,
            #             i,
            #             int(row.frequency),
            #             self.task_graph.tasks[int(row.task) - 1].get_measured_par_eff(int(row.output_quality),
            #                                                                           self.node.get_group_width(i))
            #         )

            max_makespan = self.node.get_max_makespan(self.task_graph.total_workload) * self.max_makespan_eff
            base_energy = 0
            for c in range(1, self.node.cores + 1):
                base_energy += (z_df[z_df.core == c].iloc[
                                    0].solution_value / self.node.cores) * self.node.get_base_power() * max_makespan

            energy_df = pd.DataFrame({
                "execution": [execution_energy_sum],
                "idle": [0.0],
                "base": [base_energy],
                "total": [execution_energy_sum + base_energy],
                "budget": [energy_budget]
            })

            time_df = pd.DataFrame({
                "time": [opt_time],
                "status": [status.value],
                "objective_value": [self.opt_model.objVal],
                "min_sink_quality": [sink_task_quality_df["output_quality"].min()],
                "avg_sink_quality": [sink_task_quality_df["output_quality"].mean()],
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
