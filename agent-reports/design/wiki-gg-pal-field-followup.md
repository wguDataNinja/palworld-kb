# wiki.gg Pal Field Follow-up — Work Suitability and Partner Skill

> **Status:** Design proposal — not implementation authority
> **Context:** Addresses two remaining blockers before the 30-Pal trial
> **Date:** 2026-07-16

---

## 1. Pages Inspected

All 10 Pal pages from the pilot fetch set were inspected via raw API response HTML analysis:

| Pal | Paldeck | Elements | WS non-zero | PS icon type | Has PalGear |
|-----|:-------:|:--------:|:-----------:|:------------:|:-----------:|
| Nitewing | 51 | Neutral | Gathering Lv 2 | Flying_Mount | ✅ Nitewing Saddle |
| Vanwyrm | 64 | Fire+Dark | Kindling Lv 2, Transporting Lv 3 | Flying_Mount | ✅ Vanwyrm Saddle |
| Beakon | 86 | Electric | Gen.Electricity Lv 4, Gathering Lv 2, Transporting Lv 5 | Flying_Mount | ✅ Beakon Saddle |
| Ragnahawk | 72 | Fire | Kindling Lv 3, Transporting Lv 3 | Flying_Mount | ✅ Ragnahawk Saddle |
| Jetragon | 110 | Dragon | Gathering Lv 8 | Flying_Mount | ✅ Jetragon's Missile Launcher |
| Lamball | 1 | Neutral | Handiwork Lv 1, Transporting Lv 1, Farming Lv 1 | Defense | ❌ |
| Cattiva | 2 | Neutral | Handiwork Lv 1, Gathering Lv 1, Mining Lv 1, Transporting Lv 1 | Passive | ❌ |
| Anubis | 74 | Ground | Handiwork Lv 6, Mining Lv 6, Transporting Lv 4 | Ground_Convert | ❌ |
| Foxparks Cryst | 29 | Ice | Cooling Lv 2 | Equip | ✅ Harness |
| Verdash | 52 | Grass | Planting Lv 4, Handiwork Lv 5, Gathering Lv 5, Lumbering Lv 3, Transporting Lv 3 | (not checked) | ❌ |

Cross-check includes all five `partner_skill` icon types observed: Flying_Mount, Defense, Passive, Equip, Ground_Convert.

---

## 2. Saved Artifacts Reused

| Artifact | Location | Use |
|----------|----------|-----|
| 10 pilot raw API responses | `_internal/raw/wiki-gg/pilot/{slug}/response.json` | Primary HTML analysis |
| Source-shape study raw API (5 Pals) | `_internal/source-shape-study-2026-07-15/raw/wiki-gg-{slug}.json` | Revision ID comparison |
| Pilot proposal YAML files | `_internal/proposals/factual/wiki-gg-pal-pilot/{slug}.yaml` | Current parser output verification |
| Normalized field maps | `_internal/source-shape-study-2026-07-15/field-matrix.csv` | Work type mapping validation |
| Source analysis | `_internal/source-shape-study-2026-07-15/source-analysis.md` | Section 6 reference for WS/PS structure |

---

## 3. Browser / Network Calls Made

None. All analysis was done via saved raw API response HTML. No live page inspection was necessary because the pilot fetches captured identical structure to the July 15 study pages (same page IDs, same Druid template version).

---

## 4. Work Suitability — Confirmed Structure

### HTML layout

Work Suitability is **not** a `druid-row`. It is a **`druid-grid-section`** containing a CSS grid of exactly 12 items. The grid is a sibling of the PartnerSkill and Stats sections inside the infobox.

