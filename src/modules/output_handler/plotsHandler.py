from src.modules.optimizer.optimizer_status import Status as OPT_STATUS

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import os


class PlotsHandler:
    def __init__(self, output_path):
        self.output_path = output_path
        # self.num_input_data = num_input_data
        # self.colors = colors

    def draw(self, data, x_labels, y_label, legend_labels, output_file_name):
        num_x_data = len(data)
        num_y_values = len(data[0])

        max_value = np.max(data)
        input_data_x_values = np.arange(0, num_x_data)

        plt.figure(figsize=(10, 6))

        bar_width = 0.2
        bar_offsets = np.linspace(-bar_width * (num_y_values - 1) / 2, bar_width * (num_y_values - 1) / 2, num_y_values)

        for i in range(num_y_values):
            bars = plt.bar(input_data_x_values + bar_offsets[i], [row[i] for row in data], width=bar_width,
                           align='center', alpha=0.7, color=self.colors[i], label=legend_labels[i])

            for bar, value in zip(bars, [row[i] for row in data]):
                plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), " " + str(round(value, 2)),
                         ha='center', va='bottom', fontsize=28, rotation=90)

        plt.xticks(range(num_x_data), x_labels, fontsize=30)
        plt.ylabel(y_label, fontsize=30)
        plt.yticks(fontsize=28)
        plt.ylim(0, max_value * 1.5)
        # plt.legend(fontsize=20, loc='center left', bbox_to_anchor=(1, 0.5), ncol=1)

        plt.savefig(output_file_name, format="png", bbox_inches='tight')
        plt.close()

    def draw_line_chart(self, data, x_label, y_label, output_file_name):
        plt.figure(figsize=(8, 6))

        for values, method_name in zip(data["values"], data["y_labels"]):
            plt.plot(data["x_labels"], values, label=method_name, marker='o')

        # Labeling and styling
        plt.xlabel(x_label)
        plt.ylabel(y_label)
        plt.title("TITLE")
        plt.xticks(data["x_labels"])
        plt.legend()  # Show legend to identify methods
        plt.grid(True)
        # plt.show()
        plt.savefig(output_file_name, format="png", bbox_inches='tight')
        plt.close()

    # def pareto_optimization_chart(self, data, min_quality_indexes):
    #     deadlines = data.keys()
    #     deadlines = list(deadlines)
    #
    #     for deadline in deadlines:
    #         methods = data[deadline].keys()
    #         methods = list(methods)
    #
    #         chart_data = {
    #             "x_labels": min_quality_indexes,
    #             "y_labels": methods,
    #             "values": [[] for _ in range(len(min_quality_indexes))]
    #         }
    #
    #         for methods_idx in range(len(methods)):
    #             for q_idx in range(len(min_quality_indexes)):
    #                 chart_data["values"][methods_idx].append(data[deadline][methods[methods_idx]][q_idx])
    #
    #         self.draw_line_chart(chart_data, "Min Quality", "Energy",
    #                              self.output_path + "Energy_Quality_" + deadline + "_Deadline.png")

    def pareto_optimization_chart(self, x_data, y_data, x_label, y_label, x_range, y_range, x_lim, y_lim,
                                  highlight_points, file_name):
        plt.figure(figsize=(15, 6))
        plt.plot(x_data, y_data, marker='o', linestyle='-', color='b', label='ILP')
        plt.xlabel(x_label, fontsize=30)
        plt.ylabel(y_label, fontsize=30)
        plt.xticks(x_range, fontsize=28, rotation=90)
        plt.yticks(y_range, fontsize=28)
        plt.xlim(0, x_lim)
        plt.ylim(0, y_lim)
        # Use plt.scatter to highlight specific points
        if len(highlight_points) > 0:
            x_highlight, y_highlight = zip(*highlight_points)
            plt.scatter(x_highlight, y_highlight, color='none', edgecolor='red', s=200, linewidth=2)

        # plt.title(title)
        # plt.legend()
        plt.grid(True)
        # plt.show()
        plt.savefig(self.output_path + file_name, format="png",
                    bbox_inches='tight')
        plt.close()

    def bar_plot(self, data, x_labels, y_label, legend_labels, colors, output_file_name):
        num_deadlines = len(data)
        num_values = len(data[0])

        max_value = np.max(data)
        deadlines = np.arange(0, num_deadlines)

        plt.figure(figsize=(10, 6))

        bar_width = 0.2
        bar_offsets = np.linspace(-bar_width * (num_values - 1) / 2, bar_width * (num_values - 1) / 2, num_values)

        for i in range(num_values):
            bars = plt.bar(deadlines + bar_offsets[i], [row[i] for row in data], width=bar_width, align='center',
                           alpha=0.7, color=colors[i], label=legend_labels[i])

            for bar, value in zip(bars, [row[i] for row in data]):
                plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), " " + str(round(value, 2)),
                         ha='center', va='bottom', fontsize=28, rotation=90)

        plt.xticks(range(num_deadlines), x_labels, fontsize=30)
        plt.ylabel(y_label, fontsize=30)
        plt.yticks(fontsize=28)
        plt.ylim(0, max_value * 1.5)
        plt.legend(fontsize=20, loc='center left', bbox_to_anchor=(1, 0.5), ncol=1)

        plt.savefig(self.output_path + output_file_name, format="png", bbox_inches='tight')
        plt.close()


