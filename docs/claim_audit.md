# QPIC claim audit

Checked against the qga spine: `qga/README.md` (claim table), `qga/notes/spine/spine.md` §1 and §4.1, and `qga/notes/open_problems.md` (OP5). No Model was promoted. No formula was changed.

| Claim | Label | Spine reference |
| --- | --- | --- |
| Inscribed radius 1 and circumscribed radius √3 | Theorem | Classical cube geometry (space diagonal). qga Theorem means geometry or arithmetic already on the spine (`notes/spine/spine.md` §1). Not a flux construction. |
| The Hurwitz unit group has 24 elements | Theorem | `notes/spine/spine.md` §1 and §4.1; `book/03_gauged_hopf_lattice.md` §3.1. Listing order in `flux_hopf_lib` is a software fact, not this cardinality. |
| The Hopf map sends \(S^3\) to \(S^2\) | Theorem | `notes/spine/spine.md` §1 (classical Hopf map, fibers, Hopf invariant 1). The stereographic sampler is the library's code, not an extra theorem. |
| Pic radial formula: outer √3, inner 1, divide by `max(‖diff‖, 1e-6)`, then mean row norm | Software fact | What `ShellCube` in pic v10.2 returns. qga: a software fact is what current code returns. |
| `(56 * 12.5) / 2π` equals `wg_from_base(350)` | Software fact | `flux_hopf_lib` 0.3.1 defaults `DEFAULT_MAX_DEPTH` and `DEFAULT_TWIST_RATE`. The match is arithmetic of those defaults. |
| `W_G_LOCK = 111.408` is a rounded print, not the acceptance target | Software fact | `flux_hopf_lib.constants.W_G_LOCK`. |
| `encode_shard` / `decode_shard` do not recover the original bytes | Software fact | `flux_hopf_lib` quaternion codec, re-exported by vqc_proto. |
| Ring schedule `(24, 21, 18, 15, 12, 9, 6, 3)` | Software fact | `RingConeChain.RING_SIZES` in pic / qvpic v10.2. |
| Fibers are resampled at 64 points | Software fact | This prototype's `N_POINTS`. |
| `350/π` as a physical signature | Hypothesis | qga README claim table; `notes/open_problems.md` OP5. The campaign does not make it a theorem. QPIC only recomputes the number. |
| Braiding window `[0, 1)` | Model | qga Model: a construction that uses the spine. Not a topological constraint from pic. |
| Fiber step `2π / ring_size` | Model | Same. Prototype parameter in `config.FIBER_STEP`. |
| Genesis fiber base `(η, ξ₁) = (0.5, 0.0)` | Model | Same. Not a theorem of the Hopf fibration. |
| Acceptance keeps the genesis winding parameters | Model | Policy in `claims.py`. The numeric equality those parameters produce stays a software fact. |
| Fork choice is the longest continuous chain | Model | Node policy. Not a theorem. |
| Linking continuity: after genesis, recomputed linking equals the parent's stored linking; genesis linking is `None` | Model | The discrete Gauss sum is the library helper. The requirement that the number stay constant along the chain is a prototype rule, not a theorem about linking. |
| OAM ramp `exp(i l θ)` before `encode_shard` | Model | qga README: OAM tiles are not a step on the theorem spine. `validate` does not read the ramp. |

Checked and left unlabeled, because they are mechanisms rather than claims: JSON storage, in-process gossip, and shard chunking. Flux composition is not implemented.

## Gate

Reference tag: `v0.1.0-ref` at `3d4c8c3`.

Any future Model, including the braiding window, the fiber step, the fork rule, or a new one, must be added to this table before code. Do not promote a Model. Sockets, real OAM, and flux composition stay outside this reference.
