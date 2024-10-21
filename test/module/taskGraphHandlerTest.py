import unittest
from src.modules.taskGraphHandler import TaskGraphHandler


class TaskGraphHandlerTest(unittest.TestCase):

    def setUp(self):
        self.taskGraphHandler = TaskGraphHandler("../data/Simple_SDE.graphml")

    def test_get_num_tasks(self):
        num_task = self.taskGraphHandler.get_num_tasks()
        self.assertEqual(num_task, 8)

    def test_get_graph(self):
        graph = self.taskGraphHandler.get_graph()

        self.assertEqual(len(graph.vs), 8)
        self.assertListEqual([graph.vs[x]['task_name'] for x in range(8)],
                             ["read1", "read2", "grayscale1", "grayscale2", "sobel1", "sobel2", "sad", "write"])

    def test_get_source_tasks(self):
        source_tasks = self.taskGraphHandler.get_source_tasks()
        self.assertEqual(source_tasks, [0, 1])

    def test_get_sink_tasks(self):
        sink_tasks = self.taskGraphHandler.get_sink_tasks()
        self.assertEqual(sink_tasks, [7])


# Run the tests
if __name__ == '__main__':
    TaskGraphHandlerTest.main()
