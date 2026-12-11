# Full-text literature intake — multimodal dataset provenance

**Source ID:** OW2-SRC-047  
**Title:** “Bridging the Data Provenance Gap Across Text, Speech, and Video”  
**Authors:** Shayne Longpre, Nikhil Singh, Manuel Cherep, Kushagra Tiwary, Joanna Materzynska, William Brannon, Robert Mahari, Naana Obeng-Marnu, Manan Dey, Mohammed Hamdy, Nayan Saxena, Ahmad Mustafa Anis, Emad A. Alghamdi, Vu Minh Chien, Da Yin, Kun Qian, Yizhi Li, Minnie Liang, An Dinh, Shrestha Mohanty, Deividas Mataciunas, Tobin South, Jianguo Zhang, Ariel N. Lee, Campbell S. Lund, Christopher Klamm, Damien Sileo, Diganta Misra, Enrico Shippole, Kevin Klyman, Lester JV Miranda, Niklas Muennighoff, Seonghyeon Ye, Seungone Kim, Vipul Gupta, Vivek Sharma, Xuhui Zhou, Caiming Xiong, Luis Villa, Stella Biderman, Alex Pentland, Sara Hooker, and Jad Kabbara.  
**Organization:** The Data Provenance Initiative.  
**arXiv:** 2412.17847v2; version dated 2025-02-19.  
**Full text inspected:** https://arxiv.org/pdf/2412.17847 (70-page PDF; retrieved 2026-12-11).  
**Abstract record:** https://arxiv.org/abs/2412.17847  
**DOI:** 10.48550/arXiv.2412.17847.  
**Publication:** International Conference on Learning Representations (ICLR) 2025; independently confirmed by the official ICLR proceedings record: https://proceedings.iclr.cc/paper_files/paper/2025/hash/97b983c974551153d20ddfabb62a5203-Abstract-Conference.html.  
**Peer-review/publication status:** Published in ICLR 2025 proceedings. The arXiv v2 date is recorded separately from the conference publication fact.

## Research question and scope

The authors audit provenance, source terms, licensing, creators, organizations, countries, languages, and tasks across publicly documented text, speech, and video datasets. The study covers 3,916 datasets overall, including 104 video datasets, with data spanning 1990–2024. It is an ecosystem-level descriptive audit, not an Overwatch study and not a visual detector benchmark.

## Methods

- Manual collection and annotation of dataset metadata from papers, dataset platforms, websites, and repositories.
- Video-dataset discovery combined Hugging Face task tags, Papers with Code, a GitHub survey repository, video-workshop proceedings, and expert review.
- Trace metadata back through dataset derivation chains to original sources where available; the authors explicitly note that this can be onerous.
- Separate dataset-license categories from source-term categories. Source terms include unrestricted, unspecified, source-closed, and model-closed; license classes include non-commercial/academic, unspecified, and commercial.
- Descriptive aggregation by dataset counts, source quantities (tokens or hours), source category, task, organization, geography, and language.
- The paper reports counts and distributions, not precision/recall/F1, detection delay, calibration, or model inference latency.

## Main findings relevant to this module

1. The paper finds that a dataset's own license can fail to reflect restrictions inherited from its original source. Dataset and source terms must therefore be tracked separately.
2. It reports substantial undocumented or non-commercial restrictions in source chains and measurable mismatches between dataset-level licenses and source terms.
3. It emphasizes provenance traceability, documentation, and source-specific terms as necessary for responsible dataset reuse.
4. Its audit is released to support transparency and inspection of source lineage.

These findings support a process principle only: a file being user-provided, locally captured, or stored in a dataset does not itself establish permission for every downstream purpose. The underlying content rights and the terms of the capture/source platform need separate review.

## Assumptions, limitations, and counterevidence

- The audit covers a curated set of publicly documented datasets, not every dataset or every private/proprietary collection.
- Dataset discovery and classification are manual and depend on what authors, platforms, and repositories disclose.
- Source provenance can be incomplete or difficult to trace; absence of a recorded restriction is not proof of unrestricted use.
- The authors state that enforceability of licenses and terms is an open legal question outside the paper's scope.
- The ecosystem-level statistics do not determine the legal status of any Overwatch recording, Blizzard Replay export, Microsoft Game Bar capture, private local analysis, model training, or public redistribution.
- The study provides no Overwatch-specific media, no project replication, and no permission from Blizzard or Microsoft.

## Project adaptation

Use the existing rights_basis and provenance fields in experiments/visual-effect-backtest/DATA_DICTIONARY_AND_PROTOCOL.md to record a traceable, purpose-specific rights review. The review must distinguish at least:
- rights or permission covering the underlying game content;
- terms governing the source or capture mechanism;
- permitted purpose (private offline inspection, annotation, model training, or redistribution are not interchangeable);
- asset owner/source, capture method, date, and any limits or expiry;
- storage location, access, and retention class.

Do not change the data schema in this intake. If the existing rights_basis field proves ambiguous during real asset intake, propose an additive schema clarification separately and obtain the required review. No media may be ingested merely because the user supplied it or because a capture tool can create it.

## Evidence classification and disposition

- **Evidence class:** EXTERNAL.
- **Source verification:** full-text PDF inspected; ICLR 2025 venue independently verified.
- **Project transfer:** INFERRED process hypothesis only.
- **Local replication:** NOT_RUN.
- **Overwatch media rights:** UNKNOWN.
- **Promotion:** NOT_ELIGIBLE; the paper's ecosystem-level audit does not establish any project-specific permission or empirical result.
- **Falsifier:** a complete, authoritative source-rights record showing that the proposed capture and each intended downstream use are expressly covered would remove the identified provenance gap for that asset; it would not establish live-game integration or haptic-output permission.
