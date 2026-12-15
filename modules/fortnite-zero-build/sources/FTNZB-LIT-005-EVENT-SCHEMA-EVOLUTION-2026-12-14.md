# FTNZB-LIT-005 — Event-sourced schema evolution and privacy

**Intake date:** 2026-12-14  
**Evidence class:** EXTERNAL  
**Status:** FULL_TEXT_INSPECTED; PROJECT_TRANSFER_LIMITED  
**Source owner:** Fortnite Zero Build module builder  
**arXiv identifier/version:** arXiv:2104.01146v1 [cs.SE], submitted 2021-04-02  
**Full-text URL:** https://arxiv.org/pdf/2104.01146  
**Abstract/metadata URL:** https://arxiv.org/abs/2104.01146  
**Retrieval:** 2026-12-14; arXiv HTML/PDF text inspected (20-page full text).

## Bibliographic record

**Title:** “An Empirical Characterization of Event Sourced Systems and Their Schema Evolution — Lessons from Industry”  
**Authors:** Michiel Overeem, Marten Spoor, Slinger Jansen, Sjaak Brinkkemper.  
**Venue/status:** arXiv record lists journal reference *Journal of Systems and Software* 178 (2021), and comment “Preprint accepted for publication in Journal of Systems and Software ‘In Practice’.”  
**DOI:** 10.1016/j.jss.2021.110970 (journal DOI); arXiv-issued DOI 10.48550/arXiv.2104.01146.  
**Peer-review status:** Journal publication reference is listed by arXiv. The arXiv comment states accepted for publication; the full peer-review process is not described in the inspected manuscript.  
**License/copyright:** No license interpretation is made here; only bibliographic metadata and a concise research summary are retained.

## Methods, systems, and metrics

- **Method:** Constructivist grounded theory; semi-structured interviews and iterative open coding/categorization.
- **Participants:** 25 engineers across 22 interviews.
- **Systems:** 19 event-sourced systems discussed in detail; participants had experience with at least 35 systems overall.
- **Metrics/data:** Qualitative interview evidence and system descriptions. No benchmark dataset, numerical performance metric, or controlled quantitative comparison is reported for the schema-evolution claims.
- **Reported challenges:** Event-system evolution, steep learning curve, limited tooling, rebuilding projections, and data privacy.
- **Schema-evolution tactics reported:** Versioned events, weak schema, upcasting, in-place transformation, and copy-and-transform.
- **Exact relevant claims (paraphrased):** The authors recommend starting event-sourced systems with versioned events and weak schema, with more involved transformation tactics used as systems evolve; privacy is one of the engineering challenges identified by practitioners.

## Assumptions, limitations, and counterevidence

- Sampling was voluntary/pragmatic and drawn from event-sourcing practitioner communities; it is not a representative survey of all software systems.
- The authors state that theoretical saturation was not reached.
- The studied systems were predominantly enterprise applications; the paper reports no event-sourced IoT or other stream-processing systems in its system sample.
- The findings are qualitative architecture evidence, not a controlled causal comparison or performance proof.
- The tactics concern persisted event-sourced systems and do not automatically apply to transient provider metadata or a read-only context projection.
- No Fortnite, Overwolf, game-provider, live telemetry, or Lovense integration is studied.

## Relevance to this task

The paper is relevant only to the general need to make schema evolution and privacy explicit. It does not establish provider field names, mode semantics, playlist stability, freshness, or game-policy permission. It does not justify introducing event sourcing, an event store, an append-only context log, or extra data collection into the Fortnite context feature.

**Bounded project implication:** keep this context design explicitly versioned and narrow; do not import event-sourcing persistence machinery. No new implementation rule or adaptation is promoted from this paper.

## Provenance and verification

- arXiv abstract page confirms submission date, version v1, authors, journal reference, and DOI: https://arxiv.org/abs/2104.01146
- Full text: https://arxiv.org/pdf/2104.01146
- Full text inspected; no local replication, benchmark, or empirical project test performed.
