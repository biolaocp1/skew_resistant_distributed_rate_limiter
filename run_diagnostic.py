
import json
from pathlib import Path
from rlimit.core import *
out=Path("diagnostic_output");out.mkdir(exist_ok=True)
normal=simulate({"us":0,"eu":2500,"ap":-1800,"sa":5000})
partition=simulate({"us":-5000,"eu":5000,"ap":2300,"sa":-3100},"eu")
chaos=chaos_campaign()
clock=compare_clock_based_failure()
restart=restart_recovery_demo()
report={
 "evidence_mode":"controlled_clock_skew_partition_rate_limiter_fixture",
 "actual_production_limiter_exercised":False,
 "normal_skew":normal,"partition":partition,"chaos":chaos,
 "clock_based_failure_demo":clock,"restart_recovery":restart,
 "architecture":{
   "correctness_clock":"coordinator logical window + quota lease; regional wall clocks not used",
   "partition_behavior":"continue serving only from preallocated escrow quota; stop when exhausted",
   "recovery":"report usage, reject stale epochs, install newer fenced lease",
   "fairness":"guaranteed regional floor plus demand-weighted remaining quota",
   "availability_tradeoff":"partitioned region may fail short after consuming its escrow, but never fails open"
 },
 "interpretation":"Controlled reference model. Production requires durable coordinator state and persistent regional lease/usage accounting."
}
(out/"rate_limiter_report.json").write_text(json.dumps(report,indent=2))
print(json.dumps({
 "normal_total_allowed":normal["total_allowed"],
 "partition_total_allowed":partition["total_allowed"],
 "partition_region_allowed":partition["allowed"].get("eu",0),
 "chaos":chaos,"clock_based_failure_demo":clock,"restart_recovery":restart
},indent=2))
