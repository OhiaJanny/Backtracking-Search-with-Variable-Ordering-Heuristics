import argparse
import time
import os

from parser_wrapper import load_csp_instance
from ac_solver import ACSolver
from bt_solver import BTSolver

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-s", required=True, choices=["BT"], help="Search type (BT)")
    parser.add_argument("-u", required=True, choices=["LX", "LD", "DEG", "DD"], help="Variable ordering heuristic")
    parser.add_argument("-f", required=True, help="Path to CSP instance xml")
    args = parser.parse_args()

    # 1. Setup Phase: Load and Initialize
    t_setup_start = time.process_time()
    problem = load_csp_instance(args.f)

    # Run NC using Homework 2 solver (NC only)
    nc_solver = ACSolver(problem)
    nc_ok = nc_solver.enforce_nc()

    # Create BT solver
    solver = BTSolver(problem, args.u, "static")
    solver.time_setup = time.process_time() - t_setup_start

    # If NC pruned domains, copy them into BTSolver domains
    if nc_ok:
        solver.apply_nc_domains_from_acsolver(nc_solver.current_domains)

    # Compute static ordering AFTER NC
    solver.set_static_variable_order()

    # 2. Working Phase: BT Search
    solver.solve()

    # 3. Output Phase: Format for Web Grader
    solver.print_results()

if __name__ == "__main__":
    main()
