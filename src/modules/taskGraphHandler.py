import igraph
from src.modules.task import Task
from src.modules.edge import Edge


class TaskGraphHandler:

    def __init__(self, input_file_path, quality_list):
        self.graph = igraph.load(input_file_path)
        self.tasks = []
        self.edges = []
        self.num_tasks = len(self.graph.vs)
        self.quality_list = [f for f in range(1, len(quality_list) + 1)]
        self.total_workload = 0
        for i in range(len(self.graph.vs)):
            task = Task(i + 1, self.graph.vs[i]["task_type"], self.graph.vs[i]["task_name"],
                        self.graph.vs[i]["versions"],
                        self.graph.vs[i]["workload_list"], self.graph.vs[i]["max_width_list"], self.quality_list
                        )
            self.total_workload += task.avg_workload
            self.tasks.append(task)

        for task in self.tasks:
            task.in_degree = len(self.get_predecessors(task.task_id))
            task.out_degree = len(self.get_predecessors(task.task_id))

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