```
<div data-druid-section="WorkSuitability">
  <div class="druid-section druid-section-WorkSuitability">
    <div class="druid-toggleable-heading ...">Work Suitability</div>
  </div>
</div>
<div data-druid-section-row="WorkSuitability">
  <div class="druid-grid-section druid-grid-section-WorkSuitability">
    <div class="druid-grid" style="grid-template-columns:repeat(3, 1fr)">
      <div class="druid-grid-item druid-grid-item-Kindling" style="grid-column:1/2;grid-row:1">
        <div class="druid-data">
          <div class="druid-toggleable-data ... nonempty focused" data-druid-tab-key="Basics">
            <span class="pal-work-zero"><a href="/wiki/Kindling" title="Kindling">
              <img alt="Kindling" src="..."/></a> Lv 0</span>
            <!-- OR for non-zero: -->
            <a href="/wiki/Gathering" title="Gathering">
              <img alt="Gathering" src="..."/></a> Lv 2
          </div>
        </div>
      </div>
      ... 11 more grid items ...
    </div>
  </div>
</div>
```

### Exact 12 grid items (in order)
1. `druid-grid-item-Kindling`
2. `druid-grid-item-Watering`
3. `druid-grid-item-Planting`
4. `druid-grid-item-GeneratingElectricity`
5. `druid-grid-item-Handiwork`
6. `druid-grid-item-Gathering`
7. `druid-grid-item-Lumbering`
8. `druid-grid-item-Mining`
9. `druid-grid-item-MedicineProduction`
10. `druid-grid-item-Cooling`
11. `druid-grid-item-Transporting`
12. `druid-grid-item-Farming`

All 12 are **always present** for every inspected Pal. Zero-level skills are represented with Lv 0 wrapped in `<span class="pal-work-zero">`. Non-zero skills lack this wrapper.

### Work type identification

**Safest key: `druid-grid-item-{Type}` class name.** This is structural, case-correct, and consistent across all 10 pages. Secondary options:

| Signal | Reliability | Issue |
|--------|:-----------:|-------|
| `druid-grid-item-{Type}` class | ✅ **Perfect** | Structural, cannot mismatch |
| `<a title="{Type}">` attribute | ✅ Reliable | Only present for linked items |
| `<img alt="{Type}">` attribute | ⚠️ Has short forms | "Gen. Electricity" vs "GeneratingElectricity" |
| Grid position (order) | ⚠️ Fragile | Order is stable but not guaranteed |

**Recommendation:** Parse the class name directly. Extract `{Type}` from `druid-grid-item-{Type}` by removing the prefix. Map via a canonical lookup table:

```python
WORK_TYPE_CLASSES = {
    "Kindling": "Kindling",
    "Watering": "Watering",
    "Planting": "Planting",
    "GeneratingElectricity": "Generating Electricity",
    "Handiwork": "Handiwork",
    "Gathering": "Gathering",
    "Lumbering": "Lumbering",
    "Mining": "Mining",
    "MedicineProduction": "Medicine Production",
    "Cooling": "Cooling",
    "Transporting": "Transporting",
    "Farming": "Farming",
}
```

### Level identification

Level is always `Lv N` text inside the grid-item toggleable div's text. Simple regex `Lv\.?\s*(\d+)` on the toggleable's text captures the value.

**Two patterns:**
- **Zero (Lv 0):** Text wrapped in `<span class="pal-work-zero">` — the level is part of the span's text
- **Non-zero (Lv 1+):** Text is directly inside the toggleable, not wrapped

Both patterns place the `Lv N` text within the toggleable's text content, so `re.search(r'Lv\.?\s*(\d+)', toggleable_text)` works for both cases.

### Missing / inactive grid cells

All 12 cells are always present. Inactive cells (Lv 0) are explicitly rendered with `Lv 0` text inside `<span class="pal-work-zero">`. There is no omission scenario observed.

### Normalization mapping

The class name suffix `GeneratingElectricity` maps to canonical "Generating Electricity" (two words). Similarly `MedicineProduction` → "Medicine Production". All other class names are single words matching the canonical type name.

### Malformed / ambiguous cases

None observed. All 10 pages had exactly 12 grid items with the expected class names and Lv values. The Druid template is consistent.

