import unittest
from src.modules.taskGraphHandler import TaskGraphHandler


class TaskGraphHandlerTest(unittest.TestCase):

    def setUp(self):
        self.task_graph_handler = TaskGraphHandler("../data/Simple_SDE.graphml", [1, 2])

    def test_get_source_tasks(self):
        source_tasks = self.task_graph_handler.get_source_tasks()
        self.assertEqual(source_tasks, [1, 2])

    def test_get_sink_tasks(self):
        sink_tasks = self.task_graph_handler.get_sink_tasks()
        self.assertEqual(sink_tasks, [8])

    def test_get_predecessors(self):
        predecessors = self.task_graph_handler.get_predecessors(8)
        predecessor_ids = [task.task_id for task in predecessors]
        self.assertEqual(predecessor_ids, [7])

    def test_get_successors(self):
        successors = self.task_graph_handler.get_successors(1)
        successor_ids = [task.task_id for task in successors]
        self.assertEqual(successor_ids, [3])

# Run the tests
if __name__ == '__main__':
    TaskGraphHandlerTest.main()
