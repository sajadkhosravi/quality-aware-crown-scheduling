import unittest
from src.optimizer.optimizer import Optimizer

class OptimizerTest(unittest.TestCase):

    def setUp(self):
        resources = {
            "cores": 4
        }
        self.optimizer = Optimizer(resources)

    def test_get_num_groups(self):
        num_groups = self.optimizer.get_num_groups()
        self.assertEqual(num_groups, 7)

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


# Run the tests
if __name__ == '__main__':
    OptimizerTest.main()
