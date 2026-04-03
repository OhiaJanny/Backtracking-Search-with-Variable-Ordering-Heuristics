import time

class BTSolver:
    def __init__(self, csp, heuristic_type, is_static):
        # 1. Problem Pointer 
        self.csp = csp
        
        # 2. Setup Timing 
        self.time_setup = 0.0  
        
        # 3. Search Metrics (General Counters)
        self.cc = 0    
        self.nv = 0    
        self.bt = 0    
        self.cpu_time = 0.0
        
        # 4. Variable Ordering Reporting
        self.variable_ordering_heuristic = heuristic_type 
        self.var_static_dynamic = is_static
        
        # 5. Value Ordering Reporting
        self.value_ordering_heuristic = "LX"
        self.val_static_dynamic = "static"
        
        # 6. Search State Structures
        self.current_path = []
        self.assignments = {}

        # --- CORRECT ATTRIBUTE MAPPING ---
        self.current_domains = {}
        var_objects = []

        if isinstance(self.csp.variables, dict):
            var_objects = list(self.csp.variables.values())
        else:
            var_objects = list(self.csp.variables)

        for obj in var_objects:
            self.current_domains[obj] = list(obj.current_domain)
        
        # CC counting control flag
        self.count_cc = False
        
        # Solutions + metrics
        self.first_solution = None
        self.solution_count = 0
        self.first_cc = self.first_nv = self.first_bt = 0
        self.first_cpu = 0.0
        self.all_cc = self.all_nv = self.all_bt = 0
        self.all_cpu = 0.0


    # ------------------------------------------------------------------
    # (Helper) Sync domains after NC
    # ------------------------------------------------------------------
    def apply_nc_domains_from_acsolver(self, ac_current_domains):
        """
        ac_current_domains is a dict: var_name(str) -> list(values)
        from ACSolver.enforce_nc().
        """
        for var_obj in list(self.current_domains.keys()):
            vname = var_obj.name
            if vname in ac_current_domains:
                self.current_domains[var_obj] = list(ac_current_domains[vname])
                var_obj.current_domain = list(ac_current_domains[vname])


    # ------------------------------------------------------------------
    # Static Ordering
    # ------------------------------------------------------------------
    def set_static_variable_order(self):
        """Determines variable order before search begins."""
        var_objects = list(self.current_domains.keys())

        if self.variable_ordering_heuristic == "LX":
            self.current_path = sorted(var_objects, key=lambda v: v.name)

        elif self.variable_ordering_heuristic == "LD":
            self.current_path = sorted(
                var_objects,
                key=lambda v: (len(self.current_domains[v]), v.name)
            )

        elif self.variable_ordering_heuristic == "DEG":
            self.current_path = self.compute_removal_based_order(var_objects, mode="DEG")

        elif self.variable_ordering_heuristic == "DD":
            self.current_path = self.compute_removal_based_order(var_objects, mode="DD")


    def compute_removal_based_order(self, var_objects, mode="DEG"):
        """Iterative removal using neighbors (degree updates)."""
        present_vars = sorted(var_objects, key=lambda v: v.name)
        current_degrees = {v: len(v.neighbors) for v in present_vars}
        ordering = []

        while present_vars:
            if mode == "DEG":
                best_val = max(current_degrees[v] for v in present_vars)
                candidates = [v for v in present_vars if current_degrees[v] == best_val]
                chosen_var = candidates[0]
            else:
                def get_ratio(v):
                    deg = current_degrees[v]
                    return len(self.current_domains[v]) / deg if deg > 0 else float('inf')

                min_ratio = min(get_ratio(v) for v in present_vars)
                candidates = [v for v in present_vars if get_ratio(v) == min_ratio]
                chosen_var = candidates[0]

            present_vars.remove(chosen_var)
            ordering.append(chosen_var)

            # neighbors stored as names
            for neigh_name in chosen_var.neighbors:
                n_obj = None
                for obj in var_objects:
                    if obj.name == neigh_name:
                        n_obj = obj
                        break
                if n_obj is not None and n_obj in current_degrees and n_obj in present_vars:
                    current_degrees[n_obj] -= 1

            del current_degrees[chosen_var]

        return ordering


    # ------------------------------------------------------------------
    # Strict HW3 check()
    # ------------------------------------------------------------------
    def check(self, var_i, val_i, var_j, val_j):
        cons_between = []

        for con in self.csp.constraints:
            if not hasattr(con, "scope"):
                continue
            if len(con.scope) != 2:
                continue

            a, b = con.scope[0], con.scope[1]
            if (a.name == var_i.name and b.name == var_j.name) or \
               (a.name == var_j.name and b.name == var_i.name):
                cons_between.append(con)

        # Universal constraint
        if not cons_between:
            return True

        if self.count_cc:
            self.cc += 1

        for con in cons_between:

            # Extension constraint
            if hasattr(con, "tuples"):

                if con.scope[0].name == var_i.name:
                    tup = (val_i, val_j)
                else:
                    tup = (val_j, val_i)

                is_support = ("supports" in str(con.type).lower())

                if is_support:
                    if tup not in con.tuples:
                        return False
                else:
                    if tup in con.tuples:
                        return False

            # Intension constraint
            else:
                try:
                    expr = con.definition.replace(var_i.name, str(val_i)) \
                                         .replace(var_j.name, str(val_j))
                    if not eval(expr):
                        return False
                except:
                    return False

        return True


    # ------------------------------------------------------------------
    # BT Search
    # ------------------------------------------------------------------
    def solve(self):
        # Ensure ordering is built before search
        self.set_static_variable_order()

        self.nc_domains = {v: list(self.current_domains[v]) for v in self.current_domains}
        self.count_cc = True
        start_time = time.process_time()

        i = 0
        while i >= 0:
            new_i = self.bt_label(i)

            if new_i >= len(self.current_path):
                self.solution_count += 1

                if self.solution_count == 1:
                    self.first_solution = self.format_solution()
                    self.first_cc, self.first_nv, self.first_bt = self.cc, self.nv, self.bt
                    self.first_cpu = time.process_time() - start_time

                i = self.bt_unlabel(len(self.current_path) - 1)

            elif new_i > i:
                i = new_i
            else:
                i = self.bt_unlabel(i)

        self.all_cc, self.all_nv, self.all_bt = self.cc, self.nv, self.bt
        self.all_cpu = time.process_time() - start_time
        return self.first_solution


    def bt_label(self, i):
        var = self.current_path[i]
        consistent = False
        trial_values = sorted(list(self.current_domains[var]))

        for val in trial_values:
            is_consistent = True

            for h in range(i):
                past_var = self.current_path[h]
                if not self.check(var, val, past_var, self.assignments[past_var]):
                    is_consistent = False
                    break

            if is_consistent:
                self.assignments[var] = val
                self.nv += 1
                consistent = True
                break
            else:
                if val in self.current_domains[var]:
                    self.current_domains[var].remove(val)

        return i + 1 if consistent else i


    def bt_unlabel(self, i):
        self.bt += 1

        var_i = self.current_path[i]
        self.current_domains[var_i] = list(self.nc_domains[var_i])

        h = i - 1
        if h >= 0:
            var_h = self.current_path[h]
            failed_val = self.assignments[var_h]

            if failed_val in self.current_domains[var_h]:
                self.current_domains[var_h].remove(failed_val)

            del self.assignments[var_h]

        return h


    def format_solution(self):
        sol = []
        if isinstance(self.csp.variables, dict):
            for vname, vobj in self.csp.variables.items():
                sol.append(self.assignments[vobj])
        else:
            for vobj in self.csp.variables:
                sol.append(self.assignments[vobj])
        return sol


    # ------------------------------------------------------------------
    # Output (with ordering line added)
    # ------------------------------------------------------------------
    def print_results(self):
        print(f"Instance name: {self.csp.name}")
        print(f"variable-order-heuristic: {self.variable_ordering_heuristic}")
        print(f"var-static-dynamic: {self.var_static_dynamic}")
        print(f"value-ordering-heuristic: {self.value_ordering_heuristic}")
        print(f"val-static-dynamic: {self.val_static_dynamic}")

        # Print ordering for Excel extraction
        ordering_names = [v.name for v in self.current_path]
        print(f"ordering: {' '.join(ordering_names)}")

        print(f"cc: {self.first_cc}")
        print(f"nv: {self.first_nv}")
        print(f"bt: {self.first_bt}")
        print(f"cpu: {self.first_cpu:.3f}")

        if self.first_solution:
            print(f"First solution: {' '.join(map(str, self.first_solution))}")
        else:
            print("First solution: No solution found")

        print(f"all-sol cc: {self.all_cc}")
        print(f"all-sol nv: {self.all_nv}")
        print(f"all-sol bt: {self.all_bt}")
        print(f"all-sol cpu: {self.all_cpu:.3f}")
        print(f"Number of solutiosn: {self.solution_count}")
