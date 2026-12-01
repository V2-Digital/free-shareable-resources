# Systems and data flow

Source: [[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1|SOW]], [[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]], [[03_processed/2026-10-23 Field operations discovery|field discovery]], [[03_processed/2026-10-28 Data and platform session|platform session]]

Related: [[Fault triage]], [[Field knowledge assistant]], [[Privacy and risk]].

![[diagrams/systems-and-data-flow.png]]

Diagram source: [[diagrams/systems-and-data-flow.mmd]]. The model hosting box reflects an open item, see [[Decisions and open items]].

## Systems

- Salesforce Service Cloud: system of record for customer contacts. Agents create a case, choose one of 46 case types and set priority P1 to P4 ([[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]] about 00:04:10). Holds the life support register as an account flag (about 00:12:40). About 300,000 cases over three years (about 00:25:02). Lands in the lakehouse via a nightly extract today; triage will poll the API every 5 minutes ([[03_processed/2026-10-28 Data and platform session#Decisions|platform session, Decisions]]).
- IBM Maximo: work orders and assets. Agents re-key work orders from Salesforce today ([[03_processed/2026-10-21 Contact centre discovery|contact centre discovery]] about 00:04:10). About 1.2 million work orders since the 2014 migration, readable through the Maximo REST API ([[03_processed/2026-10-28 Data and platform session#Key points|platform session, Key points]]). Completion notes are short; long descriptions vary in quality ([[03_processed/2026-10-23 Field operations discovery|field discovery]] about 00:12:02). Most assets carry a tag with the Maximo asset number (about 00:23:01).
- SharePoint: about 2,400 SOPs and asset manuals, many scanned PDFs, some from the 1990s ([[03_processed/2026-10-23 Field operations discovery|field discovery]] about 00:02:50). Access needs a Microsoft Graph app registration, about three weeks through IT security ([[03_processed/2026-10-28 Data and platform session#Key points|platform session, Key points]]).
- ArcGIS: asset layers available as a feature service, read nightly. Triage uses them to match a reported street and suburb to the nearest network asset and maintenance zone for the draft work order. Asset tags link to GIS. ([[03_processed/2026-10-28 Data and platform session#Key points|platform session, Key points]], [[03_processed/2026-10-23 Field operations discovery|field discovery]] about 00:23:01)
- Databricks: Tallowood's workspace in Azure Australia East with Unity Catalog. A wayfinder catalog has bronze, silver and gold schemas ([[03_processed/2026-10-28 Data and platform session#Key points|platform session, Key points]]). Phase 1 uses Vector Search, Model Serving, MLflow and Databricks Apps ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Platform|SOW, Platform]]).
- Foundation model: not yet chosen. Must keep data in Australia and be served from Australia East through Model Serving ([[03_processed/2026-10-28 Data and platform session#Key points|platform session, Key points]]).
- Field tablets: ruggedised, with patchy 4G in the western zone past Mill Road ([[03_processed/2026-10-23 Field operations discovery|field discovery]] about 00:05:30).

## Out of scope systems

Telephony and call recordings, the after-hours provider's systems, and any integration other than the four above ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Exclusions|SOW, Exclusions]]).
