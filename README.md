# Aircraft Maintenance Check Scheduling (Python + PuLP)

An optimisation model that decides **when each aircraft in a fleet should start its maintenance checks**, so that checks are done as close to their deadlines as possible while respecting **hangar capacity** and **engineering manpower** limits.

Starting a check early wastes part of its maintenance interval, which has a cost. Starting it too late breaks airworthiness requirements. This model finds the cheapest feasible schedule.


## Problem description

- A fleet of aircraft each needs several maintenance checks (e.g. A-check, C-check).
- Each check has a **deadline** by which it must start, and an **elapsed time** (how many days the aircraft stays in the hangar).
- Each day the hangar has a limited number of **slots** and a limited **person-hours budget**.
- Every day a check is started before its deadline costs money (the unused part of the interval).

**Goal:** minimise the total cost of starting checks early.


## Mathematical model

**Sets**

| Symbol | Meaning |
|---|---|
| K | aircraft |
| J | maintenance check types |
| T | days in the planning horizon |

**Parameters**

| Symbol | Meaning |
|---|---|
| D(k,j) | deadline to start check j on aircraft k |
| ET(k,j) | elapsed time (days) of check j on aircraft k |
| α(j) | cost of starting check j one day early |
| p(j) | person-hours per day needed by check j |
| L(t) | maintenance slots available on day t |
| P(t) | person-hours budget on day t |

**Decision variables**

| Symbol | Meaning |
|---|---|
| s(k,j) | start day of check j on aircraft k (integer) |
| m(k,j,t) | 1 if aircraft k is in check j on day t, else 0 |
| x(k,j,t) | 1 if check j on aircraft k **starts** on day t, else 0 (helper variable) |

**Objective**

**Minimise:**  Σₖ Σⱼ ( D(k,j) − s(k,j) ) × α(j)

**Constraints**

- **C1 – Deadline:** s(k,j) ≤ D(k,j)
- **C2 – Duration:** the aircraft is in the hangar from day s(k,j) to s(k,j) + ET(k,j) − 1
- **C3 – Hangar slots:** Σₖ Σⱼ m(k,j,t) ≤ L(t) for every day t
- **C4 – Manpower:** Σₖ Σⱼ m(k,j,t) × p(j) ≤ P(t) for every day t

**Linearisation note:** constraint C2 depends on the unknown start day s(k,j), which a linear solver cannot use directly. The code adds the binary start variable x(k,j,t) and links the variables as:

- Σₜ x(k,j,t) = 1 (each check starts exactly once)
- s(k,j) = Σₜ t × x(k,j,t) (start day as a number)
- m(k,j,t) = sum of x(k,j,τ) for τ from t − ET(k,j) + 1 to t (in the hangar if the check started within the last ET days)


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


## Try it yourself

Change the parameters in the code and see how the schedule reacts:

- Increase the person-hours budget `P` to 160. Does the cost fall?
- Add a fourth aircraft.
- Reduce the hangar slots `L` on more days.


## Possible extensions

- Check intervals based on flight hours (FH) and flight cycles (FC), not just calendar days
- Separate manpower budgets by skill (avionics, structures, engines)
- Blocking days when an aircraft is needed in the flight schedule
- A longer planning horizon for heavy-check (C/D-check) planning


## Tools

- **Python 3**
- **PuLP 2.x**, an open-source modelling library for linear and integer programming
- **CBC solver**, which comes included with PuLP


## Author

**Md Jobaher Hossain**
MSc Air Transport Management, University of Surrey
BEng Aerospace Engineering, IIUM
