# Fortnite Zero Build — Research Intake: Event Schema Evolution

**Claim ID:** FTNZB-LIT-001  
**Source type:** arXiv-hosted full-text research paper; subsequently published journal article  
**Retrieval date:** 2026-12-14  
**Evidence class:** EXTERNAL  
**Status:** INTAKED_FOR_REVIEW; no claim promoted  

## Bibliographic identity and publication status

- **Title:** An Empirical Characterization of Event Sourced Systems and Their Schema Evolution — Lessons from Industry.
- **Authors:** Michiel Overeem, Marten Spoor, Slinger Jansen, and Sjaak Brinkkemper.
- **arXiv:** 2104.01146v1, submitted 2021-04-02; full PDF inspected at https://arxiv.org/pdf/2104.01146.
- **Published version:** Journal of Systems and Software, Volume 178, August 2021, article 110970; DOI https://doi.org/10.1016/j.jss.2021.110970.
- **Venue status:** Published journal article. The arXiv v1 PDF itself identifies the accepted-for-publication version; the journal metadata was independently checked against the publisher and Utrecht University research portal. The paper is not labelled peer-reviewed solely because it is on arXiv; its journal publication is separately documented.
- **Affiliations:** AFAS Software; Utrecht University; LUT University.
- **Full-text inspection:** 20-page PDF, including research approach, system descriptions, schema definitions, schema-evolution techniques, discussion, threats to validity, and conclusion. No abstract-only intake.

## Research question, method, and data

The study characterizes event-sourced systems and their evolution challenges. It uses constructivist grounded theory and semi-structured practitioner interviews: 22 distinct interviews involving 25 engineers, with experience across 19 event-sourced systems. The paper describes coding and analysis, practitioner/system context, event and schema concepts, and five schema-evolution techniques. An accompanying anonymized interview/classification dataset is identified in the paper and public dataset records.

**Metrics:** primarily qualitative coding, counts of practitioners/systems/technique mentions, and categorized benefits/liabilities. This is not a controlled benchmark; no numeric latency, CPU, memory, accuracy, or error-rate results are reported as transferable event-envelope performance metrics.

## Source claims extracted

1. An event schema specifies the type and form of events; conformance is a relationship between an event and its schema.
2. Event-system evolution is difficult when schemas are implicit and when stored events are treated as immutable.
3. The study identifies five evolution approaches: versioned events, weak schema, upcasting, in-place transformation, and copy-and-transform.
4. Versioned events introduce new event types without transforming existing stored events; the approach can keep older representations but can increase application-logic complexity.
5. Upcasting can preserve stored-event immutability but introduces runtime/performance and implementation-complexity tradeoffs.
6. In-place transformation risks mutability and data loss; copy-and-transform preserves old records but can create migration and processing costs.
7. Privacy approaches discussed by interviewees include separating events from personal information, removal, and anonymization; these are practitioner-reported strategies, not a universal privacy guarantee.

## Findings and limitations

- The study reports 19 systems and 25 engineers, with the interviewed systems spanning different sizes and domains.
- Table 7 reports practitioner counts for techniques: versioned events (2), weak schema (11), upcasters (12), in-place transformation (5), and copy-transform (14). Counts overlap because engineers had experience with multiple techniques; they are not mutually exclusive effectiveness scores.
- The authors explicitly state that the sample does not support statistical generalization from technique counts or a single best technique. Participants volunteered; the authors did not claim theoretical saturation; they do not claim generalization to all software domains. The authors describe strongest generalizability within business information systems and inspiration, not proof, for other domains.
- The paper does not define a Fortnite event schema, a game-provider contract, event-time uncertainty format, policy gate, or bridge authorization model.
- The research is about event sourcing and stored event histories. The Fortnite module's proposed envelope is initially a normalized event interchange/processing record, not an event store or event-sourcing implementation. Therefore only the versioning/immutability principles are candidate inspirations; the broader pattern is not transferred wholesale.

## Project-specific relevance (not a source claim)

For FTNZB-ARCH-003, use an explicit event schema version and immutable source/provenance references. Treat breaking changes as a new major contract version/type, not silent reinterpretation of historical records. Preserve unknown event types and versions for diagnosis but abstain from semantic routing. Avoid adopting event-store persistence, replay, or upcasting machinery unless a separate requirement and evidence justify it.

## Counterevidence, uncertainty, and falsifiers

- Versioned events may pollute application logic; the paper reports this as a liability. Keep version-specific parsing at the contract boundary and normalize into one internal representation only after validation.
- The paper's domain and qualitative sample differ from a real-time game provider. It cannot establish that this envelope reduces defects or overhead in this module.
- A matched offline fixture suite that shows versioned envelope handling causes more semantic ambiguity, unhandled events, or compatibility failures than a fixed-schema baseline would falsify the proposed adaptation.
- A schema change that silently changes event meaning without a major-version change falsifies the compatibility contract.

## Source URLs and retrieval notes

- arXiv full text: https://arxiv.org/pdf/2104.01146 (20 pages; v1 dated 2021-04-02).
- arXiv abstract/metadata: https://arxiv.org/abs/2104.01146.
- Publisher record: https://www.sciencedirect.com/science/article/pii/S0164121221000674.
- DOI: https://doi.org/10.1016/j.jss.2021.110970.
- Utrecht University research portal: https://research-portal.uu.nl/en/publications/an-empirical-characterization-of-event-sourced-systems-and-their-/.
- Exact paper claims used: event/schema definitions; five evolution techniques and their tradeoffs; qualitative sampling/validity limits; privacy strategies. Retrieval date 2026-12-14.

## Disposition

Full-text intake complete for this paper. Source claims remain EXTERNAL and scoped to event-sourced systems. Project adaptation is recorded separately in the shared adaptations ledger. No promoted claim, empirical Fortnite claim, or performance claim is created.
