import pandas as pd

from src.modules.resources.node import Node
from src.modules.task_graph.task_graph import TaskGraph
from data.config import RESOURCES_CONFIG, TASK_GRAPH_CONFIG

APPLICATIONS = {
    "EdgeDetection": {
        "type": "REAL",
        "data_path": "../data/graphs/Quality8/EdgeDetection",
        "input_file_names": [
            "TS_edge_detection_2_rep",
            "TS_edge_detection_4_rep",
            "TS_edge_detection_8_rep",
        ],
    },
    "LargeGraphs": {
        "type": "RANDOM",
        "data_path": "../data/graphs/Quality4/RandomDAGs/LargeGraphs",
        "sizes": ["large"],
        "instances": [0, 1, 2, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16],
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
    },
    "MediumGraphs": {
        "type": "RANDOM",
        "data_path": "../data/graphs/Quality4/RandomDAGs/MediumGraphs",
        "sizes": ["medium"],
        "instances": [0, 3, 4, 6, 7, 8, 10, 11, 12, 13, 15, 16, 17, 18, 19],
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
    },
    "SmallGraphs": {
        "type": "RANDOM",
        "data_path": "../data/graphs/Quality4/RandomDAGs/SmallGraphs",
        "sizes": ["small"],
        "instances": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14],
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
    },
    "IndependentTaskGraphs": {
        "type": "RANDOM",
        "data_path": "../data/graphs/Quality4/IndependentTaskGraphs",
        "sizes": ["small"],
        "instances": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14],
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
    },
    "ChainOfTaskGraphs": {
        "type": "RANDOM",
        "data_path": "../data/graphs/Quality4/ChainOfTaskGraphs",
        "sizes": ["small"],
        "instances": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14],
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
    },
    "XLargeGraphs": {
        "type": "RANDOM",
        "data_path": "../data/graphs/Quality4/RandomDAGs/XLargeGraphs",
        "sizes": ["xlarge"],
        "instances": [0, 1, 3, 4, 5, 6, 9, 10, 12, 13, 15, 16, 17, 18, 19],
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
    },
}

if __name__ == "__main__":

    for application in APPLICATIONS:
        task_set_type = APPLICATIONS[application]["type"]
        resolutions = TASK_GRAPH_CONFIG[task_set_type]["qualities"]
        parallel_eff_per_resolution = TASK_GRAPH_CONFIG[task_set_type]["parallel_eff_per_quality"]
        node = Node(RESOURCES_CONFIG[0])
        max_makespan_df = pd.DataFrame(columns=["instance", "makespan"])
        if APPLICATIONS[application]["type"] == "REAL":
            for input_file_name in APPLICATIONS[application]["input_file_names"]:
                input_path = APPLICATIONS[application]["data_path"] + "/" + input_file_name + ".graphml"
                task_graph = TaskGraph(input_path, resolutions, parallel_eff_per_resolution, task_set_type)
                max_makespan = node.get_max_makespan(task_graph.total_workload)

                max_makespan_df.loc[len(max_makespan_df)] = {
                    "instance": input_file_name,
                    "makespan": max_makespan
                }
        else:
            for size in APPLICATIONS[application]["sizes"]:
                for i in APPLICATIONS[application]["instances"]:
                    input_file_name = APPLICATIONS[application]["input_file_name_patten"].format(ID=i, SIZE=size)
                    input_path = APPLICATIONS[application]["data_path"] + "/" + input_file_name + ".graphml"
                    task_graph = TaskGraph(input_path, resolutions, parallel_eff_per_resolution, task_set_type)
                    max_makespan = node.get_max_makespan(task_graph.total_workload)

                    max_makespan_df.loc[len(max_makespan_df)] = {
                        "instance": i,
                        "makespan": max_makespan
                    }

        max_makespan_df.to_csv("./output/" + application + "_makespan.csv")
