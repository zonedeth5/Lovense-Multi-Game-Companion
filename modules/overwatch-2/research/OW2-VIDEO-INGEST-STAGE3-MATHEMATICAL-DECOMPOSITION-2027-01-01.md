# OW2 Video Ingestion — Atomic Read Map Stage 3 Mathematical Decomposition

**Date:** 2027-01-01  
**Task:** TASK-OW2-VIDEO-INGEST-001  
**Milestone:** M-OW2-VI-003 — independent synthetic frame-boundary oracle  
**Pointer:** OW2-PTR-TASK-OW2-VIDEO-INGEST-001  
**Stage:** Atomic Read Map Stage 3 of 9 — Mathematical decomposition  
**Disposition:** DESIGN DERIVATION COMPLETE / PROVISIONAL / NOT IMPLEMENTED / NOT TESTED

## 1. Scope and lineage

This report formalizes the source-frame identity, rational presentation-time coordinate, ordinal partition, and physical-chunk correspondence needed by M-OW2-VI-003. It does not implement a decoder/oracle, change the candidate branch, alter the canonical schema, close a checklist item, or validate media.

Inputs inspected:

- Formal definitions register v0.1, blob `5d4b23d685fe36715844ef52bd4b6e12cc1768f9`.
- Existing Stage 9 Step 2 ordinal-ownership proposal, blob `887221a887fed83517669f101a72dfba9d1dc409`.
- Candidate branch HEAD `17447306f7fe703667bf4adb4aee7127429d4d50`.
- Candidate pipeline blob `cb247f1bef7771f0fa337bc691cdf4a620329995`.
- Candidate integration test blob `f9801821f643211601cd2a817c307e67a0d45288`.
- Candidate workflow blob `c3e3d6db2ccb33eb7b13c53dd459d8d0a0e77509`.
- Historical synthetic E2E Actions run `50481571970`, artifact `17306399012`, digest `d03ffbea8e67b05e3be3b5f5fa0b5f29d4271f57ac106aaf89678b7eca164cd5`; historical only, not rerun.

Existing definitions are retained: DEF-TIME-001, DEF-FRAME-001, DEF-MAP-001, DEF-CHUNK-001, INV-TIME-001, INV-CTX-001 and the Stage 9 Step 2 equal-PTS group and segment rules. This report is a crosswalk/derivation for the independent oracle, not a replacement for those provisional definitions.

## 2. Domains and variables

For one immutable timestamp-map revision (m), stream (v), and presentation segment (s), let:

- (R_{m,v,s}) be the sequence of decoder outputs assigned to the segment under the pinned decoder/toolchain and presentation-order policy.
- (N_s) be the number of eligible frames in that segment.
- (D_s = [a_s,b_s) cap mathbb{Z}) be its eligible frame-ordinal domain, with (N_s=b_s-a_s).
- (f_i) be the eligible frame at ordinal (iin D_s).
- (d_i) be its decoder-output index within the timestamp-map revision.
- (p_iinmathbb{Z}) be its signed source PTS when present.
- (	au_i=n_i/q_iinmathbb{Q}_{>0}) be its declared rational time base, with positive integer numerator and denominator.
- (t_i=p_i	au_i=p_i n_i/q_iinmathbb{Q}) be its exact presentation-time coordinate when both PTS and time base are valid.
- (I_{s,j}=[u_{s,j},w_{s,j})) be the primary ordinal interval assigned to chunk (j) in segment (s).
- (C_{s,j}) be the decoded frame observations physically present in physical chunk (j).
- (mu_{s,j}) be an independently evidenced correspondence relation from observations in (C_{s,j}) to source-frame ordinals in (D_s). It may be partial or ambiguous; do not manufacture a total mapping from timestamps alone.

A source frame's logical identity remains ((m,v,d_i)). The ordinal is a map-scoped ownership coordinate, not a content hash and not a substitute for source identity.

## 3. Exact rational time