METHODS = ["HQ_HEURISTIC_ILP", "LQ_HEURISTIC_ILP", "ILP"]
# METHODS = ["ILP"]
DEADLINES = ["TIGHT", "MODERATE", "LOOSE"]
# DEADLINES = ["Moderate"]
QUALITY_LIST = [1, 2, 3, 4]
# OUTPUT_PATH = "../../output/TS_edge_detection_4_qualities_4_rep"
# OUTPUT_PATH = "../../output/202411130930/EdgeDetection/TS_edge_detection_4_qualities_1_rep"
OUTPUT_PATH = "../../output/1738010814/EdgeDetection/TS_edge_detection_4_qualities_4_rep"
# OUTPUT_PATH_PAT = "../../output/New Data/ChainOfTasks/graph_ts{ID}_medium_task_sets"
# OUTPUT_PATH_PAT = "../../output/New Data/IndependentTasks/graph_ts{ID}_medium_task_sets"
# OUTPUT_PATH_PAT = "../../output/New Data/MediumGraphs/graph_ts{ID}_medium_task_sets"
# OUTPUT_PATH_PAT = "../../output/New Data/SmallGraphs/graph_ts{ID}_small_task_sets"
# OUTPUT_PATH = "../../output/202411121115_AACS_Q4_edge_detection_output/EdgeDetection/TS_edge_detection_4_qualities_8_rep"
EB_levels = {
    "ILP": [i for i in range(1, 6)],
    "HQ_HEURISTIC_ILP": [1],
    "LQ_HEURISTIC_ILP": [1],
}

