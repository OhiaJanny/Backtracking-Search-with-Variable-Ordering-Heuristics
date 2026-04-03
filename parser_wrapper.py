import problem_parser
from csp import CSP, Variable, ExtensionConstraint, IntensionConstraint

class ArgsProxy:
    def __init__(self, filepath):
        self.f = filepath
        self.pi = False 

def load_csp_instance(filepath):
    args = ArgsProxy(filepath)
    simon_instance = problem_parser.main(args)
    csp = CSP(simon_instance.name or filepath)

    # 1. Variables [cite: 334]
    for v_name, v_obj in simon_instance.variables.items():
        domain_values = simon_instance.domains[v_obj.initial_domain].values
        csp.variables[v_name] = Variable(v_name, domain_values)

    # 2. Constraints [cite: 340, 396]
    for c_name, c_obj in simon_instance.constraints.items():
        scope = [csp.variables[name] for name in c_obj.variables]
        reference = c_obj.reference
        
        if reference in simon_instance.relations:
            rel = simon_instance.relations[reference]
            # FIX: Flexible check to catch 'support' or 'supports' [cite: 342]
            semantics = str(rel.semantics).lower().strip()
            is_support = ("support" in semantics) 
            new_con = ExtensionConstraint(c_name, scope, rel.pairs, is_support)
        elif reference in simon_instance.predicates:
            pred = simon_instance.predicates[reference]
            func_str = pred.function_str
            
            # Map placeholders (X0, X1, etc.) to actual variable names [cite: 355]
            for i, var_obj in enumerate(scope):
                placeholder = f"X{i}"
                if placeholder in func_str:
                    func_str = func_str.replace(placeholder, var_obj.name)
            
            new_con = IntensionConstraint(c_name, scope, func_str)
        else:
            continue
            
        csp.add_constraint(new_con)
        
        # 3. Link neighbors and constraints to variables [cite: 338, 339]
        for var in scope:
            var.constraints.append(new_con)
            for neighbor in scope:
                if neighbor != var:
                    var.neighbors.add(neighbor.name)
                    
    return csp
