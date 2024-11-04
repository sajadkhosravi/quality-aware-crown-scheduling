import unittest
from src.optimizer.optimizer import Optimizer
from src.modules.taskGraphHandler import TaskGraphHandler


class OptimizerTest(unittest.TestCase):

    def setUp(self):
        resources = {
            "cores": 4,
            "base_power": 10,
            "frequencies": [1.2, 2.4],
            "powers": {
                "MEMORY": [1.5, 2.5],
                "FMULT": [1.5, 2.5]
            }
        }
        self.task_graph_handler = TaskGraphHandler("../data/Simple_SDE.graphml", [1, 2])
        self.optimizer = Optimizer(resources, self.task_graph_handler, -1, 1)

    def test_get_num_cores(self):
        num_cores = self.optimizer.get_num_cores()
        self.assertEqual(num_cores, 4)

    def test_get_num_groups(self):
        num_groups = self.optimizer.get_num_groups()
        self.assertEqual(num_groups, 7)

    def test_get_base_power(self):
        base_power = self.optimizer.get_base_power()
        self.assertEqual(base_power, 10)

    def test_get_groups(self):
        groups = self.optimizer.get_groups(1)
        self.assertListEqual([1, 2, 4], groups)

        groups = self.optimizer.get_groups(2)
        self.assertListEqual([1, 2, 5], groups)

        groups = self.optimizer.get_groups(3)
        self.assertListEqual([1, 3, 6], groups)

        groups = self.optimizer.get_groups(4)
        self.assertListEqual([1, 3, 7], groups)

    def test_get_group_width(self):
        width = self.optimizer.get_group_width(1)
        self.assertEqual(width, 4)

        width = self.optimizer.get_group_width(2)
        self.assertEqual(width, 2)

        width = self.optimizer.get_group_width(7)
        self.assertEqual(width, 1)

    def test_get_groups_with_specific_width(self):
        groups = self.optimizer.get_groups_with_specific_width(4)
        self.assertListEqual([1], groups)

        groups = self.optimizer.get_groups_with_specific_width(2)
        self.assertListEqual([2, 3], groups)

        groups = self.optimizer.get_groups_with_specific_width(1)
        self.assertListEqual([4, 5, 6, 7], groups)

    def test_get_par_eff(self):
        par_eff = self.optimizer.get_par_eff(4, 3)
        self.assertEqual(par_eff, 0.83125)

        par_eff = self.optimizer.get_par_eff(4, 5)
        self.assertEqual(par_eff, 0.000001)

    def test_get_task_runtime(self):
        time = self.optimizer.get_task_runtime(self.task_graph_handler.tasks[0], 4, 1, 2, 2, 1)
        self.assertEqual(time, 1.6666666666666667)

        time = self.optimizer.get_task_runtime(self.task_graph_handler.tasks[2], 1, 1, 2, 2, 1)
        self.assertEqual(time, 0.8333371480480614)

        time = self.optimizer.get_task_runtime(self.task_graph_handler.tasks[0], 1, 1, 2, 2, 1)
        self.assertEqual(time, 416666.6666666667)

    def test_get_execution_energy(self):
        energy = self.optimizer.get_execution_energy(self.task_graph_handler.tasks[2], 4, 1, 2, 2, 1)
        self.assertEqual(energy, 5.0)

    def test_get_max_makespan(self):
        max_makespan = self.optimizer.get_max_makespan(240)
        self.assertEqual(max_makespan, 37.5)


# Run the tests
if __name__ == '__main__':
    OptimizerTest.main()
