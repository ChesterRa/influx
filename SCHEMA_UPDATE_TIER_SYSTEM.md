# Schema Update - Tier System Implementation
**Date**: 2025-12-07
**Purpose**: Add Gold/Silver/Bronze tier classification per Phase 3 directive

## Proposed Schema Changes

### New Fields to Add:

1. **tier** (string) - Required
   - Values: "gold", "silver", "bronze"
   - Classification based on PeerA's directive

2. **tier_qualification** (object) - Required for Bronze/Silver
   - github_stars: number (for tool maintainers)
   - publications_count: number (for academics)
   - h_index: number (for academics)
   - conference_talks: array (for community leaders)

### Updated Record Structure:

```json
{
  "id": "44196397",
  "handle": "elonmusk",
  "name": "Elon Musk",
  // ... existing fields ...
  "tier": "gold",
  "tier_qualification": {
    "github_stars": null,
    "publications_count": null,
    "h_index": null,
    "conference_talks": []
  },
  "quality_score": 50,
  // ... rest of existing structure ...
}
```

### Tier Classification Rules:

#### Gold Tier:
- followers >= 50000 AND verified = true
- OR academic AND publications_count > 10
- Automatic qualification

#### Silver Tier:
- 25000 <= followers < 50000 AND verified = true
- OR 15000 <= followers < 25000 AND github_stars > 1000
- OR academic AND 5 < publications_count <= 10

#### Bronze Tier:
- 15000 <= followers < 25000 AND verified = true
- OR 5000 <= followers < 15000 AND academic AND publications_count > 0
- OR followers >= 30000 AND NOT verified BUT github_stars > 500

### Validation Rules:
1. All new records MUST have tier field
2. Bronze/Silver records MUST have at least one secondary qualification
3. Academic records MUST include publications_count and h_index
4. Tool maintainers MUST include github_stars
5. Conference speakers SHOULD include conference_talks array

### Migration Plan:
1. Update validation script to require tier field
2. Backfill existing records with tier classification:
   - Based on current followers and verification status
   - Set tier_qualification to null for existing records
3. Update all harvesting scripts to include tier logic
4. Add tier to pipeline_guard validation

### Implementation Priority:
- IMMEDIATE: Add to new Developer Tools harvest
- TODAY: Update validation script
- TOMORROW: Backfill existing records

Ready for immediate implementation per PeerA's directive.

---
*Schema Update - Phase 3 Implementation*