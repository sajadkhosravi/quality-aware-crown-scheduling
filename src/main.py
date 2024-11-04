from data.resources import resources

from src.optimizer.ILPOptimizer import ILPOptimizer
from src.optimizer.ILPILPOptimizer import ILPILPOptimizer
from src.optimizer.heuristicILPOptimizer import HeuristicILPOptimizer
from src.modules.taskGraphHandler import TaskGraphHandler
from src.modules.csvOutputHandler import CSVOutputHandler
from src.modules.optimizerType import Type as OPT_TYPE

import sys
import pandas as pd

if __name__ == '__main__':
    if len(sys.argv) < 5:
        print(
            "Please specify optimizer type, task set file (including path), path to output directory and max makespan eff!")
        sys.exit(1)

    optimizer_type = sys.argv[1]
    input_filename = sys.argv[2]
    output_path = sys.argv[3]
    max_makespan_eff = float(sys.argv[4])

    task_graph_handler = TaskGraphHandler(input_filename, resources["resolutions"])
    outputHandler = CSVOutputHandler(output_path)

    for q_min_idx in range(1, len(resources["resolutions"]) + 1):

        if optimizer_type == OPT_TYPE.ILP.value:
            optimizer = ILPOptimizer(resources=resources, task_graph_handler=task_graph_handler,
                                     disabled_quality_list=[f for f in range(1, q_min_idx)],
                                     max_makespan_eff=max_makespan_eff)

        elif optimizer_type == OPT_TYPE.ILP_ILP.value:
            optimizer = ILPILPOptimizer(resources=resources, task_graph_handler=task_graph_handler,
                                        disabled_quality_list=[f for f in range(1, q_min_idx)],
                                        max_makespan_eff=max_makespan_eff)

        elif optimizer_type == OPT_TYPE.HEURISTIC_ILP.value:
            optimizer = HeuristicILPOptimizer(resources=resources, task_graph_handler=task_graph_handler,
                                              disabled_quality_list=[f for f in range(1, q_min_idx)],
                                              max_makespan_eff=max_makespan_eff)

        else:
            raise Exception("Optimizer Type is UNKNOWN!")

        opt_res = optimizer.optimize()
        opt_res_df = pd.DataFrame([opt_res], columns=["status", "opt_time"])
        result = optimizer.get_results(opt_res["status"])

        file_name_template = optimizer_type + "_QMinIndex_" + str(q_min_idx) + "_"

        outputHandler.write(result["energy"], file_name_template + "energy.csv")
        outputHandler.write(result["time"], file_name_template + "time.csv")
        outputHandler.write(result["mapping"], file_name_template + "mapping.csv")
        outputHandler.write(result["core_status"], file_name_template + "core_status.csv")
        outputHandler.write(opt_res_df, file_name_template + "optimization.csv")

