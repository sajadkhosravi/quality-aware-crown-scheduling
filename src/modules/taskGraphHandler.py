import igraph


class TaskGraphHandler:

    def __init__(self, input_file_path):
        self.graph = igraph.load(input_file_path)
        self.num_tasks = len(self.graph.vs)

    def get_num_tasks(self):
        return self.num_tasks

    def get_graph(self):
        return self.graph

    def get_source_tasks(self):
        source_tasks = []
        for i in range(self.num_tasks):
            if not self.graph.predecessors(self.graph.vs[i]):
                source_tasks.append(i)
        return source_tasks

    def get_sink_tasks(self):
        sink_tasks = []
        for i in range(self.num_tasks):
            if not self.graph.successors(self.graph.vs[i]):
                sink_tasks.append(i)
        return sink_tasks
