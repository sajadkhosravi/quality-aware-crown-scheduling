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
    if len(sys.argv) < 7:
        print(
            "Please specify optimizer type, task set type(RANDOM|REAL), task set file (including path), path to output directory, max makespan eff, and setup!")
        sys.exit(1)

    optimizer_type = sys.argv[1]
    task_set_type = sys.argv[2]
    input_filename = sys.argv[3]
    output_path = sys.argv[4]
    makespan_coefficient = sys.argv[5]
    setup = sys.argv[6]

    resolutions = TASK_GRAPH_CONFIG[task_set_type]["qualities"]
    parallel_eff_per_resolution = TASK_GRAPH_CONFIG[task_set_type]["parallel_eff_per_quality"]
    task_graph = TaskGraph(input_filename, resolutions, parallel_eff_per_resolution, task_set_type)
    outputHandler = CSVOutputHandler(output_path)

    for q_min_idx in range(1, len(resolutions) + 1):
        node = Node(RESOURCES_CONFIG[int(setup)])
        if optimizer_type == OPT_TYPE.ILP.value:
            optimizer = ILPOptimizer(node=node,
                                     task_graph=task_graph,
                                     disabled_quality_list=[f for f in range(1, q_min_idx)],
                                     timeout=ILP_CONFIG["OPTIMIZER_TIMEOUT"],
                                     max_makespan_eff=TASK_GRAPH_CONFIG[task_set_type]["makespan_coefficients"][
                                         str(makespan_coefficient)],
                                     setup=int(setup))

        elif optimizer_type == OPT_TYPE.HQ_HEURISTIC_ILP.value or optimizer_type == OPT_TYPE.LQ_HEURISTIC_ILP.value:
            optimizer = HeuristicILPOptimizer(node=node,
                                              task_graph=task_graph,
                                              disabled_quality_list=[f for f in range(1, q_min_idx)],
                                              timeout=ILP_CONFIG["OPTIMIZER_TIMEOUT"],
                                              max_makespan_eff=TASK_GRAPH_CONFIG[task_set_type]["makespan_coefficients"][
                                                  str(makespan_coefficient)],
                                              opt_type=optimizer_type,
                                              setup=int(setup))

        else:
            raise Exception("Optimizer Type is UNKNOWN!")

        opt_res = optimizer.optimize()

        result = optimizer.get_results(opt_res["status"], opt_res["opt_time"])

        file_name_template = optimizer_type + "_QMinIndex_" + str(q_min_idx) + "_"

        outputHandler.write_all(result, file_name_template)

        if optimizer_type == OPT_TYPE.HQ_HEURISTIC_ILP.value or optimizer_type == OPT_TYPE.LQ_HEURISTIC_ILP.value:
            break
