# =====================================================================
# AIRCRAFT MAINTENANCE CHECK SCHEDULING  -  Practice solution
# Model: minimise sum_k sum_j (D[k,j] - s[k,j]) * alpha[j]
#        subject to C1 (deadline), C2 (check runs ET days),
#        C3 (hangar slots per day), C4 (person-hours per day)
# Solver: PuLP (free).  Install once with:  pip install "pulp<3"   (PuLP 3+ changed its commands)
# =====================================================================

import pulp   # PuLP lets us write an optimisation model in Python and solve it

# ---------------------------------------------------------------------
# 1. SETS  (K, J, T on the slide)
# ---------------------------------------------------------------------
K = ["AC1", "AC2", "AC3"]      # K: the aircraft in the fleet
J = ["A", "C"]                 # J: the types of maintenance check
T = list(range(1, 16))         # T: planning days 1, 2, ..., 15

# ---------------------------------------------------------------------
# 2. PARAMETERS  (the numbers given in the question)
# ---------------------------------------------------------------------
# D[k,j]: latest day check j may START on aircraft k
D = {("AC1", "A"): 4, ("AC1", "C"): 10,
     ("AC2", "A"): 4, ("AC2", "C"): 10,
     ("AC3", "A"): 6, ("AC3", "C"): 12}

# ET[k,j]: how many days check j keeps aircraft k in the hangar
ET = {("AC1", "A"): 1, ("AC1", "C"): 3,
      ("AC2", "A"): 1, ("AC2", "C"): 3,
      ("AC3", "A"): 1, ("AC3", "C"): 4}

alpha = {"A": 100, "C": 600}   # alpha[j]: £ lost for each day check j is done early
p = {"A": 40, "C": 80}         # p[j]: person-hours needed per day by check j

L = {t: 2 for t in T}          # L[t]: hangar slots each day (2 every day)...
L[11] = 1                      # ...except day 11, when one slot is closed

P = {t: 120 for t in T}        # P[t]: person-hours available each day (120)

# ---------------------------------------------------------------------
# 3. CREATE THE MODEL
# ---------------------------------------------------------------------
model = pulp.LpProblem("Maintenance_Scheduling", pulp.LpMinimize)
# "LpMinimize" tells PuLP we want the SMALLEST possible objective value

# ---------------------------------------------------------------------
# 4. DECISION VARIABLES
# ---------------------------------------------------------------------
# On the slide, C2 uses s[k,j] INSIDE the range of t, which a solver
# cannot read directly. The usual fix is a helper binary variable:
#   x[k,j,t] = 1 if check j on aircraft k STARTS on day t, else 0
x = pulp.LpVariable.dicts("x", (K, J, T), cat="Binary")

# m[k,j,t] = 1 if aircraft k is IN check j on day t (same as the slide)
m = pulp.LpVariable.dicts("m", (K, J, T), cat="Binary")

# s[k,j] = start day of check j on aircraft k (whole number, as on the slide)
s = pulp.LpVariable.dicts("s", (K, J), lowBound=1, cat="Integer")

# ---------------------------------------------------------------------
# 5. OBJECTIVE FUNCTION (OF)
# ---------------------------------------------------------------------
model += pulp.lpSum((D[k, j] - s[k][j]) * alpha[j] for k in K for j in J)
# lpSum adds up the cost of starting early for every aircraft/check pair

# ---------------------------------------------------------------------
# 6. LINKING CONSTRAINTS (make x, s and m agree with each other)
# ---------------------------------------------------------------------
for k in K:                                   # loop over every aircraft
    for j in J:                               # loop over every check type
        # Each check must start exactly once
        model += pulp.lpSum(x[k][j][t] for t in T) == 1
        # The start day s equals the day whose x is 1
        model += s[k][j] == pulp.lpSum(t * x[k][j][t] for t in T)
        # A check must finish inside the planning horizon
        for t in T:
            if t + ET[k, j] - 1 > max(T):     # would run past day 15
                model += x[k][j][t] == 0      # so it cannot start that day

# ---------------------------------------------------------------------
# 7. CONSTRAINT C1:  s[k,j] <= D[k,j]   (start on or before the deadline)
# ---------------------------------------------------------------------
for k in K:
    for j in J:
        model += s[k][j] <= D[k, j]

# ---------------------------------------------------------------------
# 8. CONSTRAINT C2:  aircraft is in the hangar for ET days from the start
# ---------------------------------------------------------------------
# On day t the check is running if it started on any of the last ET days,
# i.e. on a day between t-ET+1 and t.
for k in K:
    for j in J:
        for t in T:
            started_recently = [x[k][j][tau] for tau in T
                                if t - ET[k, j] + 1 <= tau <= t]
            model += m[k][j][t] == pulp.lpSum(started_recently)

# ---------------------------------------------------------------------
# 9. CONSTRAINT C3:  checks in progress each day <= hangar slots L[t]
# ---------------------------------------------------------------------
for t in T:
    model += pulp.lpSum(m[k][j][t] for k in K for j in J) <= L[t]

# ---------------------------------------------------------------------
# 10. CONSTRAINT C4:  person-hours used each day <= budget P[t]
# ---------------------------------------------------------------------
for t in T:
    model += pulp.lpSum(m[k][j][t] * p[j] for k in K for j in J) <= P[t]

# ---------------------------------------------------------------------
# 11. SOLVE
# ---------------------------------------------------------------------
model.solve(pulp.PULP_CBC_CMD(msg=False))   # CBC is the free solver; msg=False hides its log

# ---------------------------------------------------------------------
# 12. PRINT THE RESULTS
# ---------------------------------------------------------------------
print("Solver status :", pulp.LpStatus[model.status])      # should say "Optimal"
print("Total cost    : £", round(pulp.value(model.objective)))
print()
print(f"{'Aircraft':<9}{'Check':<7}{'Deadline':<10}{'Start':<7}{'Days early':<12}{'Cost £'}")
for k in K:
    for j in J:
        start = int(round(s[k][j].value()))                # read the solved start day
        early = D[k, j] - start                             # how many days before deadline
        print(f"{k:<9}{j:<7}{D[k, j]:<10}{start:<7}{early:<12}{early * alpha[j]}")

# A simple Gantt-style chart: one row per check, '#' = in the hangar that day
print()
print(" " * 9 + "".join(f"{t:>4}" for t in T))
for k in K:
    for j in J:
        row = "".join("   #" if m[k][j][t].value() > 0.5 else "   ." for t in T)
        print(f"{k + '-' + j:<9}{row}")
print(" " * 9 + "".join(f"{round(sum(m[k][j][t].value() * p[j] for k in K for j in J)):>4}"
                         for t in T) + "   <- person-hours used")
