**QPIC** — Quaternionic Persistent Identity Chain

![Quaternionic Persistent Identity Chain](qpic_bg1.jpg)

Minimal Python reference prototype. Ledger state is a RingConeChain of ShellCube layers. A layer is accepted only after invariants are recomputed. No signatures, hashing, or networking.

Primary sources: [`flux_hopf_lib`](https://github.com/qga-lab/flux_hopf_lib) 0.3.1, transcribed formulas from [`pic`](https://github.com/kinaar8340/pic)/[`qvpic`](https://github.com/kinaar8340/qvpic), claim discipline from [`qga`](https://github.com/qga-lab/qga).

## Status
Reference prototype (commit `ffee4af`).  
`python -m pytest -q` — 32 passed.
Persistent storage (JSON) of validated chains.
In-process peer gossip (no sockets).
Optional OAM-style payload (outside consensus).
Rust invariant checker (fixtures).
Claim audit against qga spine.

## Invariants (recomputed)
- Radial differential: pic formula (outer √3, inner 1, normalize). Norm must be 1.0000.
- Winding: `(max_depth * twist_rate) / 2π` with pic defaults 56 / 12.5 ≡ `wg_from_base(350)`. Equality is a software fact of those defaults. 350/π as physics remains Hypothesis.
- Braiding phase: pic qmul wrap via `flux_hopf_lib`. Window `[0, 1)` is Model for this prototype.
- Linking: `linking_number_pair`. Genesis stores `None`. Later layers must match parent.

Payload uses `flux_hopf_lib.quaternion.encode_shard` (same codec re-exported by vqc_proto). Decode is not part of consensus.

## Layout
```
src/qpic/   invariants, encode, block, chain, node, peer, claims, config, storage
crates/qpic-invariants/   radial norm, winding, braiding phase, linking
tests/      cone, broken shell, winding, linking, shard, forks, JSON load/save, gossip
```

## Install & test
```bash
pip install -e .
python -m pytest -q
cargo test
```

Geometry and arithmetic stay theorems. Dynamics stay models.
