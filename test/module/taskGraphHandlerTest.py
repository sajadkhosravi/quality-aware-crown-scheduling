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


# Run the tests
if __name__ == '__main__':
    TaskGraphHandlerTest.main()