---

## 5. Partner Skill — Confirmed Structure

### Partner Skill Name

**Selector:** `druid-row-PartnerSkillName` → first `<b>` tag inside the non-empty toggleable.

```html
<div class="druid-row druid-row-PartnerSkillName" data-druid-section-row="PartnerSkill">
  <div class="druid-data druid-data-wide">
    <div class="druid-toggleable-data ... nonempty ...">
      <b>Travel Companion</b>
    </div>
  </div>
</div>
```

Always present for every Pal. The `<b>` element contains the exact skill name. Current parser handles this correctly.

### Partner Skill Description

**Selector:** `druid-row-PartnerSkillDescription` → div with class `partnerskill_desc` (rendered as `partnerskill&#95;desc` in API output).

```html
<div class="druid-row druid-row-PartnerSkillDescription" data-druid-section-row="PartnerSkill">
  <div class="druid-data druid-data-wide">
    <div class="druid-toggleable-data ... nonempty ...">
      <div class="partnerskill&#95;icon"><!-- icon image --></div>
      <div class="partnerskill&#95;desc">Can be ridden as a flying mount.</div>
    </div>
  </div>
</div>
```

**Current parser issue:** The `druid-row-PartnerSkillDescription` is correctly identified via its class name. But the current handler uses `value_text.strip()[:200]` which captures text from the **entire toggleable div** — including the icon's alt text (e.g. "Partner Skill Flying Mount icon.png") plus the description. The fix is to extract text specifically from the `partnerskill_desc` div, not from the parent toggleable.

**Observed text across all 10 pages** (already decoded):

| Pal | Description | Clarified |
|-----|-------------|-----------|
| Nitewing | "Can be ridden as a flying mount." | Plain text |
| Vanwyrm | "Can be ridden as a flying mount. Increases damage player deals to enemy weak points while mounted." | Plain text |
| Beakon | "Can be ridden as a flying mount. Changes the player's attack type to Electric while mounted." | Plain text |
| Ragnahawk | "Can be ridden as a flying mount. Changes the player's attack type to Fire while mounted." | Plain text |
| Jetragon | "Can be ridden as a flying mount. Can rapidly fire a missile launcher while mounted." | Plain text |
| Lamball | "When activated, equips to the player and becomes a shield. Sometimes drops Wool when assigned to the ranch." | Plain text |
| Cattiva | "While in team, Cattiva helps carry supplies, increasing the player's max carrying capacity. (Does not stack.)" | Plain text |
| Anubis | "While fighting together, applies Ground damage to the player's attacks. Sometimes dodges attacks with a high speed sidestep while in battle." | Has &#160; entity (→ space) |
| Foxparks Cryst | "When activated, equips to the player and attacks using frigid air." | Plain text |
| Verdash | "While fighting together, increases player's movement speed and changes the player's attack type to Grass." | Plain text |

**Description is template-rendered plain text** that may contain:
- HTML links (e.g. `<a href="/wiki/Ridden">ridden</a>` → strip to just the link text)
- HTML entities (`&#160;` → decode to space, `&#39;` → apostrophe)
- Enclosed in `<div class="partnerskill&#95;desc">`

**Normalization approach:** Extract text from the `partnerskill_desc` div only. Strip inline HTML tags. Decode HTML entities. Return clean plain text. This is deterministic — no semantic rewriting needed.

### Pal Gear / Unlock Item Relationship

**Selector:** `druid-row-PalGear` — present only for Pals with equipable gear.

```html
<div class="druid-row druid-row-PalGear" data-druid-section-row="PartnerSkill">
  <div class="druid-label druid-label-PalGear">Pal Gear</div>
  <div class="druid-data">
    <div class="druid-toggleable-data ... nonempty ...">
      <span class="link-icon">
        <span class="icon"><a href="/wiki/Nitewing_Saddle" title="Nitewing Saddle">
          <img alt="Nitewing Saddle" src="..."/></a></span>&#160;
        <a href="/wiki/Nitewing_Saddle" title="Nitewing Saddle">Nitewing Saddle</a>
      </span>
    </div>
  </div>
</div>
```

