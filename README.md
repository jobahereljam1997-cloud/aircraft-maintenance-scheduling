# aircraft-maintenance-scheduling
# Aircraft Maintenance Check Scheduling (Python + PuLP)

An optimisation model that decides **when each aircraft in a fleet should start its maintenance checks**, so that checks are done as close to their deadlines as possible while respecting **hangar capacity** and **engineering manpower** limits.

Starting a check early wastes part of its maintenance interval, which has a cost. Starting it too late breaks airworthiness requirements. This model finds the cheapest feasible schedule.

---

## Problem description

- A fleet of aircraft each needs several maintenance checks (e.g. A-check, C-check).
- Each check has a **deadline** by which it must start, and an **elapsed time** (how many days the aircraft stays in the hangar).
- Each day the hangar has a limited number of **slots** and a limited **person-hours budget**.
- Every day a check is started before its deadline costs money (the unused part of the interval).

**Goal:** minimise the total cost of starting checks early.

---

## Mathematical model

**Sets**

| Symbol | Meaning |
|---|---|
| $K$ | aircraft |
| $J$ | maintenance check types |
| $T$ | days in the planning horizon |

**Parameters**

| Symbol | Meaning |
|---|---|
| $D_{k,j}$ | deadline to start check $j$ on aircraft $k$ |
| $ET_{k,j}$ | elapsed time (days) of check $j$ on aircraft $k$ |
| $\alpha_j$ | cost of starting check $j$ one day early |
| $p_j$ | person-hours per day needed by check $j$ |
| $L_t$ | maintenance slots available on day $t$ |
| $P_t$ | person-hours budget on day $t$ |

**Decision variables**

| Symbol | Meaning |
|---|---|
| $s_{k,j}$ | start day of check $j$ on aircraft $k$ (integer) |
| $m_{k,j,t}$ | 1 if aircraft $k$ is in check $j$ on day $t$, else 0 |
| $x_{k,j,t}$ | 1 if check $j$ on aircraft $k$ **starts** on day $t$, else 0 (helper variable) |

**Objective**

$$\min \sum_{k \in K} \sum_{j \in J} (D_{k,j} - s_{k,j}) \cdot \alpha_j$$

**Constraints**

- **C1 – Deadline:** $s_{k,j} \le D_{k,j}$
- **C2 – Duration:** the aircraft is in the hangar from day $s_{k,j}$ to $s_{k,j} + ET_{k,j} - 1$
- **C3 – Hangar slots:** $\sum_{k} \sum_{j} m_{k,j,t} \le L_t$ for every day $t$
- **C4 – Manpower:** $\sum_{k} \sum_{j} m_{k,j,t} \cdot p_j \le P_t$ for every day $t$

**Linearisation note:** constraint C2 depends on the unknown start day $s_{k,j}$, which a linear solver cannot use directly. The code adds the binary start variable $x_{k,j,t}$ and links the variables as:

- $\sum_t x_{k,j,t} = 1$ (each check starts exactly once)
- $s_{k,j} = \sum_t t \cdot x_{k,j,t}$ (start day as a number)
- $m_{k,j,t} = \sum_{\tau = t - ET_{k,j} + 1}^{t} x_{k,j,\tau}$ (in the hangar if the check started within the last $ET$ days)

---

## Example data

3 aircraft (AC1, AC2, AC3), 2 check types, 15-day horizon.

| Aircraft | Check | Deadline (day) | Elapsed time (days) |
|---|---|---|---|
| AC1 | A | 4 | 1 |
| AC1 | C | 10 | 3 |
| AC2 | A | 4 | 1 |
| AC2 | C | 10 | 3 |
| AC3 | A | 6 | 1 |
| AC3 | C | 12 | 4 |

| Check | Cost per day early (£) | Person-hours per day |
|---|---|---|
| A | 100 | 40 |
| C | 600 | 80 |

- Hangar slots: 2 per day (only 1 on day 11)
- Person-hours budget: 120 per day

---

## How to run

1. Install Python 3 from [python.org](https://www.python.org/).
2. Install the solver library:
   ```bash
   pip install "pulp<3"
   ```
   The code uses the classic PuLP 2.x commands. PuLP 3 and later changed them.
3. Run the model:
   ```bash
   python maintenance_scheduling.py
   ```

---

## Results

The optimal schedule costs **£3,000**.

```
Aircraft Check  Deadline  Start  Days early  Cost £
AC1      A      4         4      0           0
AC1      C      10        6      4           2400
AC2      A      4         4      0           0
AC2      C      10        9      1           600
AC3      A      6         6      0           0
AC3      C      12        12     0           0
```

Two C-checks can't run on the same day, because 80 + 80 = 160 person-hours is over the 120 budget. So AC2's C-check moves one day earlier to avoid AC3's, and AC1's C-check moves to days 6–8.

The program also prints a day-by-day chart showing when each aircraft is in the hangar and how many person-hours are used.

---

## Try it yourself

Change the parameters in the code and see how the schedule reacts:

- Increase the person-hours budget `P` to 160. Does the cost fall?
- Add a fourth aircraft.
- Reduce the hangar slots `L` on more days.

---

## Possible extensions

- Check intervals based on flight hours (FH) and flight cycles (FC), not just calendar days
- Separate manpower budgets by skill (avionics, structures, engines)
- Blocking days when an aircraft is needed in the flight schedule
- A longer planning horizon for heavy-check (C/D-check) planning

---

## Tools

- **Python 3**
- **PuLP 2.x**, an open-source modelling library for linear and integer programming
- **CBC solver**, which comes included with PuLP

---

## Author

**Md Jobaher Hossain**
MSc Air Transport Management, University of Surrey
BEng Aerospace Engineering, IIUM
