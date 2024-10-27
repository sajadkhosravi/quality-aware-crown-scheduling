import pandas as pd

from data.test.resources import resources

from src.optimizer.ILP.ILPOptimizer import ILPOptimizer
from src.modules.taskGraphHandler import TaskGraphHandler
from src.modules.csvOutputHandler import CSVOutputHandler

import sys

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Please specify task set file (including path) and path to output directory!")
        sys.exit(1)

    input_filename = sys.argv[1]
    output_path = sys.argv[2]

    task_graph_handler = TaskGraphHandler(input_filename, resources["qualities"])
    optimizer = ILPOptimizer(resources=resources, task_graph_handler=task_graph_handler,
                             max_makespan_eff=1)
    res = optimizer.optimize()

    res_df = pd.DataFrame([res], columns=["status", "opt_time"])

    result = optimizer.get_results(res["status"])

    outputHandler = CSVOutputHandler(output_path)

    outputHandler.write(result["energy"], "energy.csv")
    outputHandler.write(result["time"], "time.csv")
    outputHandler.write(result["mapping"], "mapping.csv")
    outputHandler.write(result["core_status"], "core_status.csv")
    outputHandler.write(res_df, "optimization.csv")
