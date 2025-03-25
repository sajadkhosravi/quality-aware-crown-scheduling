import pandas as pd
import os

quality_per_resolution = ["L", "H"]
resolutions = ["100x75", "200x150", "400x300", "800x600"]

special1 = ["VSOBELLOWQ", "HSOBELLOWQ"]
special2 = ["WRITEIMG"]
special3 = ["READIMG"]
has_flow_function = ["COMBINEIMGS"]

if __name__ == "__main__":
    measurements = pd.read_csv("./data/workloads/measured_workloads.csv")

    columns = ["qin"]
    for r in resolutions:
        for q in quality_per_resolution:
            columns.append(r + "_" + q)

    for row in range(len(measurements)):
        data = pd.DataFrame(columns=columns)

        for r_idx in range(len(resolutions)):
            for quality in quality_per_resolution:
                workload = {
                    "qin": resolutions[r_idx] + "_" + quality,
                }

                if measurements.iloc[row]["task"] in special1:
                    if quality == "H":
                        for rprime in range(r_idx):
                            rescaling = measurements[measurements["task"] == "RESCALE"].iloc[0][resolutions[r_idx]]
                            workload[resolutions[rprime] + "_L"] = round(
                                measurements.iloc[row][resolutions[rprime]] + rescaling, 3)
                            workload[resolutions[rprime] + "_H"] = -1.0
                        workload[resolutions[r_idx] + "_L"] = round(measurements.iloc[row][resolutions[r_idx]], 3)
                        workload[resolutions[r_idx] + "_H"] = -1.0
                        for rprime in range(r_idx + 1, len(resolutions)):
                            workload[resolutions[rprime] + "_L"] = -1.0
                            workload[resolutions[rprime] + "_H"] = -1.0
                    else:
                        for rprime in range(len(resolutions)):
                            for q in quality_per_resolution:
                                workload[resolutions[rprime] + "_" + q] = -1.0

                elif measurements.iloc[row]["task"] in special2:
                    for rprime in range(len(resolutions)):
                        for q in quality_per_resolution:
                            workload[resolutions[rprime] + "_" + q] = -1.0
                    workload[resolutions[r_idx] + "_" + quality] = round(measurements.iloc[row][resolutions[r_idx]], 3)

                elif measurements.iloc[row]["task"] in special3:
                    if r_idx != len(resolutions) - 1 or quality == "L":
                        for rprime in range(len(resolutions)):
                            for q in quality_per_resolution:
                                workload[resolutions[rprime] + "_" + q] = -1.0

                    else:
                        rescaling = measurements[measurements["task"] == "RESCALE"].iloc[0][resolutions[r_idx]]
                        for rprime in range(len(resolutions) - 1):
                            workload[resolutions[rprime] + "_H"] = round(measurements.iloc[row][resolutions[r_idx]] + rescaling, 3)
                            workload[resolutions[rprime] + "_L"] = -1.0
                        workload[resolutions[r_idx] + "_H"] = round(measurements.iloc[row][resolutions[r_idx]], 3)
                        workload[resolutions[r_idx] + "_L"] = -1.0

                elif measurements.iloc[row]["task"] in has_flow_function:
                    for q in quality_per_resolution:
                        for rprime in range(r_idx):
                            rescaling = measurements[measurements["task"] == "RESCALE"].iloc[0][resolutions[r_idx]]
                            if q == quality:
                                workload[resolutions[rprime] + "_" + quality] = round(
                                    measurements.iloc[row][resolutions[rprime]] + rescaling, 3)
                            else:
                                workload[resolutions[rprime] + "_" + q] = -1.0

                        if q == quality:
                            workload[resolutions[r_idx] + "_" + q] = round(measurements.iloc[row][resolutions[r_idx]],
                                                                           3)
                        else:
                            workload[resolutions[r_idx] + "_" + q] = -1.0

                        for rprime in range(r_idx + 1, len(resolutions)):
                            workload[resolutions[rprime] + "_" + q] = -1.0

                else:
                    if quality == "H":
                        for rprime in range(r_idx):
                            rescaling = measurements[measurements["task"] == "RESCALE"].iloc[0][resolutions[r_idx]]
                            workload[resolutions[rprime] + "_H"] = round(
                                measurements.iloc[row][resolutions[rprime]] + rescaling, 3)
                            workload[resolutions[rprime] + "_L"] = -1.0
                        workload[resolutions[r_idx] + "_H"] = round(measurements.iloc[row][resolutions[r_idx]], 3)
                        workload[resolutions[r_idx] + "_L"] = -1.0
                        for rprime in range(r_idx + 1, len(resolutions)):
                            workload[resolutions[rprime] + "_H"] = -1.0
                            workload[resolutions[rprime] + "_L"] = -1.0
                    else:
                        for rprime in range(len(resolutions)):
                            for q in quality_per_resolution:
                                workload[resolutions[rprime] + "_" + q] = -1.0

                data.loc[len(data)] = workload

        version = 1
        task_name = measurements.iloc[row]["task"]
        if measurements.iloc[row]["task"] in special1:
            version = 2
            task_name = task_name.replace("LOWQ", "")

        output_path = "./output/workloads/"
        if not os.path.exists(output_path):
            os.makedirs(output_path)
        data.to_csv(output_path + "workload_" + task_name + "_v" + str(version) + ".csv", index=False)
