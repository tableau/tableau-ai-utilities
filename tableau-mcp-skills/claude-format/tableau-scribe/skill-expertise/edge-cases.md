# Edge Cases

How to handle unusual requests and metadata mismatches.

**"Document this dashboard" + no view identifiable:**
→ Search and present options.

**"Document this datasource" (uses "document" but targets datasource):**
→ Route to Metric Builder. "Datasource" keyword takes priority.

**Datasource has 100+ fields:**
→ In Brief: measures + calcs only, one-line each. In Detailed: group by category, full primary measures, abbreviated secondary. Over 300 fields: Detailed covers measures and calculated fields first, then offers the rest as a second pass.

**User asks for both modes at once:**
→ Run both. Single document: Part 1 = Auto-Doc, Part 2 = Metric Dictionary. Reuse one metadata fetch (without selectors) for both parts; on a 100+ field source, Part 2 follows the 100+ field rule above.

**User already has documentation and wants it updated:**
→ Ask for existing doc. Compare against live state. Produce gap report or updated version.

**User wants to switch depth after receiving output:**
→ "Want the brief/detailed version too?" Detailed to Brief reuses what you already fetched. Brief to Detailed needs data a Brief run skips (`get-workbook`, the workbook file, view data, sample queries, design health inputs), so fetch it now, following Safe Querying, before writing the Detailed version.

**Field on the dashboard missing from metadata:**
→ Metadata fields that the dashboard does not show are normal; never flag them. Flag only the reverse: a field shown in the render or referenced in the workbook XML that the metadata lacks after one `get-datasource-metadata` `search` on part of its caption. Skip fields the workbook XML defines as workbook-local calculations or aliases. Mark the field "(not in datasource metadata)" and add to the bottom note: "[Field] appears on the dashboard but not in the datasource metadata; it may have been renamed or removed. Confirm with the owner."
