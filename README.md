# Quality-Aware Energy-Efficient Scheduling of Moldable-Parallel Streaming Computations on Heterogeneous Multicore CPUs with DVFS.

We solve the optimization problem of scheduling stream computations with parallelizable, multi-variant tasks onto a
heterogeneous parallel system with DVFS, such that the overall energy consumption is minimized while maintaining a given
throughput and a given quality for the results.
We also explore the energy-quality tradeoff via a Pareto optimization of the multi-objective optimization problem. We
provide a solution based on integer linear programming and a heuristic method, and evaluate these by scheduling
synthetic task graphs as well as task graphs from real-world stream processing applications.

## Setup Environment

### Create Virtual Environment

```bash
python3 -m venv venv
source ./venv/bin/activate
```

### Install Requirements

```bash
pip3 install -r requirements.txt
```

## Optimizer Runner

This script runs the optimizer with a specified configuration using various input parameters such as optimizer type,
task set type, and deadlines.

### Usage

```bash
python3 ./src/main.py <optimizer_type> <task_set_type> <input_file_path> <output_path> <deadline_str> <setup>
```

### Arguments

| Argument          | Type | Choices                                                | Description                   |
|-------------------|------|--------------------------------------------------------|-------------------------------|
| `optimizer_type`  | str  | *Defined by* `src/modules/optimizer/optimizer_type.py` | Type of optimizer to use.     |
| `task_set_type`   | str  | `RANDOM`, `REAL`                                       | Type of task set.             |
| `input_file_path` | str  | *Any valid file path*                                  | Path to the task set file.    |
| `output_path`     | str  | *Any valid directory path*                             | Path to the output directory. |
| `deadline_str`    | str  | `TIGHT`, `MODERATE`, `LOOSE`                           | Deadline constraint.          |
| `setup`           | int  | 0 (4 cores), 1 (8 cores), 2 (16 cores), 3 (32 cores)   | Setup configuration number.   |

### Example

```bash
python3 ./src/main.py ILP RANDOM ./tasks.graphml ./output/ MODERATE 0
```

This command runs the optimizer using the ILP method on a random task set, with moderate deadlines, and setup
configuration 0 (4 cores).

## Run Experiments

For running all experiments, you can use the `run.py` script. This script will execute the optimizer with various
configurations and save the results.

```bash
python3 run.py
```

You need to modify the `run.py` script to specify the desired setup configuration for the experiments:

```python
# Set this value to 0, 1, 2, or 3 depending on the setup you want to run
SETUP = 0  # 0 (4 cores), 1 (8 cores), 2 (16 cores), 3 (32 cores)
```

