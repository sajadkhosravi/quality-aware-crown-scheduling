from data.config import RESOURCES_CONFIG, ILP_CONFIG, TASK_GRAPH_CONFIG

from src.optimizer.ilp_optimizer import ILPOptimizer
from src.optimizer.heuristic_ilp_optimizer import HeuristicILPOptimizer
from src.modules.task_graph.task_graph import TaskGraph
from src.modules.output_handler.csv_output_handler import CSVOutputHandler
from src.modules.optimizer.optimizer_type import Type as OPT_TYPE
from src.modules.resources.node import Node

import sys
import os

if __name__ == '__main__':
    if len(sys.argv) < 5:
        print(
            "Please specify optimizer type, task set file (including path), path to output directory and max makespan eff!")
        sys.exit(1)

    optimizer_type = sys.argv[1]
    input_filename = sys.argv[2]
    output_path = sys.argv[3]
    makespan_coefficient = sys.argv[4]

    resolutions = TASK_GRAPH_CONFIG["qualities"]
    parallel_eff_per_resolution = TASK_GRAPH_CONFIG["parallel_eff_per_quality"]
    task_graph = TaskGraph(input_filename, resolutions, parallel_eff_per_resolution)
    outputHandler = CSVOutputHandler(output_path)

    num_energy_budgets = 5
    # for q_min_idx in range(1, len(resolutions) + 1):
    for q_min_idx in range(1, 2):
        for budget_idx in range(1, num_energy_budgets + 1):
            node = Node(RESOURCES_CONFIG)
            if optimizer_type == OPT_TYPE.ILP.value:
                optimizer = ILPOptimizer(node=node,
                                         task_graph=task_graph,
                                         disabled_quality_list=[f for f in range(1, q_min_idx)],
                                         timeout=ILP_CONFIG["OPTIMIZER_TIMEOUT"],
                                         max_makespan_eff=TASK_GRAPH_CONFIG["makespan_coefficients"][
                                             str(makespan_coefficient)])

            elif optimizer_type == OPT_TYPE.HQ_HEURISTIC_ILP.value or optimizer_type == OPT_TYPE.LQ_HEURISTIC_ILP.value:
                optimizer = HeuristicILPOptimizer(node=node,
                                                  task_graph=task_graph,
                                                  disabled_quality_list=[f for f in range(1, q_min_idx)],
                                                  timeout=ILP_CONFIG["OPTIMIZER_TIMEOUT"],
                                                  max_makespan_eff=TASK_GRAPH_CONFIG["makespan_coefficients"][
                                                      str(makespan_coefficient)],
                                                  opt_type=optimizer_type)

            else:
                raise Exception("Optimizer Type is UNKNOWN!")

            max_computation_power = max(value[-1] for value in node.powers.values()) * node.cores
            max_power = node.get_base_power() + max_computation_power

            min_computation_power = min(value[0] for value in node.powers.values())
            min_base_power = node.get_base_power() / node.cores
            min_power = min_base_power + min_computation_power

            energy_budget_offset = (max_power - min_power) / (2 ** num_energy_budgets)
            total_power_budget = min_power + (energy_budget_offset * (2 ** budget_idx))

            energy_budget = total_power_budget * node.get_max_makespan(task_graph.total_workload) * \
                            TASK_GRAPH_CONFIG["makespan_coefficients"][str(makespan_coefficient)]

            opt_res = optimizer.optimize(energy_budget, max_power, r=1)

            result = optimizer.get_results(opt_res["status"], opt_res["opt_time"], energy_budget)

            file_name_template = optimizer_type + "_QMinIndex_" + str(q_min_idx) + "_EBL_" + str(budget_idx) + "_"

            outputHandler.write_all(result, file_name_template)

            if optimizer_type == OPT_TYPE.HQ_HEURISTIC_ILP.value or optimizer_type == OPT_TYPE.LQ_HEURISTIC_ILP.value:
                break