**Current parser bug:** The handler uses `links[0].get_text(" ", strip=True)` which selects the **first** `<a>` element — the one wrapping the `<img>` — which has empty text content. The second `<a>` element has the actual item name text.

**Fix:** Find the `<a>` element that has non-empty text content, or use `links[-1]` (the last link is always the text link).

**Observed PalGear values:**
| Pal | PalGear item |
|-----|-------------|
| Nitewing | Nitewing Saddle |
| Vanwyrm | Vanwyrm Saddle |
| Beakon | Beakon Saddle |
| Ragnahawk | Ragnahawk Saddle |
| Jetragon | Jetragon's Missile Launcher |
| Foxparks Cryst | Foxparks Cryst's Harness |
| Lamball | ❌ absent |
| Cattiva | ❌ absent |
| Anubis | ❌ absent |
| Verdash | ❌ absent |

**PalGear determines mount capability.** All Pals with gear whose name ends in "Saddle" are mountable. Pals with "Harness" or "Missile Launcher" are equipable weapons/items, not mounts. This distinction can be made from the gear item name.

### Partner Skill categorization via icon type

The icon file name (from `Partner_Skill_{TYPE}_icon.png`) provides a structural classification:

| Icon type | Category | Examples |
|-----------|----------|----------|
| `Flying_Mount` | Riding mount | Nitewing, Vanwyrm, Jetragon, Beakon, Ragnahawk |
| `Defense` | Equipable shield | Lamball |
| `Equip` | Equipable weapon | Foxparks Cryst |
| `Passive` | Passive team bonus | Cattiva |
| `Ground_Convert` | Damage type conversion | Anubis |

This classification is available from the `<img>` alt attribute in the icon div. It could be used to auto-tag partner skill types but is **not required** for normalization.

---

## 6. Deterministic Extraction Rules

### Work Suitability

```python
def parse_work_suitability(infobox_soup):
    """Parse the druid-grid-section-WorkSuitability grid.
    
    Returns list of {type, level} dicts for ALL 12 work types.
    """
    grid_section = infobox_soup.find("div", class_="druid-grid-section-WorkSuitability")
    if not grid_section:
        return None
    
    results = []
    grid_items = grid_section.find_all("div", class_=lambda c: c and c.startswith("druid-grid-item-"))
    
    for item in grid_items:
        # Extract type from class: druid-grid-item-Kindling → "Kindling"
        classes = item.get("class", [])
        ws_class = next((c for c in classes if c.startswith("druid-grid-item-")), None)
        if not ws_class:
            continue
        ws_type_css = ws_class[len("druid-grid-item-"):]
        
        # Map CSS name to canonical type
        type_name = WORK_TYPE_MAP.get(ws_type_css, ws_type_css)
        
        # Extract level from text
        toggleable = item.find("div", class_="druid-toggleable-data-nonempty")
        if not toggleable:
            continue
        text = toggleable.get_text(" ", strip=True)
        level_match = re.search(r'Lv\.?\s*(\d+)', text)
        if not level_match:
            continue
        
        results.append({"type": type_name, "level": int(level_match.group(1))})
    
    return results
```

### Partner Skill Name

```python
def parse_partner_skill_name(infobox_soup):
    """Extract partner skill name from druid-row-PartnerSkillName.
    Returns string or None.
    """
    row = infobox_soup.find("div", class_="druid-row-PartnerSkillName")
    if not row:
        return None
    bold = row.find("b")
    if bold:
        return bold.get_text(" ", strip=True)
    return None
```

### Partner Skill Description

