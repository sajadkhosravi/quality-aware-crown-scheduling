import subprocess
import os

DEADLINES = {
    "Loose": 2,
    "Moderate": 1,
    "Tight": 0.5
}

APPLICATIONS = {
    "EdgeDetection": {
        "type": "REAL",
        "data_path": "./data/graphs/Quality4/EdgeDetection",
        "input_file_names": [
            "TS_edge_detection_4_qualities_1_rep",
            "TS_edge_detection_4_qualities_2_rep",
            "TS_edge_detection_4_qualities_4_rep",
            "TS_edge_detection_4_qualities_8_rep"
        ],
        "output_path": "./output/Quality4/EdgeDetection",
        "num_qualities": 4,
        "deadlines": ["Loose", "Moderate", "Tight"]
    },
    # "ChainOfTaskGraphs_10Q": {
    #     "type": "RANDOM",
    #     "data_path": "./data/graphs/Quality10/ChainOfTaskGraphs",
    #     "sizes": ["medium"],
    #     "instances": 50,
    #     "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
    #     "output_path": "./output/Quality10/ChainOfTaskGraphs",
    #     "num_qualities": 10
    # },
    "ChainOfTaskGraphs_4Q": {
        "type": "RANDOM",
        "data_path": "./data/graphs/Quality4/ChainOfTaskGraphs",
        "sizes": ["medium"],
        "instances": range(10),
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
        "output_path": "./output/Quality4/ChainOfTaskGraphs",
        "num_qualities": 4,
        "deadlines": ["Loose", "Moderate", "Tight"]
    },
    # "IndependentTaskGraphs_10Q": {
    #     "type": "RANDOM",
    #     "data_path": "./data/graphs/Quality10/IndependentTaskGraphs",
    #     "sizes": ["medium"],
    #     "instances": 50,
    #     "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
    #     "output_path": "./output/Quality10/IndependentTaskGraphs",
    #     "num_qualities": 10
    # },
    "IndependentTaskGraphs_4Q": {
        "type": "RANDOM",
        "data_path": "./data/graphs/Quality4/IndependentTaskGraphs",
        "sizes": ["medium"],
        "instances": range(10),
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
        "output_path": "./output/Quality4/IndependentTaskGraphs",
        "num_qualities": 4,
        "deadlines": ["Loose", "Moderate", "Tight"]
    },
    # "RANDOM_DAG_LARGE_10Q": {
    #     "type": "RANDOM",
    #     "data_path": "./data/graphs/Quality10/RandomDAGs/LargeGraphs",
    #     "sizes": ["large"],
    #     "instances": 50,
    #     "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
    #     "output_path": "./output/Quality10/RandomDAGs/LargeGraphs",
    #     "num_qualities": 10
    # },
    "RANDOM_DAG_LARGE_4Q": {
        "type": "RANDOM",
        "data_path": "./data/graphs/Quality4/RandomDAGs/LargeGraphs",
        "sizes": ["large"],
        "instances": range(10),
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
        "output_path": "./output/Quality4/RandomDAGs/LargeGraphs",
        "num_qualities": 4,
        "deadlines": ["Loose", "Moderate", "Tight"]
    },
    # "RANDOM_DAG_MEDIUM_10Q": {
    #     "type": "RANDOM",
    #     "data_path": "./data/graphs/Quality10/RandomDAGs/MediumGraphs",
    #     "sizes": ["medium"],
    #     "instances": 50,
    #     "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
    #     "output_path": "./output/Quality10/RandomDAGs/MediumGraphs",
    #     "num_qualities": 10
    # },
    "RANDOM_DAG_MEDIUM_4Q": {
        "type": "RANDOM",
        "data_path": "./data/graphs/Quality4/RandomDAGs/MediumGraphs",
        "sizes": ["medium"],
        "instances": range(10),
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
        "output_path": "./output/Quality4/RandomDAGs/MediumGraphs",
        "num_qualities": 4,
        "deadlines": ["Loose", "Moderate", "Tight"]
    },
    # "RANDOM_DAG_SMALL_10Q": {
    #     "type": "RANDOM",
    #     "data_path": "./data/graphs/Quality10/RandomDAGs/SmallGraphs",
    #     "sizes": ["small"],
    #     "instances": 50,
    #     "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
    #     "output_path": "./output/Quality10/RandomDAGs/SmallGraphs",
    #     "num_qualities": 10
    # },
    "RANDOM_DAG_SMALL_4Q": {
        "type": "RANDOM",
        "data_path": "./data/graphs/Quality4/RandomDAGs/SmallGraphs",
        "sizes": ["small"],
        "instances": range(10),
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
        "output_path": "./output/Quality4/RandomDAGs/SmallGraphs",
        "num_qualities": 4,
        "deadlines": ["Loose", "Moderate", "Tight"]
    }
}

METHODS = ["ILP", "ILP_ILP", "LQ_HEURISTIC_ILP", "HQ_HEURISTIC_ILP"]

def optimization(method, deadline, input_file, data_path, output_path, num_qualities):
    output_dir = output_path + "/" + input_file + "/" + deadline + "/" + method
    try:
        os.makedirs(output_dir)
    except:
        pass

    input_path = data_path + "/" + input_file + ".graphml"
    try:
        command_template = "python ./src/main.py " + method + " " + input_path + " " + output_dir + " " + str(
            num_qualities) + " " + str(DEADLINES[deadline])
        subprocess.run(command_template, shell=True, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {e}")

    print("Commands executed successfully.")

if __name__ == '__main__':
    for application in APPLICATIONS:
        for deadline_idx in APPLICATIONS[application]["deadlines"]:
            if APPLICATIONS[application]["type"] == "REAL":
                for input_file_name in APPLICATIONS[application]["input_file_names"]:
                    for m in METHODS:
                        optimization(m, deadline_idx, input_file_name, APPLICATIONS[application]["data_path"],
                                     APPLICATIONS[application]["output_path"],
                                     APPLICATIONS[application]["num_qualities"])

            if APPLICATIONS[application]["type"] == "RANDOM":
                for size in APPLICATIONS[application]["sizes"]:
                    for i in APPLICATIONS[application]["instances"]:
                        input_file_name = APPLICATIONS[application]["input_file_name_patten"].format(ID=i, SIZE=size)
                        for m in METHODS:
                            optimization(m, deadline_idx, input_file_name, APPLICATIONS[application]["data_path"],
                                         APPLICATIONS[application]["output_path"],
                                         APPLICATIONS[application]["num_qualities"])