For a valid timestamp pair:

[
t_i = p_i \frac{n_i}{q_i}
]

Comparisons across different rational time bases must be exact. For positive denominators, compare:

[
t_i < t_k
\iff
p_i n_i q_k < p_k n_k q_i
]

No floating-point conversion is required for ordering or equality. If normalized rational arithmetic is used, preserve the original integer PTS and original rational time base alongside the normalized coordinate.

Consequences:

1. Signed negative PTS is valid; do not cast to unsigned or shift the origin implicitly.
2. Equal PTS values are not equal frame identities. Distinct decoder outputs may share one presentation timestamp.
3. VFR means ordinal increments do not imply a constant time increment. Do not infer (t_i) from (i/FPS).
4. A missing PTS or invalid/unset time base makes (t_i) unavailable. It does not justify substituting DTS or a nominal-FPS estimate.
5. A time-base change must be represented by the immutable map/segment interpretation; do not compare raw PTS integers across time bases.

## 4. Primary ownership as an exact partition

For each segment (s), the chunk intervals must form an ordered partition of (D_s).

Boundary conditions:

[
u_{s,1}=a_s,qquad w_{s,K_s}=b_s
]

[
u_{s,j}<w_{s,j},qquad
w_{s,j}=u_{s,j+1}quad (1le j<K_s)
]

Equivalently:

[
D_s = \bigcup_{j=1}^{K_s} I_{s,j}
]

[
I_{s,j}\cap I_{s,k}=\varnothing quad (j\ne k)
]

The unique primary owner is:

[
owner_s(i)=j \iff u_{s,j}\le i < w_{s,j}
]

The exact count identity is:

[
\sum_{j=1}^{K_s}(w_{s,j}-u_{s,j})=b_s-a_s=N_s
]

These equations imply exactly one primary owner for every eligible ordinal only when the intervals are all in the same map, stream and segment domain and the boundary conditions hold. A chunk may not cross a presentation-segment boundary.

## 5. Physical-chunk correspondence and defect counts

The interval plan is not evidence that the physical chunk contains the planned frames. The independent oracle must derive a correspondence between each decoded physical-chunk observation and a source-frame ordinal using a fixture-appropriate independent method.

For each source ordinal (i), define primary physical multiplicity:

[
c_s(i)=\sum_{j=1}^{K_s}\mathbf{1}[i\text{ is independently matched as a primary frame in }C_{s,j}]
]

Then define:

[
G_s=|\{i\in D_s:c_s(i)=0\}|
]

[
O_s=\sum_{i\in D_s}\max(c_s(i)-1,0)
]

where (G_s) counts missing primary ownership and (O_s) counts excess duplicate primary appearances. Acceptance requires (G_s=0) and (O_s=0), with no unresolved correspondence counted as a pass.

Context/overlap references are a separate relation. They may reference an ordinal owned by another chunk, but must not increment (c_s(i)). Report primary ownership and context references separately.

A timestamp-only join is insufficient when PTS collides, resets, is missing, or uses different time bases. For deterministic synthetic fixtures, use a unique ordinal marker or another independently validated correspondence signal. Exact decoded-frame digest matching is appropriate only for fixtures whose encoding path preserves decoded pixels; lossy/transcoded cases require a different validated correspondence method. If no reliable method exists, return UNKNOWN/UNRESOLVED rather than guessing.

## 6. Timestamp discontinuity and eligibility

The timestamp map is segmented under a pinned, versioned presentation-order/discontinuity policy. Do not sort outputs by DTS or silently reorder a non-monotonic PTS sequence to make it appear continuous.

