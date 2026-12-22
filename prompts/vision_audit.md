# Multimodal Vision Audit Prompt (Sanitized)

Run this check on every candidate listing's photos **before** messaging the seller.

```text
You are auditing a second-hand marketplace listing photo against its title and asking price.

Listing Title: "{{LISTING_TITLE}}"
Asking Price: ${{ASKING_PRICE_USD}}

Inspect the attached photo(s) carefully and return strict JSON:
{
  "detected_brand": "string | unknown",
  "detected_model": "string | unknown",
  "estimated_release_year": number | null,
  "title_matches_photo": boolean,
  "visible_defects": ["list any dents, scratches, missing keys, cracked lens, etc."],
  "accessories_visible": ["charger", "box", "extra battery", "case", etc.],
  "mismatch_reason": "string | null",
  "recommended_action": "proceed | question_seller | repricing_required | skip"
}

Rules:
- Read badges, lens barrels, screen bezels, and keyboard layouts directly from pixels — never trust the listing title alone.
- If the title claims one brand/model (e.g., "Sony camera") and the photo shows another (e.g., Canon PowerShot SX30 IS), set title_matches_photo=false and recommended_action="repricing_required".
- If visible wear contradicts "like new" or "never used", flag it in visible_defects.
```
