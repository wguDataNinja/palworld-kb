# Transcript Pal-Name Audit

**Date:** 2026-07-16
**Source:** 5 existing YouTube transcripts (RageGamingVideos ×3, The Pal Professor ×1, Chaos Bear Gaming ×1)
**Canonical list:** 161 names (115 base Pals from wiki.gg acquisition + 46 variants from index)

---

## Results

| Metric | Value |
|--------|-------|
| Transcripts scanned | 5 |
| Total candidate mentions | 17 |
| Exact canonical-name match | 16 (94%) |
| Case-insensitive match | 1 (6%) |
| Normalized/spelling match | 0 (0%) |
| Likely misspelling | 0 (0%) |
| Ambiguous mentions | 0 (0%) |
| Unique Pal names observed | 12 |
| Unique non-exact forms | 1 |

## Per-Transcript Results

| Video | Mentions | Unique Pals | Non-exact |
|-------|----------|-------------|-----------|
| lbdRYOk37hc | 3 | Nitewing (×2), Lifmunk | 0 |
| iM8Z05uoW08 | 10 | Cattiva, Direhowl (×2), Hangyu, Hoocrates, Lifmunk, Mammorest, Penking, Tombat | 0 |
| 6ZZE-0FiCg8 | 2 | Arsox, Broncherry | 0 |
| Ntf0K6RF7Tw | 1 | Chillet | 0 |
| Fzv4M8ArNEc | 1 | Chillet | 1 (lowercase) |

## Proposed Aliases

One alias proposed: `chillet` → `Chillet` (case-insensitive only). This is a trivial capitalization normalization by the auto-generated caption system. No spelling variants or ASR errors were observed.

## Answers

### 1. Do these five transcripts mostly use correct canonical Pal spelling?
**Yes — 94% exact matches.** The single non-exact match is a capitalization difference (lowercase "chillet"). There are zero spelling errors, zero ASR variants, and zero "Nightwing" occurrences across all 17 mentions.

### 2. Which names are repeatedly mistranscribed?
**None.** All 17 mentions use the correct canonical spelling. The only normalization needed is case (lowercase "chillet" → "Chillet").

### 3. Are variants mostly spacing/punctuation errors or phonetic substitutions?
**Not applicable** — no variants were observed. But based on the creator style (clear English, scripted guides), auto-generated captions handle Pal names well. No phonetic substitutions occurred.

### 4. Is an alias dictionary sufficient?
**Yes, but it would be almost empty.** One rule (case-insensitive matching) covers the only non-exact observation. A case-insensitive canonical-name lookup would handle 100% of observed mentions without any alias dictionary.

### 5. Is fuzzy matching needed at ingestion time, review time, or not at all?
**Not needed based on this sample.** Case-insensitive canonical-name matching is sufficient. Fuzzy matching would introduce false-positive risk (short Pal names like Mau, Nox, Swee matching ordinary words) without demonstrated benefit. Revisit only if future transcripts from non-native speakers or heavily accented creators show ASR errors.

## Recommendation

1. Use case-insensitive canonical-name matching as the primary entity resolution strategy.
2. Do not deploy fuzzy/Levenshtein matching for this corpus without evidence of need.
3. If ASR errors appear in future transcripts, add them as `recognition_variants` per the architecture (not as canonical aliases).
4. The proposed alias `chillet` should remain a study-local observation unless it recurs across independent transcripts.
