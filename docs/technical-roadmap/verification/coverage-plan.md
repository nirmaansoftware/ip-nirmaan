# Coverage closure

| Layer | Required cross | Negative control |
|---|---|---|
| Generator | Preset x boundary value x invalid override | Duplicate region |
| Fabric | Source x target x response x stall pattern | Misrouted ID |
| CPU | Dependency x wrap x recovery x retirement lane | Killed write |
| Memory | Dirty state x refill x invalidation | Stale refill |
| Platform | Reset phase x clock ratio x DMA ownership | Duplicate acknowledgement |

Bind each bin to a requirement and supported configuration. Report raw counts per configuration before aggregation. Keep exclusions separate from zero applicable bins. Investigate unreachable bins with covers. Every exclusion needs a reason, owner and affected preset. Repeat mandatory crosses after a parameter change.
