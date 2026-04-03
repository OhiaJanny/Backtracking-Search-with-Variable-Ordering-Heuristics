#!/bin/bash

echo "Id,Name,\
LX_cc,LX_nv,LX_bt,LX_cpu,LX_allcc,LX_allnv,LX_allbt,LX_allcpu,LX_solutions,\
,\
LD_cc,LD_nv,LD_bt,LD_cpu,LD_allcc,LD_allnv,LD_allbt,LD_allcpu,LD_solutions,\
,\
DEG_cc,DEG_nv,DEG_bt,DEG_cpu,DEG_allcc,DEG_allnv,DEG_allbt,DEG_allcpu,DEG_solutions,\
,\
DD_cc,DD_nv,DD_bt,DD_cpu,DD_allcc,DD_allnv,DD_allbt,DD_allcpu,DD_solutions" \
> benchmark_hw3.csv

id=1

for file in *.xml; do
  echo "Processing: $file"

  # ---------- LX ----------
  out_lx=$(./runProgram.sh -s BT -u LX -f "$file" 2>/dev/null)
  if [ $? -ne 0 ] || [ -z "$out_lx" ]; then
    echo "Skipping (parser/solver crash): $file"
    continue
  fi

  name=$(echo "$out_lx" | grep "Instance name" | cut -d':' -f2 | xargs)

  lx_cc=$(echo "$out_lx" | grep "^cc:" | awk '{print $2}')
  lx_nv=$(echo "$out_lx" | grep "^nv:" | awk '{print $2}')
  lx_bt=$(echo "$out_lx" | grep "^bt:" | awk '{print $2}')
  lx_cpu=$(echo "$out_lx" | grep "^cpu:" | awk '{print $2}')
  lx_allcc=$(echo "$out_lx" | grep "all-sol cc:" | awk '{print $3}')
  lx_allnv=$(echo "$out_lx" | grep "all-sol nv:" | awk '{print $3}')
  lx_allbt=$(echo "$out_lx" | grep "all-sol bt:" | awk '{print $3}')
  lx_allcpu=$(echo "$out_lx" | grep "all-sol cpu:" | awk '{print $3}')
  lx_sol=$(echo "$out_lx" | grep "Number of solutiosn:" | awk '{print $4}')

  # ---------- LD ----------
  out_ld=$(./runProgram.sh -s BT -u LD -f "$file" 2>/dev/null)
  ld_cc=$(echo "$out_ld" | grep "^cc:" | awk '{print $2}')
  ld_nv=$(echo "$out_ld" | grep "^nv:" | awk '{print $2}')
  ld_bt=$(echo "$out_ld" | grep "^bt:" | awk '{print $2}')
  ld_cpu=$(echo "$out_ld" | grep "^cpu:" | awk '{print $2}')
  ld_allcc=$(echo "$out_ld" | grep "all-sol cc:" | awk '{print $3}')
  ld_allnv=$(echo "$out_ld" | grep "all-sol nv:" | awk '{print $3}')
  ld_allbt=$(echo "$out_ld" | grep "all-sol bt:" | awk '{print $3}')
  ld_allcpu=$(echo "$out_ld" | grep "all-sol cpu:" | awk '{print $3}')
  ld_sol=$(echo "$out_ld" | grep "Number of solutiosn:" | awk '{print $4}')

  # ---------- DEG ----------
  out_deg=$(./runProgram.sh -s BT -u DEG -f "$file" 2>/dev/null)
  deg_cc=$(echo "$out_deg" | grep "^cc:" | awk '{print $2}')
  deg_nv=$(echo "$out_deg" | grep "^nv:" | awk '{print $2}')
  deg_bt=$(echo "$out_deg" | grep "^bt:" | awk '{print $2}')
  deg_cpu=$(echo "$out_deg" | grep "^cpu:" | awk '{print $2}')
  deg_allcc=$(echo "$out_deg" | grep "all-sol cc:" | awk '{print $3}')
  deg_allnv=$(echo "$out_deg" | grep "all-sol nv:" | awk '{print $3}')
  deg_allbt=$(echo "$out_deg" | grep "all-sol bt:" | awk '{print $3}')
  deg_allcpu=$(echo "$out_deg" | grep "all-sol cpu:" | awk '{print $3}')
  deg_sol=$(echo "$out_deg" | grep "Number of solutiosn:" | awk '{print $4}')

  # ---------- DD ----------
  out_dd=$(./runProgram.sh -s BT -u DD -f "$file" 2>/dev/null)
  dd_cc=$(echo "$out_dd" | grep "^cc:" | awk '{print $2}')
  dd_nv=$(echo "$out_dd" | grep "^nv:" | awk '{print $2}')
  dd_bt=$(echo "$out_dd" | grep "^bt:" | awk '{print $2}')
  dd_cpu=$(echo "$out_dd" | grep "^cpu:" | awk '{print $2}')
  dd_allcc=$(echo "$out_dd" | grep "all-sol cc:" | awk '{print $3}')
  dd_allnv=$(echo "$out_dd" | grep "all-sol nv:" | awk '{print $3}')
  dd_allbt=$(echo "$out_dd" | grep "all-sol bt:" | awk '{print $3}')
  dd_allcpu=$(echo "$out_dd" | grep "all-sol cpu:" | awk '{print $3}')
  dd_sol=$(echo "$out_dd" | grep "Number of solutiosn:" | awk '{print $4}')

  echo "$id,$name,\
$lx_cc,$lx_nv,$lx_bt,$lx_cpu,$lx_allcc,$lx_allnv,$lx_allbt,$lx_allcpu,$lx_sol,\
,\
$ld_cc,$ld_nv,$ld_bt,$ld_cpu,$ld_allcc,$ld_allnv,$ld_allbt,$ld_allcpu,$ld_sol,\
,\
$deg_cc,$deg_nv,$deg_bt,$deg_cpu,$deg_allcc,$deg_allnv,$deg_allbt,$deg_allcpu,$deg_sol,\
,\
$dd_cc,$dd_nv,$dd_bt,$dd_cpu,$dd_allcc,$dd_allnv,$dd_allbt,$dd_allcpu,$dd_sol" \
>> benchmark_hw3.csv

  ((id++))
done

echo "Benchmark completed. Output written to benchmark_hw3.csv"