```python
def parse_partner_skill_description(infobox_soup):
    """Extract partner skill description from druid-row-PartnerSkillDescription.
    Returns clean plain text from partnerskill_desc div only.
    """
    row = infobox_soup.find("div", class_="druid-row-PartnerSkillDescription")
    if not row:
        return None
    
    toggleable = row.find("div", class_="druid-toggleable-data-nonempty")
    if not toggleable:
        return None
    
    # Find the description div (class may be HTML-encoded)
    desc_div = toggleable.find("div", class_=lambda c: c and "partnerskill" in c and "desc" in c)
    if not desc_div:
        # Try the HTML-encoded class name
        desc_div = toggleable.find("div", class_="partnerskill&#95;desc")
    if not desc_div:
        return None
    
    # Get clean text, stripping inner HTML links
    text = desc_div.get_text(" ", strip=True)
    # Decode common HTML entities
    text = html.unescape(text)  # or manual decode
    return text
```

### Pal Gear relationship

```python
def parse_pal_gear(infobox_soup):
    """Extract Pal Gear item name from druid-row-PalGear.
    Returns string or None if absent.
    """
    row = infobox_soup.find("div", class_="druid-row-PalGear")
    if not row:
        return None
    
    toggleable = row.find("div", class_="druid-toggleable-data-nonempty")
    if not toggleable:
        return None
    
    # Find the text <a> (not the icon <a>)
    links = toggleable.find_all("a")
    for link in links:
        text = link.get_text(" ", strip=True)
        if text:  # Non-empty text = the name link, not the icon link
            return text
    return None
```

---

## 7. Unresolved Cases

