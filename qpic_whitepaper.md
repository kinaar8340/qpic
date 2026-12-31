**QPIC: Quaternionic Persistent Identity Chain**  
*Whitepaper draft (technical core only)*

### Executive Summary
QPIC makes the topological identity machinery of the QGA/VQC stack (`qga`, `flux_hopf_lib`, `qvpic`/`pic`) the ledger itself. State is a RingConeChain of quaternion-encoded Hopf fiber braids. Validity is equality of invariants (winding, linking, ShellCube radial differential). Consensus is recomputation of those invariants. Security is topological rather than discrete-log or hash-based, providing quantum resistance by geometry. Blocks are flux deposits on a gauged Hopf lattice; forks are rejected when invariants break. It is the minimal chain that turns existing persistent-identity conduits into a distributed ledger.

### Abstract
QPIC is a blockchain whose state and consensus are enforced by topological invariants of a gauged Hopf lattice and RingConeChain geometry. Addresses, transactions, and block validity are quaternion-encoded fiber braids whose winding, linking, and ShellCube radial differentials must match. Security is topological rather than discrete-log. Primary sources: `qga`, `flux_hopf_lib`, `qvpic`/`pic`, VQC stack.

### 1. Motivation
Classical chains rely on hash or elliptic-curve hardness. QPIC replaces both with the persistent-identity machinery already present in the QGA/VQC ecosystem: global topological features (winding, braiding phase, ShellCube differential) as the single source of truth.

### 2. Core Objects
- **Quaternion shards**: unit quaternions on \(S^3\) (Hurwitz order) carrying payload (from `flux_hopf_lib` / VQC encoding).  
- **Hopf fiber**: each transaction is a discrete fiber segment; linking number with prior fiber is an invariant.  
- **RingConeChain / ShellCube**: hierarchical double-cone (24→3) with inscribed/circumscribed radial differential (r=1, R=√3) that closes the zero-point system. Winding ≈ 111.41 is the chain invariant.  
- **Flux deposit**: block = accumulated flux on the gauged lattice; composition follows flywheel rules (QGA models).

### 3. State Transition
A valid block is a new ShellCube layer whose:
1. braiding phase with the previous layer lies in the stable toroidal window,  
2. winding number is preserved (or evolves by a known lattice rule),  
3. radial differential remains 1.0000.  

Any deviation is rejected. No separate signature scheme.

### 4. Consensus
Nodes recompute the topological invariants of the proposed RingConeChain extension. Agreement is equality of the invariants (winding, linking, ShellCube norm). Fork choice is the longest chain whose invariants remain continuous with genesis. Finality is topological: once the braid is closed, the invariants cannot be altered without breaking global consistency.

### 5. Identity & Quantum Resistance
Persistent identity is the same conduit used in `qvpic`/`pic`. Private material is the continuous helical parameters + discrete Hurwitz units; public address is the set of invariants. Quantum algorithms that break discrete log or factoring do not compute or forge the topological linking and winding numbers of a closed Hopf braid. Resistance is geometric.

### 6. Implementation Details
Core is a direct lift of existing code.

- **Math primitives**: Import `flux_hopf_lib` (v0.3.1+) for quaternion multiply/normalize, Hopf map, Hurwitz 24 units, and flux lattice gauges. All fiber and linking calculations use its SoT functions.  
- **Chain structure**: Reuse RingConeChain + ShellCube from `pic`/`qvpic` (v10.2). Each block appends one hierarchical double-cone layer (24→3 rings). Radial differential is computed exactly as in the ShellCube path (inscribed r=1, circumscribed R=√3); target remains 1.0000. Winding and braiding phase are extracted via the same qmul-based invariants already used for identity persistence.  
- **Encoding**: Payload shards follow the VQC quaternion path (`vqc_proto` / `vqc_sims_public`). Optional OAM-style helical modulation can be added for density; decoding reuses the existing ICA/QEC recovery steps only for payload, not for consensus.  
- **Validation loop**: Node receives proposed layer → recomputes winding, linking number with prior fiber, braiding phase, and ShellCube differential using `flux_hopf_lib` + RingConeChain methods → accepts only if all three match the required window and prior-chain continuity.  
- **Genesis & storage**: Genesis is a closed zero-point ShellCube. Subsequent layers are stored as quaternion sequences + invariant checksums. No separate Merkle tree; the RingConeChain topology itself is the commitment.  
- **Claim discipline**: Geometry and arithmetic stay theorems (per `qga`). All dynamics (flux composition, exact winding evolution rules) remain labeled Models.  
- **Language**: Python reference using the existing pedagogical and conduit libraries; Rust port of the invariant checker can follow `qga_engine` math crates if needed.

### 7. Conclusion
QPIC is the minimal blockchain that makes the existing QGA/VQC topological identity machinery the ledger itself. State is the braid; validity is the invariant; security is the topology.
