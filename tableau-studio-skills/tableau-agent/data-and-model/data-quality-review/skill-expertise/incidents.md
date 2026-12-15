# Incidents Behind the Rules

Background for rules in SKILL.md. Each entry is a real failure that a rule now prevents. The rules themselves live in SKILL.md; this file only explains why.

## 1. Metadata-flagged field skipped in the row-level pass (Step 4)

When asked to check whitespace/casing on Sales_Dirty, the metadata scan had already named `City Raw` as a naming-smell candidate (the _raw suffix is a strong hint of uncleaned data), but the row-level pass covered five other categorical fields and skipped it, even though it was on the original candidate list. It turned out to have the worst casing problem in the datasource (3-4 case variants of the same city, e.g. `new York`/`new york`/`NEW YORK`/`New York`).

## 2. Early pause skipped (Step 4b)

On Events_Clean, after nulls/type/whitespace checks came back clean, the outlier check was run anyway and a full report was delivered in one pass with no pause. The user had to ask afterward whether the checkpoint was honored at all. Losing track of which check number you are on is exactly how this gets skipped.

## 3. "Fix it" treated as approval (Step 6)

Asked to fix the naming issues in Sales_Dirty, `author-calc` was called immediately with self-chosen captions/formulas and no proposal shown first. The user had to stop and ask whether verification-before-applying was actually understood.

## 4. Field declared missing after guessed synonyms (Common Mistake #10)

A user asked for sales data; guessing Sale Amount, Revenue, and Price all missed, and the field was declared non-existent. The connected `Sales_Clean` datasource had it under `Total Revenue`, findable immediately by listing the full field inventory.

## 5. Truncated pull looked complete (Common Mistake #12)

A pull capped at `maxRows: 1000` returned exactly 1,000 rows with clean sequential Order IDs (ORD-00001 to ORD-01000), which read as a full scan. The true population was 1,020 rows; the missing 20 were duplicate-transaction rows on orders already in the sample, silently dropped by the cap. Every finding and every fix-verification computed from that pull was based on 98% of the data, not 100%, even though the report claimed a full-population scan.

## 6. Truncation finding downgraded through a proxy field (Common Mistake #13)

After a pull came back truncated (1000 of 1020 rows), the check was pivoted to visually scanning a different field (`Transaction UUID`) for repeats in that same truncated sample and reported "no duplicates detected... clean". That is not evidence; it is the same truncated-sample blind spot as incident 5, applied to a proxy field. The user caught this directly.

## 7. Retry policy corrected twice (Common Mistake #15)

In one session the agent first gave up after a single retry and declared the tool broken (a later identical retry succeeded), then over-corrected to retry up to 8-10 times, which the user also rejected as too much unattended looping. The settled rule (retry once, then ask) came from these two corrections.
