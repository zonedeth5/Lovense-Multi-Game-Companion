# FTNZB-LIT-002 — Stream Ordering, Timeliness, and Buffering

**Intake ID:** FTNZB-LIT-002  
**Record version:** 1.0.0  
**Retrieved:** 2026-12-14  
**Source type:** Peer-reviewed journal survey; full text inspected  
**Evidence class:** EXTERNAL  
**Target:** FTNZB-ARCH-005 — event ordering, deduplication, timestamp uncertainty, and buffering.

## Bibliographic record

Marios Fragkoulis, Paris Carbone, Vasiliki Kalavri, et al. “A survey on the evolution of stream processing systems.” *The VLDB Journal* 33, 507–541 (2024). Version of record published 22 November 2023; issue date March 2024. DOI: https://doi.org/10.1007/s00778-023-00819-8. Open-access article; CC BY 4.0. Publisher page: https://link.springer.com/article/10.1007/s00778-023-00819-8.

## Scope and method

This is a broad literature survey of stream-processing systems and their evolution. It organizes work across out-of-order data management, state management, fault tolerance/high availability, load management, elasticity, and reconfiguration. It contrasts early ordered-stream systems with later distributed/dataflow systems and harmonizes terminology across research generations. It is not an experiment on Overwolf GEP, Fortnite, or this module; it supplies no project-specific latency, loss, or buffer-size estimate.

## Relevant findings

1. **Time domains are distinct.** The paper distinguishes event/application time (when an event is generated at its source), ingestion time (when it arrives at the processing system), and processing time (when the system processes it). A timestamp is meaningful only relative to its clock and semantics.
2. **Arrival order is not necessarily occurrence order.** Network delay, source-clock skew, multi-source interleaving, joins, windows, and prioritization can disturb ordering. Even synchronized clocks do not make multi-source arrival order a reliable event-time order.
3. **Out-of-order handling has explicit tradeoffs.** In-order approaches may discard late records, buffer/reorder to a lateness bound, or admit late records for downstream handling. Out-of-order approaches use progress signals such as slack, heartbeats, low-watermarks, pointstamps, and frontiers.
4. **Watermarks require evidence of progress.** Heartbeats/watermarks represent a claim about future event-time progress. They are not justified merely by observing a recent event or by using the largest timestamp seen so far.
5. **Buffering costs latency and memory.** Larger lateness margins can improve completeness but increase waiting time and retained state. Revision/replay approaches add state, implementation, and processing costs and require bounded history.
6. **No universal best strategy follows.** The survey identifies open problems and interactions among ordering, state, fault tolerance, and load management. The correct design depends on source guarantees and application semantics.

Relevant sections inspected: §§2.1–2.2 (stream and time-domain preliminaries); §§3.1–3.7 (disorder, progress, ordering architectures, buffering, watermarks, revision); §§4–6 (state, fault tolerance, load management/reconfiguration); §7.1 (interactions and design tradeoffs); bibliography and author/publication information.

## Project applicability

- Overwolf's GEP documentation says discrete events are not stored and require a listener; game-info updates are held separately in a queryable dictionary. The Fortnite event examples retrieved for this task do not document source event timestamps or source sequence numbers.
- Consequently, the project cannot adopt event-time sorting, a lateness watermark, or exactly-once delivery as if GEP guaranteed them.
- The project can reliably define its own ingestion sequence and use the provenance schema's monotonic receive clock within one clock domain/generation. This orders local receipt/processing, not source occurrence.
- With source time absent, normalized event time remains UNKNOWN. Wall-clock receipt time is diagnostic and must not be substituted for event time.
- A bounded, non-persistent in-memory FIFO is the conservative POC shape. Capacity/age values must be measured or configured before runtime use; this survey does not provide transferable numeric limits.

## Limitations and counterevidence

- This is a survey, not a systematic meta-analysis with one common dataset or benchmark. Results across systems are heterogeneous.
- Distributed stream-processing mechanisms may be disproportionate for a single local provider adapter. A full watermark/revision engine would add complexity without a documented source timestamp/progress signal.
- The paper's design taxonomy does not establish Overwolf's callback ordering, delivery semantics, retry behavior, timestamp availability, or event identity.
- No paper-derived latency, accuracy, or memory number is transferred to the module.

## Disposition

**Intake:** COMPLETE for this bounded topic.  
**Adaptation:** separate proposed DERIVATION in `docs/governance/CLAIM_ADAPTATIONS_LEDGER.md`, ID `FTNZB-ADAPT-2026-12-14-002`.  
**Promotion:** NOT_ELIGIBLE; no module-specific synthetic or empirical test executed.  
**Runtime/provider validation:** NOT_RUN.