- A missing-PTS observation remains represented with its decoder-output identity and explicit unavailable/quarantine state. It receives no eligible ordinal under the current Stage 9 Step 2 proposal.
- A negative but valid PTS remains signed and may be eligible.
- A PTS decrease is handled according to the existing provisional segment policy; do not silently bridge it or assume a universal discontinuity rule.
- A large positive gap is preserved as a gap unless a declared discontinuity signal/policy says otherwise.
- Equal-PTS groups remain indivisible under the current conservative proposal. Any chunk boundary that splits such a group is invalid unless a future version explicitly changes that policy.
- If decoder presentation order, discontinuity classification, or frame correspondence is unresolved, complete ownership cannot be certified.

These rules are provisional design constraints, not proof that a particular decoder produces a stable presentation sequence.

## 7. Complexity and resource bounds

Let (N=\sum_s N_s) be eligible source frames, (M=\sum_{s,j}|C_{s,j}|) be all decoded physical-chunk observations including context, and (K=\sum_s K_s) be primary chunks.

- Source enumeration has a lower bound of (\Omega(N)).
- Chunk observation enumeration has a lower bound of (\Omega(M)).
- With an independently available ordinal correspondence and a bitset/counter array, ownership counting is (O(N+M+K)) time and (O(N+K)) auxiliary storage in a straightforward materialized implementation.
- If correspondence requires indexing frame fingerprints, expected lookup may be linear in (N+M) under a suitable hash index, but the digest/matching cost is proportional to decoded frame data and collision handling remains necessary.
- If observations must be sorted before correspondence, the sort term may be (O(M\log M)); do not claim the linear bound without an ordered stream or index.
- A streaming verifier can reduce auxiliary memory only if it can establish ordered correspondence and preserve enough state to detect duplicates, gaps and cross-chunk context. The exact memory bound depends on the matching method and is NOT_MEASURED.

These are asymptotic design bounds, not measured CPU, memory, throughput, latency, storage, or runtime results. The 50 GB storage cap is a separate byte-accounting constraint and does not imply a frame-count or memory bound.

## 8. Uncertainty, assumptions and alternatives

**Assumptions:** the timestamp-map revision pins source identity, stream, decoder/toolchain, presentation-order policy and eligibility rules; synthetic fixture correspondence is independently observable; each chunk is associated with exactly one map segment.

**Uncertainty/confounders:** decoder-version changes, B-frame reordering, duplicate PTS, missing PTS, time-base changes, discontinuities, lossy encoding, crop/rotation/color conversion, context overlap, and incomplete physical chunks can make correspondence partial or ambiguous.

**Alternative explanation for a mismatch:** a frame mismatch may arise from decoder behavior, fixture-generation/encoding differences, stream selection, or an incorrect correspondence marker rather than a chunking defect. The oracle must classify the cause as unresolved until isolated by a controlled fixture.

**Falsifiers:** any deterministic fixture for which the independently enumerated source/physical chunks yield a gap, excess primary multiplicity, inconsistent rational time, split equal-PTS group, cross-segment chunk, or non-reproducible map under identical pinned inputs falsifies the proposed acceptance implementation. Conversely, passing finite fixtures cannot prove behavior outside their declared input domain.

**Verification status:** DERIVATION / STATIC DESIGN ONLY; NOT IMPLEMENTED; NOT TESTED; NOT EMPIRICALLY VALIDATED; NOT NORMATIVE. No new external or promoted knowledge claim is submitted (NO_NEW_CLAIM); this report formalizes existing provisional definitions for the next technical-verification stage.

## 9. Stage 4 handoff

The next stage is technical verification, not production implementation. Build or run deterministic offline fixtures against the formalized properties, first establishing an independent correspondence oracle. At minimum include: first and last chunks; exclusive end; exact adjacency; keyframe/GOP drift; equal PTS; negative PTS; VFR; missing PTS; invalid time base; PTS decrease/segment boundary; large positive gap; context overlap; incomplete map; and injected gap/overlap/duplicate mapping.

Do not use user recordings, catalog media, Drive, live game/account/provider/network, bridge, or device operations. Preserve all unresolved states. Do not close M-OW2-VI-003 until exact-revision technical-verification evidence satisfies the acceptance criteria.
