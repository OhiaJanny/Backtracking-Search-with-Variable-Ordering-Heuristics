import time
import math

class ACSolver:
    def __init__(self, csp):
        self.csp = csp

        # Performance statistics
        self.cc = 0
        self.fval = 0
        self.time_setup = 0
        self.cpu_time = 0
        self.start_time = 0

        # Current domains (independent copy)
        self.current_domains = {
            name: sorted(list(var.initial_domain))
            for name, var in self.csp.variables.items()
        }

        # Initial problem size (log-product)
        self.i_size = sum(math.log(len(dom)) for dom in self.current_domains.values())

        # Constraint structures
        self.con_between = {}     # (Vi, Vj) -> list of constraints
        self.neighbors = {name: set() for name in self.csp.variables}
        self.unary_constraints = {name: [] for name in self.csp.variables}
        self.queue = []

        # AC-2001
        self.last_support = {}

        # AC4
        self.S = {}        # S[(vj, b)] = list of (vi, a, vj)
        self.counter = {}  # counter[(vi, a, vj)]

        self.build_constraint_map()
        self.build_neighbors()
        self.init_queue()

    # ------------------------------------------------------------------
    # Structure builders
    # ------------------------------------------------------------------

    def build_constraint_map(self):
        for con in self.csp.constraints:
            if len(con.scope) == 2:
                v1, v2 = con.scope[0].name, con.scope[1].name
                self.con_between.setdefault((v1, v2), []).append(con)
                self.con_between.setdefault((v2, v1), []).append(con)
            elif len(con.scope) == 1:
                self.unary_constraints[con.scope[0].name].append(con)

    def build_neighbors(self):
        for con in self.csp.constraints:
            if len(con.scope) == 2:
                v1, v2 = con.scope[0].name, con.scope[1].name
                self.neighbors[v1].add(v2)
                self.neighbors[v2].add(v1)

    def init_queue(self):
        self.queue = list(self.con_between.keys())

    # ------------------------------------------------------------------
    # Metrics
    # ------------------------------------------------------------------

    def get_f_size(self):
        return sum(math.log(len(dom)) for dom in self.current_domains.values())

    def get_f_effect(self):
        return self.i_size - self.get_f_size()

    # ------------------------------------------------------------------
    # Node consistency
    # ------------------------------------------------------------------

    def enforce_nc(self):
        for v in self.current_domains:
            cons = self.unary_constraints.get(v, [])
            if not cons:
                continue

            new_dom = []
            for a in self.current_domains[v]:
                if all(self.check_unary(v, a, c) for c in cons):
                    new_dom.append(a)
                else:
                    self.fval += 1

            self.current_domains[v] = new_dom
            if not new_dom:
                return False
        return True

    def check_unary(self, v, a, con):
        if hasattr(con, 'tuples'):
            tup = (a,)
            is_support = getattr(con, 'is_support', "supports" in con.type)
            return tup in con.tuples if is_support else tup not in con.tuples
        else:
            try:
                return eval(con.definition.replace(v, str(a)))
            except:
                return True

    # ------------------------------------------------------------------
    # Binary checks
    # ------------------------------------------------------------------

    def check(self, v1, a, v2, b):
        cons = self.con_between.get((v1, v2), [])
        if not cons:
            return True

        self.cc += 1

        for con in cons:
            if hasattr(con, 'tuples'):
                tup = (a, b) if con.scope[0].name == v1 else (b, a)
                is_support = getattr(con, 'is_support', "supports" in con.type)
                if is_support and tup not in con.tuples:
                    return False
                if not is_support and tup in con.tuples:
                    return False
            else:
                try:
                    if not eval(con.definition.replace(v1, str(a)).replace(v2, str(b))):
                        return False
                except:
                    return False
        return True

    def supported(self, v1, a, v2):
        for b in self.current_domains[v2]:
            if self.check(v1, a, v2, b):
                return True
        return False

    def revise(self, v1, v2):
        revised = False
        new_dom = []

        for a in self.current_domains[v1]:
            if self.supported(v1, a, v2):
                new_dom.append(a)
            else:
                revised = True
                self.fval += 1

        if revised:
            self.current_domains[v1] = new_dom

        return revised, not self.current_domains[v1]

    # ------------------------------------------------------------------
    # AC1
    # ------------------------------------------------------------------

    def run_ac1(self):
        changed = True
        while changed:
            changed = False
            for vi, vj in self.queue:
                rev, ann = self.revise(vi, vj)
                if ann:
                    self.cpu_time = time.process_time() - self.start_time
                    return False
                if rev:
                    changed = True
                    break
        self.cpu_time = time.process_time() - self.start_time
        return True

    # ------------------------------------------------------------------
    # AC3
    # ------------------------------------------------------------------

    def run_ac3(self):
        Q = list(self.queue)
        while Q:
            vi, vj = Q.pop(0)
            rev, ann = self.revise(vi, vj)
            if ann:
                self.cpu_time = time.process_time() - self.start_time
                return False
            if rev:
                for vk in self.neighbors[vi]:
                    if vk != vj and (vk, vi) not in Q:
                        Q.append((vk, vi))
        self.cpu_time = time.process_time() - self.start_time
        return True

    # ------------------------------------------------------------------
    # AC-2001 (bonus)
    # ------------------------------------------------------------------

    def run_ac2001(self):
        for vi, vj in self.queue:
            for a in self.current_domains[vi]:
                self.last_support[(vi, a, vj)] = 0

        Q = list(self.queue)
        while Q:
            vi, vj = Q.pop(0)
            revised = False
            new_dom = []
            dom_vj = self.current_domains[vj]

            for a in self.current_domains[vi]:
                ptr = self.last_support[(vi, a, vj)]
                found = False

                if ptr >= len(dom_vj):
                    ptr = 0

                for i in range(ptr, len(dom_vj)):
                    if self.check(vi, a, vj, dom_vj[i]):
                        self.last_support[(vi, a, vj)] = i
                        found = True
                        break

                if not found:
                    for i in range(0, ptr):
                        if self.check(vi, a, vj, dom_vj[i]):
                            self.last_support[(vi, a, vj)] = i
                            found = True
                            break

                if found:
                    new_dom.append(a)
                else:
                    revised = True
                    self.fval += 1

            if not new_dom:
                self.cpu_time = time.process_time() - self.start_time
                return False

            if revised:
                self.current_domains[vi] = new_dom
                for vk in self.neighbors[vi]:
                    if vk != vj and (vk, vi) not in Q:
                        Q.append((vk, vi))

        self.cpu_time = time.process_time() - self.start_time
        return True

    # ------------------------------------------------------------------
    # AC4 (bonus – fully correct)
    # ------------------------------------------------------------------

    def run_ac4(self):
        deletion_queue = []

        in_queue = {(v, a): False for v in self.current_domains for a in self.current_domains[v]}
        deleted  = {(v, a): False for v in self.current_domains for a in self.current_domains[v]}

        # ----- Phase 1: initialization -----
        for (vi, vj) in self.queue:
            for a in self.current_domains[vi]:
                cnt = 0
                for b in self.current_domains[vj]:
                    if self.check(vi, a, vj, b):
                        cnt += 1
                        self.S.setdefault((vj, b), []).append((vi, a, vj))

                self.counter[(vi, a, vj)] = cnt

                if cnt == 0 and not in_queue[(vi, a)]:
                    deletion_queue.append((vi, a))
                    in_queue[(vi, a)] = True

        # ----- Phase 2: propagation -----
        while deletion_queue:
            v, a = deletion_queue.pop(0)

            if not deleted[(v, a)]:
                if a in self.current_domains[v]:
                    self.current_domains[v].remove(a)
                    self.fval += 1

                deleted[(v, a)] = True

                if not self.current_domains[v]:
                    self.cpu_time = time.process_time() - self.start_time
                    return False

                for (vi, ai, vj) in self.S.get((v, a), []):
                    self.counter[(vi, ai, vj)] -= 1
                    if self.counter[(vi, ai, vj)] == 0 and not in_queue[(vi, ai)]:
                        deletion_queue.append((vi, ai))
                        in_queue[(vi, ai)] = True

        self.cpu_time = time.process_time() - self.start_time
        return True
