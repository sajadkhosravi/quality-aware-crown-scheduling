import math

class Optimizer:

    def __init__(self, resources):
        self.resources = resources


    def get_num_groups(self):
        return self.resources["cores"] * 2 - 1


    def get_groups(self, core_id):
        groups = []
        group = self.resources["cores"] + core_id - 1
        while group > 0:
            groups.append(group)
            group = group // 2
        groups.reverse()
        return groups

    def get_group_width(self, group):
        return self.resources["cores"] / 2 ** math.floor(math.log(group, 2))

    def get_groups_with_specific_width(self, width):
        if width > self.resources["cores"]:
            return [1]
        pwr = math.floor(math.log(self.resources["cores"]/width, 2))
        return [i for i in range(2**pwr, 2**(pwr + 1))]

    def optimize(self, task_graph):
        pass