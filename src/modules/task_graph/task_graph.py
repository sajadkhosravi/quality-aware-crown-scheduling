from src.modules.task_graph.task import Task
from src.modules.task_graph.edge import Edge

import pandas as pd
import igraph
import os


class TaskGraph:

    def __init__(self, input_file_path, qualities, parallel_eff, app_name):
        self.graph = igraph.load(input_file_path)
        if app_name == "EdgeDetection":
            workload_path = os.path.join(os.path.dirname(input_file_path), "workloads")
            quality_values_path = os.path.join(os.path.join(os.path.dirname(input_file_path), "qualities"), "quality_values.csv")
            quality_values = pd.read_csv(quality_values_path)
        else:
            workload_path = ""
            quality_values = pd.DataFrame()
        self.tasks = []
        self.edges = []
        self.num_tasks = len(self.graph.vs)
        self.quality_list = [f for f in range(1, len(qualities) + 1)]
        self.parallel_eff = parallel_eff
        self.total_workload = 0
        for i in range(len(self.graph.vs)):
            task = Task(i + 1, self.graph.vs[i], qualities, parallel_eff[self.graph.vs[i]["task_type"]], workload_path, quality_values)
            # self.total_workload += task.min_workload
            self.total_workload += task.avg_workload
            # self.total_workload += task.max_workload
            self.tasks.append(task)

        for task in self.tasks:
            task.in_degree = len(self.get_predecessors(task.id))
            task.out_degree = len(self.get_predecessors(task.id))

        for i in range(len(self.graph.es)):
            source = self.graph.es[i].source + 1
            target = self.graph.es[i].target + 1
            self.edges.append(Edge(source, target))

    def get_source_tasks(self):
        source_tasks = []
        for j in range(self.num_tasks):
            if not self.graph.predecessors(self.graph.vs[j]):
                source_tasks.append(j + 1)
        return source_tasks

    def get_sink_tasks(self):
        sink_tasks = []
        for j in range(self.num_tasks):
            if not self.graph.successors(self.graph.vs[j]):
                sink_tasks.append(j + 1)
        return sink_tasks

    def get_predecessors(self, task_id):
        predecessors = []
        for j in self.graph.predecessors(self.graph.vs[task_id - 1]):
            predecessors.append(self.tasks[j])
        return predecessors

    def get_successors(self, task_id):
        successors = []
        for j in self.graph.successors(self.graph.vs[task_id - 1]):
            successors.append(self.tasks[j])
        return successors
