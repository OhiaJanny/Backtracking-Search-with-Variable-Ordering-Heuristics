CSCE 821: Homework 3 – Backtracking Search with Variable Ordering Heuristics

Author: Jane Ohia
Date: February 23, 2026
Environment: Tested on UNL HCC Swan Cluster and nuros.unl.edu (Python 3.9)



1. Summary of Progress
Backtracking Search Infrastructure


Successfully implemented a complete Prosser-style iterative backtracking solver supporting:

Iterative bt_label / bt_unlabel

Proper domain restoration

Assignment tracking

Backtrack counting

Constraint check accounting (cc)

Node visit counting (nv)

CPU timing

The solver fully supports:

First-solution reporting

All-solution enumeration

Strict constraint-check accounting as required by Homework 3

Node Consistency Preprocessing

Node Consistency (NC) is enforced prior to search using the Homework 2 AC infrastructure.

NC ensures:

Unary constraints are applied before search

Domains are filtered safely

Benchmark behavior matches assignment specification

This step was essential for correctness on structured instances such as:

Zebra puzzle variants

Australia map coloring

Large queens instances

Variable Ordering Heuristics Implemented

The solver supports all required static variable-ordering heuristics:

1. id-var-st

Lexicographic ordering by variable name.

2. ld-var-st

Least-domain first ordering (static).

3. deg-var-st

Maximum degree heuristic computed statically via iterative removal.

4. ddr-var-st

Domain-degree ratio heuristic
(min |D(v)| / degree(v)) with iterative degree updates.

Each ordering is computed once before search begins, consistent with static heuristic requirements.

Constraint Checking Semantics (Strict HW3 Rules)

The check() function follows Homework 3 specifications exactly:

Universal constraints do NOT increment cc.

If one or more constraints exist between two variables:

cc is incremented exactly once.

All constraints on that scope must be satisfied.

Supports vs. conflicts handled correctly.

Intension constraints evaluated using expression substitution.

Only binary constraints are considered during search.

Performance Metrics Collected

The solver records:

cc — constraint checks

nv — node visits (value assignments)

bt — backtracks

cpu — CPU time

For both:

First solution

All solutions

Output format matches Homework 3 specification exactly.



2. Test Cases Validated


The solver was tested on the following benchmark instances:

Queens Problems

3queens-conflicts.xml

3queens-intension.xml

4queens-conflicts.xml

4queens-supports.xml

5queens-intension.xml

6queens-conflicts.xml

6queens-intension.xml

Graph / Coloring Problems

ColAustralia-conflicts.xml

ColAustralia-intension.xml

ColK4-conflicts.xml

Linear / Ordering Problems

chain4-conflicts.xml

random.xml

Zebra Puzzle Variants

zebra-extension.xml

zebra-intension-binary.xml

zebra-intension-nonbinary.xml

zebra-supports2.xml

All instances were verified across all four static ordering heuristics.



3. Ordering Evaluation


A benchmarking script (bt_ordering.sh) was implemented to:

Run all CSP instances

Apply NC preprocessing

Compute static orderings for:

id-var-st

ld-var-st

deg-var-st

ddr-var-st

Export results to Excel-compatible CSV format

The output layout matches the professor’s required spreadsheet structure:

Each instance spans four heuristic columns

Optional blank separator columns added for clarity

Orderings printed row-wise by variable position

This ensures direct grading compatibility.



4. Challenges and Clarifications
Static vs Dynamic Heuristics


Homework 3 required static heuristics only.

Care was taken to:

Compute orderings once before search

Avoid recomputing domains during search

Preserve NC-filtered domains

Degree-Based Ordering

For DEG and DDR:

Degrees are updated iteratively as variables are removed.

Neighbor tracking is performed using the HW2 CSP structure.

Careful synchronization was required because neighbors are stored as names rather than direct object references.

Constraint Check Accounting

One of the most subtle aspects was correct cc counting:

No increment for universal constraints.

Exactly one increment per constraint pair evaluation.

No double counting across multiple constraints.

This was verified carefully against sample traces.

Zebra Instances

Some Zebra variants include non-binary constraints.

The search engine only evaluates binary constraints during backtracking, consistent with assignment specification.

Non-binary constraints are handled during NC preprocessing.



5. Files
Core Files

bt_solver.py
Implements backtracking search, heuristics, constraint checking, metrics tracking, and formatted output.

main.py
Entry point. Handles argument parsing, NC invocation, solver execution, and formatted printing.

bash bt_search.sh
Generates Excel-compatible searching sheet across all heuristics and instances.

bt_ordering.sh
Generates Excel-compatible ordering sheet across all heuristics and instances.



Reused from Homework 2

ac_solver.py
Used for NC preprocessing.

csp.py, parser_wrapper.py, problem_parser.py, intension_parser.py
Unmodified from Homework 1/2 as required.


6. Execution Instructions

Setup and Permissions
cd csce421_821/janeohia_homework3      # HCC
cd csce421_821 janeohia_homework3      # Nuros

chmod 700 .
make clean
make

Running Backtracking Search
./runProgram.sh -s BT -u LX -f 4queens-conflicts.xml
./runProgram.sh -s BT -u LD -f zebra-extension.xml
./runProgram.sh -s BT -u DEG -f ColAustralia-conflicts.xml
./runProgram.sh -s BT -u DD -f 6queens-conflicts.xml


Generating Ordering Spreadsheet

bash bt_search.sh
This produces:
benchmark_hw3.csv

bash bt_ordering.sh
This produces:
ordering_hw3.csv
formatted for Excel submission.


7. Sample Output

Instance name: 4q-conflicts
variable-order-heuristic: LX
var-static-dynamic: static
value-ordering-heuristic: LX
val-static-dynamic: static
cc: 36
nv: 8
bt: 4
cpu: 0.000
First solution: 2 4 1 3
all-sol cc: 78
all-sol nv: 16
all-sol bt: 15
all-sol cpu: 0.001
Number of solutiosn: 2

8. Acknowledgments

This project builds upon the XCSP 2.1 parsing framework provided by Simon Schoenbeck.

Algorithmic structure follows:

Prosser-style backtracking

Variable-ordering heuristics from Foundations of Constraint Processing

Homework 3 specification for strict constraint-check accounting