| Case | Status | Notes |
|------|--------|-------|
| Work type grid missing entirely | Not observed | All 10 pages had the full 12-item grid. If a future page lacks it, parser returns None |
| Work type CSS class unknown | Not observed | All 10 pages used exactly the 12 expected classes. Map is exhaustive for current game version |
| Partner Skill with no description | Not observed | All 10 pages had a description. If absent, parser returns None |
| Partner Skill with empty description | Not observed | Even equip/passive skills have a description. If empty, parser returns None |
| Pal Gear link with different DOM structure | Not observed | All 5 PalGear rows used the same `<span class="link-icon">` structure |
| HTML entity variations in description | ✅ Resolved | `&#160;` (Anubis), `&#39;` (Foxparks Cryst's). Use `html.unescape()` or manual decode map |
| Unlinkable description text | ✅ Resolved | Links inside descriptions (e.g. `<a href="/wiki/Ridden">ridden</a>`) are stripped by `get_text()` |
| Variant-specific differences | ✅ Resolved | Variants (Foxparks Cryst) have same Druid structure as base forms. Work suitabilities and PS descriptions differ content-wise but not structurally |

---

## 8. Code Changes Recommended

### `wiki_gg_parser.py`

1. **Add Work Suitability grid parser** (new function)
   - Add `parse_work_suitability_grid()` as a standalone function called from `parse_infobox()` alongside the row-based parser
   - Insert the work_suitability data as `field["work_suitability"]` at the end of `parse_infobox()`, after the druid-row loop
   - No changes needed in `_map_druid_row` for work suitability — it currently handles the druid-row case which will now be unreachable (the old handler looked for `druid-row-worksuitability` which doesn't exist)

2. **Fix PalGear extraction** in `_map_druid_row`
   - Change from `links[0]` to finding the link with text content:
   ```python
   links = row.find_all("a")
   gear = ""
   for link in links:
       t = link.get_text(" ", strip=True)
       if t:
           gear = t
           break
   ```

3. **Fix Partner Skill Description extraction** in `_map_druid_row`
   - Currently uses `value_text` from the parent toggleable (includes icon alt text)
   - Change to extract from `.partnerskill_desc` div specifically:
   ```python
   if rk.startswith("partnerskilldescription"):
       desc_row = row
       toggleable = desc_row.find("div", class_="druid-toggleable-data-nonempty")
       if toggleable:
           # Find the description div
           desc_div = toggleable.find("div", class_=lambda c: c and "partnerskill" in c and "desc" in c)
           if desc_div:
               return ("partner_skill_description", desc_div.get_text(" ", strip=True)[:500])
       return None
   ```

4. **Add WORK_TYPE_MAP** constant at module level:
   ```python
   WORK_TYPE_MAP = {
       "Kindling": "Kindling",
       "Watering": "Watering",
       "Planting": "Planting",
       "GeneratingElectricity": "Generating Electricity",
       "Handiwork": "Handiwork",
       "Gathering": "Gathering",
       "Lumbering": "Lumbering",
       "Mining": "Mining",
       "MedicineProduction": "Medicine Production",
       "Cooling": "Cooling",
       "Transporting": "Transporting",
       "Farming": "Farming",
   }
   ```

5. **Remove the old work_suitability handler** from `_map_druid_row`:
   ```python
   # DELETE this entire block:
   if rk.startswith("worksuitability"):
       ...
   ```

### `wiki_gg_normalizer.py`

1. **Retain existing `work_suitability` normalization** — the `normalize_pal_source` function already handles the work_suitability list with validation. No changes needed if the list format stays `[{type, level}]`.

2. **Add `partner_skill_description` to the accepted keys** — currently only `partner_skill_name` is handled. Add:
   ```python
   if src_key in ("partner_skill_name", "partner_skill_description"):
       evidence[src_key] = evidence_entry
       continue
   ```

3. **Add `required_gear` to normalized fields** for use in proposal building. Currently it's accepted but not used in `build_proposal`. Add:
   - Include `required_gear` in the proposal output
   - Only include if non-empty (empty means no gear relationship)

4. **Build `partner_skill` sub-object** in the proposal:
   ```python
   if partner_skill_name or partner_skill_description or required_gear:
       ps = {}
       if partner_skill_name: ps["name"] = partner_skill_name
       if partner_skill_description: ps["description"] = partner_skill_description
       if required_gear: ps["required_gear"] = required_gear
       fields["partner_skill"] = ps
   ```

### `tests/acquisition/web/test_wiki_gg_parser.py`

1. **Add Work Suitability tests:**
   ```python
   def test_nitewing_work_suitability(self):
       html = _load_html("nitewing")
       parsed = parse_infobox(html)
       ws = parsed.get("work_suitability", [])
       self.assertGreater(len(ws), 0)
       # Nitewing: only Gathering Lv 2 is non-zero
       gathering = next((w for w in ws if w["type"] == "Gathering"), None)
       self.assertIsNotNone(gathering)
       self.assertEqual(gathering["level"], 2)

   def test_anubis_work_suitability_high_levels(self):
       html = _load_html("anubis")
       parsed = parse_infobox(html)
       ws = parsed.get("work_suitability", [])
       handiwork = next((w for w in ws if w["type"] == "Handiwork"), None)
       self.assertEqual(handiwork["level"], 6)
       mining = next((w for w in ws if w["type"] == "Mining"), None)
       self.assertEqual(mining["level"], 6)

   def test_all_12_work_types_present(self):
       expected = {"Kindling", "Watering", "Planting", "Generating Electricity",
                   "Handiwork", "Gathering", "Lumbering", "Mining",
                   "Medicine Production", "Cooling", "Transporting", "Farming"}
       for slug in ["nitewing", "vanwyrm", "lamball", "anubis", "jetragon"]:
           html = _load_html(slug)
           parsed = parse_infobox(html)
           ws = parsed.get("work_suitability", [])
           types = {w["type"] for w in ws}
           self.assertEqual(types, expected, f"{slug} missing: {expected - types}")
   ```

2. **Add Partner Skill description tests:**
   ```python
   def test_nitewing_partner_skill(self):
       html = _load_html("nitewing")
       parsed = parse_infobox(html)
       fields = extract_source_fields(parsed)
       self.assertEqual(fields.get("partner_skill_name"), "Travel Companion")
       self.assertIn("mount", fields.get("partner_skill_description", "").lower())
       self.assertEqual(fields.get("required_gear"), "Nitewing Saddle")

   def test_lamball_no_gear(self):
       html = _load_html("lamball")
       parsed = parse_infobox(html)
       fields = extract_source_fields(parsed)
       self.assertEqual(fields.get("partner_skill_name"), "Fluffy Shield")
       self.assertIsNone(fields.get("required_gear"))

   def test_jetragon_partner_skill(self):
       html = _load_html("jetragon")
       parsed = parse_infobox(html)
       fields = extract_source_fields(parsed)
       self.assertEqual(fields.get("partner_skill_name"), "Aerial Missile")
       self.assertIn("missile", fields.get("partner_skill_description", "").lower())
       self.assertEqual(fields.get("required_gear"), "Jetragon's Missile Launcher")
   ```

3. **Add all-10-pages validity test:**
   ```python
   def test_all_pages_have_partner_skill(self):
       for slug in ["nitewing", "vanwyrm", "beakon", "ragnahawk", "jetragon",
                     "lamball", "cattiva", "anubis", "foxparks-cryst", "verdash"]:
           html = _load_html(slug)
           parsed = parse_infobox(html)
           fields = extract_source_fields(parsed)
           self.assertIn("partner_skill_name", fields, f"{slug} missing PS name")
           self.assertIn("partner_skill_description", fields, f"{slug} missing PS description")
   ```

---

## 9. Readiness Verdict

### Questions answered

1. **Can Work Suitability be parsed deterministically?** ✅ **Yes.** All 12 grid items are always present in consistent order with consistent class names. The `pal-work-zero` wrapper reliably distinguishes Lv 0 from Lv 1+. No ambiguous cases observed.

2. **Can Partner Skill descriptions be normalized without semantic rewriting?** ✅ **Yes.** Descriptions are rendererd plain text inside a single `<div class="partnerskill_desc">`. HTML entity decoding and inline link stripping are mechanical. No semantic interpretation needed.

3. **Can a required saddle/Pal Gear relationship be extracted directly?** ✅ **Yes.** The `druid-row-PalGear` element exists only for Pals with equipable gear. The gear item name is extracted from the text-containing `<a>` element. Mount capability is inferrable from name ("Saddle" → mount, "Harness"/"Launcher" → other equipment).

4. **Are any relevant values only available through icons or image metadata?** ⚠️ **Partly.** The partner skill icon type (Flying_Mount, Defense, Equip, etc.) is useful for classifying PS behavior but is not required for the MVP schema. Work type images have alt text but the structural class name is safer.

5. **Differences between July 15 study and pilot pages?** ✅ **None structurally.** Same page IDs, same Druid template. Study pages lacked `revid` in the API response but the HTML structure is identical.

6. **Is the parser ready for a 30-Pal trial after these two additions?** ✅ **Yes, with two caveats:**
   - The Work Suitability grid parser (new function) and PalGear fix (links[0] → text link) must be implemented first
   - The 30-Pal trial should verify that no new work type class names appear (unlikely but should be validated)

### Stop conditions for the 30-Pal trial

The trial should stop and report if:

1. **Any page lacks the `druid-grid-section-WorkSuitability` element** — this would indicate a different page template
2. **Any grid item has a class name not in the 12-type map** — a new work type was added or the template changed
3. **Any Partner Skill name has no `<b>` tag** — unexpected structure in the PS name row
4. **Any Partner Skill description has no `partnerskill_desc` div** — different description rendering
5. **Any PalGear row has exactly one `<a>` element** — could mean the icon is missing or the structure changed
6. **Parser warnings exceed 5 per page on average** — unexpected structural drift
7. **Any unrecognized field count increases significantly over the 10-Pal baseline** — new unknown infobox fields

If all 30 pages pass without triggering stop conditions, the parser is production-ready for the full wiki.gg set.
