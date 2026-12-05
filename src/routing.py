"""Directed TSP methods. Tours list each node once, starting at depot 0."""
import random
import time
import numpy as np


def cost(c, tour):
    return float(sum(c[tour[i], tour[(i + 1) % len(tour)]] for i in range(len(tour))))


def nearest_neighbor(c, first=None):
    n = len(c)
    tour = [0]
    remaining = set(range(1, n))
    if first is not None:
        tour.append(first)
        remaining.remove(first)
    while remaining:
        v = min(remaining, key=lambda j: (c[tour[-1], j], j))
        tour.append(v)
        remaining.remove(v)
    return tour


def relocate(c, initial):
    """Best-improvement single-node relocate, valid for asymmetric matrices."""
    tour = initial[:]
    n = len(tour)
    while True:
        best_delta, best = -1e-9, None
        for i in range(1, n):
            a, b, d = tour[i-1], tour[i], tour[(i+1) % n]
            for j in range(n):
                if j in (i-1, i):
                    continue
                e, f = tour[j], tour[(j+1) % n]
                delta = c[a,d] - c[a,b] - c[b,d] + c[e,b] + c[b,f] - c[e,f]
                if delta < best_delta:
                    best_delta, best = delta, (i,j)
        if best is None:
            return tour
        i, j = best
        node, anchor = tour[i], tour[j]
        tour.remove(node)
        tour.insert(tour.index(anchor)+1, node)


def two_opt(c, initial):
    """Best-improvement 2-opt for a symmetric cost matrix."""
    if not np.allclose(c, c.T):
        raise ValueError("2-opt edge delta requires a symmetric matrix")
    tour = initial[:]
    n = len(tour)
    while True:
        best_delta, best = -1e-9, None
        for i in range(1, n-1):
            for j in range(i+1, n):
                a,b,cnode,d = tour[i-1],tour[i],tour[j],tour[(j+1)%n]
                delta = c[a,cnode]+c[b,d]-c[a,b]-c[cnode,d]
                if delta < best_delta:
                    best_delta,best = delta,(i,j)
        if best is None:
            return tour
        i,j=best
        tour[i:j+1]=reversed(tour[i:j+1])


def multistart(c, starts=10, seed=240, symmetric=False):
    rng = random.Random(seed)
    candidates = list(range(1, len(c)))
    rng.shuffle(candidates)
    improve = two_opt if symmetric else relocate
    tours = [improve(c, nearest_neighbor(c))]
    tours += [improve(c, nearest_neighbor(c, v)) for v in candidates[:max(0, starts-1)]]
    return min(tours, key=lambda t: cost(c, t))


def gurobi_mtz(c, limit=60):
    import gurobipy as gp
    from gurobipy import GRB
    n = len(c)
    m = gp.Model('tsp_mtz')
    m.Params.OutputFlag = 0
    m.Params.TimeLimit = limit
    m.Params.Threads = 1
    x = m.addVars([(i,j) for i in range(n) for j in range(n) if i != j], vtype=GRB.BINARY, name='x')
    u = m.addVars(range(1,n), lb=1, ub=n-1, name='u')
    m.setObjective(gp.quicksum(float(c[i,j])*x[i,j] for i,j in x), GRB.MINIMIZE)
    m.addConstrs(gp.quicksum(x[i,j] for j in range(n) if j != i)==1 for i in range(n))
    m.addConstrs(gp.quicksum(x[i,j] for i in range(n) if i != j)==1 for j in range(n))
    m.addConstrs(u[i]-u[j]+n*x[i,j] <= n-1 for i in range(1,n) for j in range(1,n) if i != j)
    m.optimize()
    tour = None
    if m.SolCount:
        nxt = {i:j for i,j in x if x[i,j].X > .5}
        tour = [0]
        while len(tour)<n:
            tour.append(nxt[tour[-1]])
        assert nxt[tour[-1]] == 0 and len(set(tour)) == n
    return {'tour': tour, 'status': m.Status, 'bound': m.ObjBound if m.SolCount else None,
            'gap': m.MIPGap if m.SolCount else None, 'runtime': m.Runtime}
