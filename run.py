import subprocess
import time

time = int(time.time())

# Should be modified according to the setup used
SETUP = 0

APPLICATIONS = {
    "EdgeDetection": {
        "type": "REAL",
        "data_path": "./data/graphs/Quality8/EdgeDetection",
        "input_file_names": [
            "TS_edge_detection_2_rep",
            "TS_edge_detection_4_rep",
            "TS_edge_detection_8_rep",
        ],
        "output_path": "./output/SETUP" + str(SETUP) + "/" + str(time) + "/EdgeDetection",
        "deadlines": ["LOOSE", "MODERATE", "TIGHT"],
        "methods": ["ILP", "HQ_HEURISTIC_ILP", "LQ_HEURISTIC_ILP"]
    },
    "LargeDAGs": {
        "type": "RANDOM",
        "data_path": "./data/graphs/Quality4/RandomDAGs/LargeGraphs",
        "output_path": "./output/SETUP" + str(SETUP) + "/" + str(time) + "/RandomDAGs/LargeGraphs/",
        "sizes": ["large"],
        "instances": range(20),
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
        "deadlines": ["LOOSE", "MODERATE", "TIGHT"],
        "methods": ["ILP", "HQ_HEURISTIC_ILP", "LQ_HEURISTIC_ILP"]
    },
    "MediumDAGs": {
        "type": "RANDOM",
        "data_path": "./data/graphs/Quality4/RandomDAGs/MediumGraphs",
        "output_path": "./output/SETUP" + str(SETUP) + "/" + str(time) + "/RandomDAGs/MediumGraphs/",
        "sizes": ["medium"],
        "instances": range(20),
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
        "deadlines": ["LOOSE", "MODERATE", "TIGHT"],
        "methods": ["ILP", "HQ_HEURISTIC_ILP", "LQ_HEURISTIC_ILP"]
    },
    "SmallDAGs": {
        "type": "RANDOM",
        "data_path": "./data/graphs/Quality4/RandomDAGs/SmallGraphs",
        "output_path": "./output/SETUP" + str(SETUP) + "/" + str(time) + "/RandomDAGs/SmallGraphs/",
        "sizes": ["small"],
        "instances": range(20),
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
        "deadlines": ["LOOSE", "MODERATE", "TIGHT"],
        "methods": ["ILP", "HQ_HEURISTIC_ILP", "LQ_HEURISTIC_ILP"]
    },
    "IndependentTaskGraphs": {
        "type": "RANDOM",
        "data_path": "./data/graphs/Quality4/IndependentTaskGraphs",
        "output_path": "./output/SETUP" + str(SETUP) + "/" + str(time) + "/IndependentTaskGraphs",
        "sizes": ["small"],
        "instances": range(20),
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
        "deadlines": ["LOOSE", "MODERATE", "TIGHT"],
        "methods": ["ILP", "HQ_HEURISTIC_ILP", "LQ_HEURISTIC_ILP"]
    },
    "ChainOfTaskGraphs": {
        "type": "RANDOM",
        "data_path": "./data/graphs/Quality4/ChainOfTaskGraphs",
        "output_path": "./output/SETUP" + str(SETUP) + "/" + str(time) + "/ChainOfTaskGraphs",
        "sizes": ["small"],
        "instances": range(20),
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
        "deadlines": ["LOOSE", "MODERATE", "TIGHT"],
        "methods": ["ILP", "HQ_HEURISTIC_ILP", "LQ_HEURISTIC_ILP"]
    },
    "XLargeDAGs": {
        "type": "RANDOM",
        "data_path": "./data/graphs/Quality4/RandomDAGs/XLargeGraphs",
        "output_path": "./output/SETUP" + str(SETUP) + "/" + str(time) + "/RandomDAGs/XLargeGraphs/",
        "sizes": ["xlarge"],
        "instances": range(20),
        "input_file_name_patten": "graph_ts{ID}_{SIZE}_task_sets",
        "deadlines": ["LOOSE", "MODERATE", "TIGHT"],
        "methods": ["ILP", "HQ_HEURISTIC_ILP", "LQ_HEURISTIC_ILP"]
    },
}


def optimization(data_path, app_type, input_file, method, makespan_coeff, output_path, setup):
    input_path = data_path + "/" + input_file + ".graphml"
    try:
        command_template = "python ./src/main.py " + method + " " + app_type + " " + input_path + " " + output_path + " " + makespan_coeff + " " + str(
            setup)
        subprocess.run(command_template, shell=True, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {e}")

    print("Commands executed successfully.")


if __name__ == '__main__':
    for application in APPLICATIONS:
        for deadline in APPLICATIONS[application]["deadlines"]:
            if APPLICATIONS[application]["type"] == "REAL":
                for input_file_name in APPLICATIONS[application]["input_file_names"]:
                    for m in APPLICATIONS[application]["methods"]:
                        output_path = APPLICATIONS[application][
                                          "output_path"] + "/" + deadline + "/" + m + "/" + input_file_name
                        optimization(APPLICATIONS[application]["data_path"], APPLICATIONS[application]["type"],
                                     input_file_name, m, deadline, output_path, SETUP)

            if APPLICATIONS[application]["type"] == "RANDOM":
                for size in APPLICATIONS[application]["sizes"]:
                    for i in APPLICATIONS[application]["instances"]:
                        input_file_name = APPLICATIONS[application]["input_file_name_patten"].format(ID=i, SIZE=size)
                        for m in APPLICATIONS[application]["methods"]:
                            output_path = APPLICATIONS[application][
                                              "output_path"] + "/" + deadline + "/" + m + "/" + input_file_name
                            optimization(APPLICATIONS[application]["data_path"], APPLICATIONS[application]["type"],
                                         input_file_name, m, deadline, output_path, SETUP)
