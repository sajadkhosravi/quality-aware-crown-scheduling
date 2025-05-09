from data.config import RESOURCES_CONFIG, ILP_CONFIG, TASK_GRAPH_CONFIG

from src.optimizer.ilp_optimizer import ILPOptimizer
from src.optimizer.heuristic_ilp_optimizer import HeuristicILPOptimizer
from src.modules.task_graph.task_graph import TaskGraph
from src.modules.output_handler.csv_output_handler import CSVOutputHandler
from src.modules.optimizer.optimizer_type import Type as OPT_TYPE
from src.modules.resources.node import Node

import argparse



def argument_parser():

    optimizer_type_choices = [t.value for t in OPT_TYPE]
    parser = argparse.ArgumentParser(description="Run the optimizer with the specified configuration.")
    parser.add_argument("optimizer_type", choices=optimizer_type_choices, type=str, help="Type of optimizer to use.")
    parser.add_argument("task_set_type", choices=["RANDOM", "REAL"], help="Type of task set.")
    parser.add_argument("input_file_path", type=str, help="Path to the task set file.")
    parser.add_argument("output_path", type=str, help="Path to the output directory.")
    parser.add_argument("deadline_str", type=str, choices=["TIGHT", "MODERATE", "LOOSE"], help="Deadline.")
    parser.add_argument("setup", type=int, help="Setup configuration.")

    return parser.parse_args()


if __name__ == '__main__':
    args = argument_parser()

    resolutions = TASK_GRAPH_CONFIG[args.task_set_type]["qualities"]
    parallel_eff_per_resolution = TASK_GRAPH_CONFIG[args.task_set_type]["parallel_eff_per_quality"]
    task_graph = TaskGraph(args.input_file_path, resolutions, parallel_eff_per_resolution, args.task_set_type)
    outputHandler = CSVOutputHandler(args.output_path)

    for q_min_idx in range(1, len(resolutions) + 1):
        node = Node(RESOURCES_CONFIG[args.setup])
        if args.optimizer_type == OPT_TYPE.ILP.value:
            optimizer = ILPOptimizer(node=node,
                                     task_graph=task_graph,
                                     disabled_quality_list=[f for f in range(1, q_min_idx)],
                                     timeout=ILP_CONFIG["OPTIMIZER_TIMEOUT"],
                                     max_makespan_eff=TASK_GRAPH_CONFIG[args.task_set_type]["makespan_coefficients"][
                                         str(args.deadline_str)],
                                     setup=args.setup)

        elif args.optimizer_type == OPT_TYPE.HQ_HEURISTIC_ILP.value or args.optimizer_type == OPT_TYPE.LQ_HEURISTIC_ILP.value:
            optimizer = HeuristicILPOptimizer(node=node,
                                              task_graph=task_graph,
                                              disabled_quality_list=[f for f in range(1, q_min_idx)],
                                              timeout=ILP_CONFIG["OPTIMIZER_TIMEOUT"],
                                              max_makespan_eff=TASK_GRAPH_CONFIG[args.task_set_type]["makespan_coefficients"][
                                                  str(args.deadline_str)],
                                              opt_type=args.optimizer_type,
                                              setup=args.setup)

        else:
            raise Exception("Optimizer Type is UNKNOWN!")

        opt_res = optimizer.optimize()

        result = optimizer.get_results(opt_res["status"], opt_res["opt_time"])

        file_name_template = args.optimizer_type + "_QMinIndex_" + str(q_min_idx) + "_"

        outputHandler.write_all(result, file_name_template)

        if args.optimizer_type == OPT_TYPE.HQ_HEURISTIC_ILP.value or args.optimizer_type == OPT_TYPE.LQ_HEURISTIC_ILP.value:
            break
