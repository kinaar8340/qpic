**QPIC** — Quaternionic Persistent Identity Chain

Minimal Python reference prototype. Ledger state is a RingConeChain of ShellCube layers. A layer is accepted only after invariants are recomputed. No signatures, hashing, networking, or persistence.

Primary sources: [`flux_hopf_lib`](https://github.com/qga-lab/flux_hopf_lib) 0.3.1, transcribed formulas from [`pic`](https://github.com/kinaar8340/pic)/[`qvpic`](https://github.com/kinaar8340/qvpic), claim discipline from [`qga`](https://github.com/qga-lab/qga).

## Status
Reference prototype (commit `ffee4af`).  
`python -m pytest -q` — 20 passed.

## Invariants (recomputed)
- Radial differential: pic formula (outer √3, inner 1, normalize). Norm must be 1.0000.
- Winding: `(max_depth * twist_rate) / 2π` with pic defaults 56 / 12.5 ≡ `wg_from_base(350)`. Equality is a software fact of those defaults. 350/π as physics remains Hypothesis.
- Braiding phase: pic qmul wrap via `flux_hopf_lib`. Window `[0, 1)` is Model for this prototype.
- Linking: `linking_number_pair`. Genesis stores `None`. Later layers must match parent.

Payload uses `flux_hopf_lib.quaternion.encode_shard` (same codec re-exported by vqc_proto). Decode is not part of consensus.

## Layout
```
src/qpic/   invariants, encode, block, chain, node, claims
tests/      20 tests (cone, broken shell, winding, linking, shard, forks)
```

## Install & test
```bash
pip install -e .
python -m pytest -q
```

## Roadmap
1. Persistent storage of validated chains.
2. Minimal peer protocol (block gossip + tip exchange).
3. Explicit Model parameters for braiding window and fiber step (config, not hard-coded).
4. Optional OAM-style payload path (still outside consensus).
5. Rust invariant checker (pin against `flux_hopf_lib` fixtures).
6. Claim audit against `qga` spine (no promotion of Models).

Geometry and arithmetic stay theorems. Dynamics stay models.