if __name__ == '__main__':

    try:
        os.makedirs(OUTPUT_PATH + "/charts/")
    except:
        pass
    plotHandler = PlotsHandler(OUTPUT_PATH + "/charts/")
    for i in range(1,2):
        for deadline in DEADLINES:
            energy_values = []
            quality_values = []
            energy_budget_values = []
            for budget_idx in EB_levels["ILP"]:
                opt_df = pd.read_csv(
                    OUTPUT_PATH + "/" + deadline + "/ILP/ILP_QMinIndex_" + str(i) + "_EBL_" + str(budget_idx) + "_optimization.csv")

                energy_budget = float(opt_df.iloc[0]["energy_budget"])
                min_quality = int(opt_df.iloc[0]["min_quality"])
                if opt_df.iloc[0]["status"] == "Status.FEASIBLE":
                    energy_df = pd.read_csv(
                        OUTPUT_PATH + "/" + deadline + "/ILP/ILP_QMinIndex_" + str(i) + "_EBL_" + str(budget_idx) + "_energy.csv")

                    sink_task_df = pd.read_csv(OUTPUT_PATH + "/" + deadline + "/ILP/ILP_QMinIndex_" + str(i) + "_EBL_" + str(
                        budget_idx) + "_sink_task_quality.csv")

                    q_total = 0
                    for sink_idx in range(len(sink_task_df)):
                        q_total += int(sink_task_df.iloc[sink_idx]["output_quality"])
                    avg_quality = q_total // len(sink_task_df)
                    energy = energy_df.iloc[0]["total"]

                else:
                    avg_quality = 0
                    energy = 0

                energy_budget_values.append(energy_budget/1000)
                energy_values.append(energy/1000)
                quality_values.append(avg_quality)

            pareto_budget = [0 for _ in range(len(QUALITY_LIST))]
            pareto_energy = [0 for _ in range(len(QUALITY_LIST))]

            filtered_qualities = [q for q in quality_values if q != 0]
            filtered_energy_budget = [energy_budget_values[ei] for ei in range(len(energy_budget_values)) if
                                      quality_values[ei] != 0]
            filtered_energy = [energy_values[ei] for ei in range(len(energy_values)) if quality_values[ei] != 0]

            for ei in range(len(filtered_energy_budget)):
                if pareto_budget[int(filtered_qualities[ei]) - 1] == 0:
                    pareto_budget[int(filtered_qualities[ei]) - 1] = filtered_energy_budget[ei]
                elif pareto_budget[int(filtered_qualities[ei]) - 1] > filtered_energy_budget[ei]:
                    pareto_budget[int(filtered_qualities[ei]) - 1] = filtered_energy_budget[ei]

            for ei in range(len(filtered_energy)):
                if pareto_energy[int(filtered_qualities[ei]) - 1] == 0:
                    pareto_energy[int(filtered_qualities[ei]) - 1] = filtered_energy[ei]
                elif pareto_energy[int(filtered_qualities[ei]) - 1] > filtered_energy[ei]:
                    pareto_energy[int(filtered_qualities[ei]) - 1] = filtered_energy[ei]

            highlighted_points_budget = []
            highlighted_points_budgetX = []
            highlighted_points_energy = []
            highlighted_points_energyX = []

            for q_idx in QUALITY_LIST:
                if pareto_budget[q_idx - 1] > 0:
                    highlighted_points_budget.append((q_idx, pareto_budget[q_idx - 1]))
                    highlighted_points_budgetX.append((pareto_budget[q_idx - 1], q_idx))
                if pareto_energy[q_idx - 1] > 0:
                    highlighted_points_energy.append((q_idx, pareto_energy[q_idx - 1]))
                    highlighted_points_energyX.append((pareto_energy[q_idx - 1], q_idx))

            plotHandler.pareto_optimization_chart(filtered_energy_budget, filtered_qualities, "Energy Budget(KJ)",
                                                  "Average Quality", energy_budget_values, QUALITY_LIST,
                                                  max(energy_budget_values) + max(energy_budget_values)/10,
                                                  len(QUALITY_LIST) + 1,
                                                  highlighted_points_budgetX,
                                                  "ILP_Energy_Budget_vs_Quality_" + str(i) + "_" + deadline + "_Deadline.png")

            # plotHandler.pareto_optimization_chart(filtered_qualities, filtered_energy_budget, "Average Quality",
            #                                       "Energy Budget(KJ)", QUALITY_LIST, energy_budget_values,
            #                                       len(QUALITY_LIST) + 1,
            #                                       max(energy_budget_values) + max(energy_budget_values) / 10,
            #                                       highlighted_points_budget,
            #                                       "Energy_Budget_vs_Quality_" + deadline + "_Deadline.png")

            plotHandler.pareto_optimization_chart(filtered_energy, filtered_qualities, "Energy(KJ)",
                                                  "Average Quality", energy_budget_values + energy_values, QUALITY_LIST,
                                                  max(energy_budget_values + energy_values) + max(energy_budget_values + energy_values) / 10,
                                                  len(QUALITY_LIST) + 1,
                                                  highlighted_points_energyX,
                                                  "ILP_Energy_vs_Quality_" + str(i) + "_" + deadline + "_Deadline.png")

            # plotHandler.pareto_optimization_chart(filtered_qualities, filtered_energy, "Average Quality",
            #                                       "Energy(KJ)", QUALITY_LIST, energy_budget_values + energy_values,
            #                                       len(QUALITY_LIST) + 1,
            #                                       max(energy_budget_values + energy_values) + max(
            #                                           energy_budget_values + energy_values) / 10,
            #                                       highlighted_points_energy,
            #                                       "Energy_vs_Quality_" + deadline + "_Deadline.png")
    times = [[], [], []]
    for deadline_idx in range(len(DEADLINES)):
        for method in METHODS:
            time_df = pd.read_csv(
                OUTPUT_PATH + '/' + DEADLINES[deadline_idx] + '/' + method + '/' + method + '_QMinIndex_1_EBL_' +
                str(EB_levels[method][-1]) + '_optimization.csv')

            times[deadline_idx].append(time_df.iloc[0]["opt_time"])

    # plotHandler.bar_plot(times,
    #                      ["Tight", "Moderate", "Loose"],
    #                      'Optimization Time (S)',
    #                      METHODS,
    #                      ["darkred", "red", "blue"],
    #                      "ILP_overall_time_comparison.png")
