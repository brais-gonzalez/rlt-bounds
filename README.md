# README

This repository accompanies the paper:

**“Bound tightening in lifted formulations: (sub)solver-dependent impact on performance in RLT-based algorithms”**  
by *Julio González-Díaz, Brais González-Rodríguez, and Ignacio Gómez-Casares* (2025).

It contains the instances, configurations, and additional data required to reproduce the computational experiments reported in the manuscript.

---

## 📁 Instances

The original instances can be obtained from:
- [MINLPLib](https://www.minlplib.org/instances.html)  
- [QPLIB](https://qplib.zib.de/instances.html)

However, for convenience, we include a folder named **`instances/`** containing all the instances used in the paper.  
These correspond exclusively to **polynomial programming problems with bounded variables**, and are separated into **continuous** and **mixed-integer** subsets.

---

## ⚙️ Running RAPOSa

RAPOSa can be freely downloaded from its official website:  
👉 https://raposa.usc.es/download/  
(Note that RAPOSa is not open-source, but it is free to use.)

In all executions, the option `-warmstart=0` must be passed, since warm start is enabled by default and we disable it to ensure a fair comparison across linear solvers.

### Linear solvers
- **Continuous problems**: use the option  
  `-linsolver=solver`,  
  where `solver` can be `googleor-gurobi`, `googleor-glop`, `googleor-cplex`, `googleor-clp` or `googleor-xpress`.  
- **Mixed-integer problems**: use  
  `-milpsolver=solver`,  
  where `solver` can be `googleor-cplex`, `googleor-gurobi`, `googleor-cbc` or `googleor-xpress`.

### Configurations
- **RLT-looseB**: no additional option required.  
- **RLT-tightB**: add the option `-setRLTbounds`.  
- **Without bound tightening**: add `-bt=OXFX`.  
- **With bound tightening**: no additional option required.  
- **Variable and constraint reversal**: use the options `-reversevars` and/or `-reversecons`.

### Example
To solve `problem.nl` using CPLEX as the linear solver, **without bound tightening** and using **RLT-looseB**, run:

```bash
raposa problem.nl -linsolver=googleor-cplex -warmstart=0 -bt=OXFX -maxtime=3600 -outputdev="output.json"
```

Here:
- `-maxtime=3600` sets a 1-hour time limit (as in the paper).  
- `-outputdev="output.json"` exports the solver output as a JSON file.

These JSON files contain the raw data used in the paper.  
Results may vary numerically across machines, but qualitative conclusions remain consistent.  
For reproducibility, all JSON files obtained on the computing cluster described in the paper are provided in the `raw_results/` folder.

---

## 📊 Computing the metrics

The JSON output from RAPOSa includes the keys:
`LowerBound`, `UpperBound`, `TotalTime`, `Pace`, `VisitedNodes`, and `LinearTime`.  
Each instance’s optimization sense (minimization or maximization) is known (see **Features** section).

The metrics in the paper (e.g., Table 2) are computed as follows:

### Gap
```python
if math.isinf(results['UpperBound']) or results['UpperBound'] >= 1e10:
    value = 1e10
elif math.isinf(results['LowerBound']) or results['LowerBound'] <= -1e10:
    value = 1e10
else:
    if features_dict["maximize"]:
        if abs(results['LowerBound']) < 1:
            value = min(max(0.001, results['OptimalityGap']), 1e10)
        else:
            value = min(max(0.001, results['OptimalityGap'] / abs(results['LowerBound'])), 1e10)
    else:
        if abs(results['UpperBound']) < 1:
            value = min(max(0.001, results['OptimalityGap']), 1e10)
        else:
            value = min(max(0.001, results['OptimalityGap'] / abs(results['UpperBound'])), 1e10)
```

### Time
The time metric is computed as:
```python
min(3600, max(TotalTime, 0.1))
```

### Unsolved
An instance is considered **unsolved** if gap > 0.001 (the stopping criterion used in the paper).

### Pace
Directly given by the `Pace` key in the JSON.

### Nodes
Directly given by the `VisitedNodes` key in the JSON.

### L-Time
Computed as:
```python
if results['VisitedNodes'] == 0:
    value = 0.0
else:
    value = results['LinearTime'] / results['VisitedNodes']
```

> **Note:**  
> The exact code used to produce the tables is integrated into an internal Ruby on Rails framework that automatically processes RAPOSa outputs.  
> Nevertheless, the above definitions are sufficient to reproduce all reported metrics.

---

## 🧮 Features

Problem features are computed using the script `compute_features.py`.  
This script requires access to the RAPOSa executable to extract structural information from each instance.

All computed JSON file containing all features used in the paper are available in the **`features/`** folder.

---

## 🤖 Learning

The learning experiments (corresponding to Tables 3 and 4 in the paper) were performed using the **R package [ASML](https://cran.r-project.org/web/packages/ASML/index.html)**. This package was employed within an internal **Ruby on Rails** framework that integrates data collection, metric computation, and learning model training.  

For this reason, the exact learning code cannot be shared directly, as it is tightly coupled with our internal infrastructure. Nevertheless, to ensure reproducibility, we provide JSON files containing the **selected configuration (RLT-looseB or RLT-tightB)** chosen by the learning procedure for each problem instance. These files, available in the **`raw_results/learning`** folder, allow the user to reproduce the decisions reported in Tables 3, 4, and 6.  

---

## 🧾 Notes

- All executions in the paper were performed on the **Finisterrae III** supercomputer (CESGA), using dual 32-core Intel Xeon Ice Lake 8352Y CPUs, 256 GB RAM, and a 1 TB SSD. 
- The time limit for all experiments was **3600 seconds**.  
