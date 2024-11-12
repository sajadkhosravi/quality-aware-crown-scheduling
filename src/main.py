from data.resources import resources

from src.optimizer.ILPOptimizer import ILPOptimizer
from src.optimizer.ILPILPOptimizer import ILPILPOptimizer
from src.optimizer.lqHeuristicILPOptimizer import LQHeuristicILPOptimizer
from src.optimizer.hqHeuristicILPOptimizer import HQHeuristicILPOptimizer
from src.modules.taskGraphHandler import TaskGraphHandler
from src.modules.csvOutputHandler import CSVOutputHandler
from src.modules.optimizerType import Type as OPT_TYPE

import sys
import pandas as pd

if __name__ == '__main__':
    if len(sys.argv) < 6:
        print(
            "Please specify optimizer type, task set file (including path), path to output directory and max makespan eff!")
        sys.exit(1)

    optimizer_type = sys.argv[1]
    input_filename = sys.argv[2]
    output_path = sys.argv[3]
    available_quality = sys.argv[4]
    max_makespan_eff = float(sys.argv[5])

    resolutions = resources["resolutions"][:int(available_quality)]
    task_graph_handler = TaskGraphHandler(input_filename, resolutions)
    outputHandler = CSVOutputHandler(output_path)

    num_energy_budgets = 5
    for q_min_idx in [1]:  # range(1, len(resources["resolutions"]) + 1):
        for budget_idx in range(1, num_energy_budgets + 1):
            if optimizer_type == OPT_TYPE.ILP.value:
                optimizer = ILPOptimizer(resources=resources, task_graph_handler=task_graph_handler,
                                         disabled_quality_list=[f for f in range(1, q_min_idx)],
                                         max_makespan_eff=max_makespan_eff)

            elif optimizer_type == OPT_TYPE.ILP_ILP.value:
                optimizer = ILPILPOptimizer(resources=resources, task_graph_handler=task_graph_handler,
                                            disabled_quality_list=[f for f in range(1, q_min_idx)],
                                            max_makespan_eff=max_makespan_eff)

            elif optimizer_type == OPT_TYPE.LQ_HEURISTIC_ILP.value:
                optimizer = LQHeuristicILPOptimizer(resources=resources, task_graph_handler=task_graph_handler,
                                                  disabled_quality_list=[f for f in range(1, q_min_idx)],
                                                  max_makespan_eff=max_makespan_eff)

            elif optimizer_type == OPT_TYPE.HQ_HEURISTIC_ILP.value:
                optimizer = HQHeuristicILPOptimizer(resources=resources, task_graph_handler=task_graph_handler,
                                                  disabled_quality_list=[f for f in range(1, q_min_idx)],
                                                  max_makespan_eff=max_makespan_eff)

            else:
                raise Exception("Optimizer Type is UNKNOWN!")

            min_base_power = optimizer.get_base_power()/resources["cores"]

            max_computation_power = max(value[-1] for value in resources["powers"].values()) * resources["cores"]

            # min_computation_power = min(value[0] for value in resources["powers"].values()) * resources["cores"]
            min_computation_power = min(value[0] for value in resources["powers"].values())


            max_power = optimizer.get_base_power() + max_computation_power
            min_power = min_base_power + min_computation_power
            # min_power = optimizer.get_base_power() + min_computation_power

            total_power_budget = min_power + (((max_power - min_power)/(2**num_energy_budgets)) * (2**budget_idx))

            energy_budget = total_power_budget * optimizer.get_max_makespan(
                optimizer.task_graph_handler.total_workload) * optimizer.max_makespan_eff

            opt_res = optimizer.optimize(energy_budget, max_power, r=1)

            result = optimizer.get_results(opt_res["status"])

            opt_res["energy_budget"] = energy_budget
            if len(result['sink_task_quality']) > 0:
                opt_res["min_quality"] = result['sink_task_quality']['output_quality'].min()
            else:
                opt_res["min_quality"] = 0
            opt_res_df = pd.DataFrame([opt_res], columns=["status", "opt_time", "energy_budget", "min_quality"])

            file_name_template = optimizer_type + "_QMinIndex_" + str(q_min_idx) + "_EBL_" + str(budget_idx) + "_"

            outputHandler.write(result["energy"], file_name_template + "energy.csv")
            outputHandler.write(result["time"], file_name_template + "time.csv")
            outputHandler.write(result["mapping"], file_name_template + "mapping.csv")
            outputHandler.write(result["core_status"], file_name_template + "core_status.csv")
            outputHandler.write(result["sink_task_quality"], file_name_template + "sink_task_quality.csv")
            outputHandler.write(opt_res_df, file_name_template + "optimization.csv")
            if optimizer_type == OPT_TYPE.HQ_HEURISTIC_ILP.value or optimizer_type == OPT_TYPE.LQ_HEURISTIC_ILP.value:
                break
