
"""
Production architecture contract.

Coordinator / quota allocator:
- store global policy and logical quota epochs in a strongly consistent store
- allocate finite credits whose sum is <= the global limit for each accounting interval
- issue monotonically increasing fencing epoch/version
- persist allocations and consumption reports
- never accept a stale-epoch mutation

Regional limiter:
- persist current lease, consumed credits, epoch, policy ID
- use a monotonic process clock only for local operational timers/refresh attempts
- DO NOT derive global correctness from UTC/local wall-clock boundaries
- each accepted request atomically consumes local leased credits
- after coordination loss, continue until the existing escrow quota is exhausted
- when exhausted, reject/degrade; never grant itself a fresh global quota
- on restart, restore consumed count; never reset a partially spent lease

Rebalancing:
- allocate a minimum guaranteed floor to each healthy region
- distribute remaining credits using recent demand with smoothing/hysteresis
- do not reclaim credits from an unreachable region until their lease/accounting interval is safely
  fenced out; otherwise both the old and new owner can spend the same capacity
- for very strict/high-value operations, use synchronous globally serialized admission rather than
  this availability-oriented leased mode

Durability:
Use PostgreSQL/Spanner/etcd/consensus KV etc. for coordinator state and a durable regional state store.
Atomic local decrement can be Redis Lua, database CAS, or in-process only if a single durable worker
owns the shard.

Observability:
- epoch/policy version
- allocated, consumed, denied per region
- coordinator connectivity age
- region in NORMAL / PARTITION_ESCROW / EXHAUSTED
- clock offset as telemetry only
- unused stranded credits
- allocation fairness
"""
