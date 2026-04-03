import copy
import itertools

class Variable:
    def __init__(self, name, domain):
        self.name = name
        self.initial_domain = list(domain)
        # Deep copy prevents side effects during search [cite: 337, 425]
        self.current_domain = copy.deepcopy(self.initial_domain) 
        self.constraints = []
        self.neighbors = set()

    def __str__(self):
        # Format: {1, 2, 3, 4} [cite: 377]
        dom_str = "{" + ", ".join(map(str, sorted(self.initial_domain))) + "}" 
        # Format: {C0, C1} [cite: 382]
        cons_str = "{" + ", ".join(c.name for c in self.constraints) + "}" 
        # Format: {V1, V2} [cite: 384]
        neigh_str = "{" + ", ".join(sorted(list(self.neighbors))) + "}" 
        return f"Name: {self.name}, initial-domain: {dom_str}, constraints: {cons_str}\nneighbors: {neigh_str}"

class Constraint:
    def __init__(self, name, scope):
        self.name = name
        self.scope = scope 

class ExtensionConstraint(Constraint):
    def __init__(self, name, scope, tuples, is_support=True):
        super().__init__(name, scope)
        self.type = "extension-supports" if is_support else "extension-conflicts"
        self.tuples = set(tuples)

class IntensionConstraint(Constraint):
    def __init__(self, name, scope, function_name):
        super().__init__(name, scope)
        self.type = "intension"
        self.definition = function_name

class CSP:
    def __init__(self, name):
        self.name = name
        self.variables = {}
        self.constraints = []

    def add_constraint(self, new_con):
        """ Normalizes multiple constraints on same scope via intersection[cite: 447]. """
        for existing in self.constraints:
            if set(v.name for v in existing.scope) == set(v.name for v in new_con.scope):
                def get_allowed(con):
                    if "supports" in con.type:
                        return con.tuples
                    # Convert conflicts to allowed tuples (supports) [cite: 447]
                    full_universe = set(itertools.product(*[v.initial_domain for v in con.scope]))
                    return full_universe - con.tuples

                # Intersection math 
                existing.tuples = get_allowed(existing).intersection(get_allowed(new_con))
                
                # FIXED: Force labeling to match original semantics [cite: 447]
                if "supports" in new_con.type or "supports" in existing.type:
                    existing.type = "extension-supports"
                else:
                    existing.type = "extension-conflicts"
                return 
        self.constraints.append(new_con)
