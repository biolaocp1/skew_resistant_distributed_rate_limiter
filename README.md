# Skew-Resistant Distributed Rate Limiter

A reference distributed limiter for multiple regions where wall clocks cannot be trusted closely.

## Core idea: capacity escrow, not synchronized clock windows

A strongly consistent coordinator creates a logical quota epoch and divides the global limit into
finite regional credits. The sum of those credits never exceeds the global limit.

Regional requests consume only their local leased credits. Regional wall-clock time is not used to
decide whether a quota window rolled over, so +5 s or -5 s clock skew cannot manufacture a fresh
quota.

## Coordination loss

A disconnected region does **not** block immediately. It keeps serving from the credits already
reserved to it.

When those credits are exhausted, it fails short until coordination returns. It never grants itself
the full global quota.

This trades some availability/throughput for a hard ceiling:
- no fail-open multiplier under partition
- no total outage the instant coordination disappears
- some capacity can be stranded in an unreachable low-demand region

## Fencing and healing

Every lease has a monotonically increasing epoch. Stale reports or stale leases cannot overwrite a
newer allocation.

After healing:
1. report the region's spent credits
2. reconcile telemetry
3. install a newer lease if available
4. resume normal allocation

Production systems must persist regional `used` state so a restart cannot reset a half-consumed
lease.

## Fairness

Each region gets a guaranteed floor, then remaining credits are demand-weighted. Production should
smooth demand and add hysteresis so allocations do not ping-pong between regions.

## Test campaign

The large controlled campaign runs 3,000 scenarios × 240 operations = **720,000 operations** with:
- random clock offsets from roughly -5 s to +5 s
- partial partitions and healing
- skewed regional demand
- lease exhaustion
- reconnect/fencing behavior
- fairness checks

The principal safety invariants are:
- regional consumption <= its leased quota
- sum of issued quota == global limit
- total accepted traffic <= global limit within the logical accounting interval
- stale epoch mutations are rejected
- partitioned regions can continue serving while escrow remains
- clock skew does not affect admission correctness

## Important production tradeoff

This escrow design is appropriate when you need bounded global accuracy plus regional availability.
If a particular operation absolutely requires strict, instantaneous global serialization, route that
operation through a consensus-backed synchronous admission path instead.

The bundled implementation is a controlled reference model, not proof about an existing production
limiter.
