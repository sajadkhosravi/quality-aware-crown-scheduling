import subprocess

DEADLINES = {
    "Loose": 2,
    "Moderate": 1,
    "Tight": 0.5
}

APPLICATIONS = {
    "EdgeDetection": {
        "data_path": "./data/graphs/EdgeDetection/Rescaling",
        "input_file_names": [
            "TS_edge_detection_4_qualities",
            "TS_edge_detection_4_qualities_2_rep",
            "TS_edge_detection_4_qualities_4_rep",
            "TS_edge_detection_4_qualities_8_rep.graphml"
        ],
        "output_path": "./output"
    }
}

METHODS = ["ILP", "ILP_ILP", "HEURISTIC_ILP"]


def optimization(method, deadline, input_file, data_path, output_path):
    output_dir = output_path + "/" + input_file + "/" + deadline
    input_path = data_path + "/" + input_file + ".graphml"
    try:
        # subprocess.run("mkdir " + output_dir, shell=True, check=True)
        command_template = "python ./src/main.py " + method + " " + input_path + " " + output_dir + " " + str(
            DEADLINES[deadline])
        # Execute the command using subprocess
        subprocess.run(command_template, shell=True, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {e}")

    print("Commands executed successfully.")


if __name__ == '__main__':
    for application in APPLICATIONS:
        for deadline_idx in DEADLINES:
            for input_file_name in APPLICATIONS[application]["input_file_names"]:
                for m in METHODS:
                    optimization(m, deadline_idx, input_file_name, APPLICATIONS[application]["data_path"],
                                 APPLICATIONS[application]["output_path"])
