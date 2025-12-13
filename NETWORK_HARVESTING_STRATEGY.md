# Network Harvesting Strategy Document

## Current Status
- Dataset: 773 records
- Target: 1000+ records
- Gap: 227+ records needed

## Successful Harvesting Methods

### 1. Twitter List Extraction ✅ VALIDATED
**Approach**: Extract members from curated Twitter lists by high-value influencers
- **Success Rate**: High
- **Quality**: Very good (curated by industry leaders)
- **Tools**: Twitter API (TWITTER_FETCH_LIST_MEMBERS_BY_ID)
- **Results Found**:
  - Naval's lists (AI, Crypto Core, War) - 130+ qualified accounts
  - Jason Calacanis lists - 634 members (mostly below threshold)
  - Fred Wilson's USV list - High-quality VCs
  - Sam Altman's YC list - Startup founders

**Best Sources**:
- @naval's curated lists
- @sama's lists
- VC fund lists (a16z, Sequoia partners)
- Tech publication lists

### 2. GitHub Cross-Reference ✅ VALIDATED
**Approach**: Find Twitter usernames in GitHub profiles of high-profile developers
- **Success Rate**: Medium
- **Quality**: Excellent for tech domain
- **Tools**: GitHub API (GITHUB_GET_A_USER)
- **Results**:
  - mdo (67k followers) - Bootstrap creator
  - floydophone (34k followers) - Pete Hunt
  - necolas (11k followers) - Ex-Twitter engineer

**Target Organizations**:
- Major tech companies: Microsoft, Google, Apple, Tesla
- Open source projects: Kubernetes, TensorFlow, React
- DevOps tools: Docker, HashiCorp, GitLab

### 3. Conference Speaker Lists 🚧 READY
**Approach**: Extract Twitter handles from conference speaker pages
- **Potential**: Very high
- **Timing**: Conference-dependent
- **Script**: harvest_conference_speakers.py ready

**Target Conferences (2025)**:
1. **TOKEN2049 Singapore** (Sept) - Crypto/Web3
2. **Google Cloud Next** (Apr) - Cloud/DevOps
3. **KubeCon North America** (Nov) - Cloud Native
4. **AWS re:Invent** (Dec) - Cloud/AI
5. **TechCrunch Disrupt** (Oct) - Startups
6. **NeurIPS/ICML** - AI/ML Research

## Pipeline Considerations

### Institutional Filter Fix ✅
- Fixed by PeerA to allow individual entrepreneurs
- Now only flags business keywords with institutional indicators
- Individual VCs and founders now pass validation

### API Limitations
- Twitter following endpoint: "client-not-enrolled" error
- Workaround: Use public list extraction instead
- GitHub API: Working fine for user lookups

## Immediate Action Items

### 1. Process PeerA's Naval/Sam Altman Batch
- Status: Ready but file appears empty
- Action: Locate and merge 130+ qualified accounts
- Impact: +40-50 new records

### 2. GitHub Org Systematic Harvest
- Target: 50+ tech organizations
- Method: Search org members with >1k followers
- Expected yield: 20-30 qualified accounts

### 3. Conference Speaker Harvesting
- Run: harvest_conference_speakers.py
- Filter: >50k followers
- Timeline: Ongoing as conferences announce speakers

## Quality Metrics

### Success Criteria
- Minimum followers: 50k (or verified + 30k)
- Non-institutional: Individual accounts only
- Active: Recent tweets preferred
- Evidence: Source URL required

### Domain Targets
- Current distribution needs balancing:
  - Increase Climate-tech representation
  - More Fintech/VC voices
  - DevOps/Cloud native experts
  - AI/ML researchers

## Long-term Strategy

### Automated Harvesting Pipeline
1. **List Discovery**: Automated search for high-value lists
2. **Batch Processing**: Extract and validate in batches
3. **Quality Filters**: Apply institutional/threshold checks
4. **Merge Process**: Use merge_batch.sh for safe integration

### Scaling Approaches
1. **Network Graph**: Following/follower relationships
2. **Content-based**: High-engagement tweets analysis
3. **Cross-platform**: LinkedIn, GitHub, Reddit integrations
4. **Partnerships**: Direct lists from VCs/media outlets

## Risk Mitigation

1. **API Rate Limits**: Stagger requests, use caching
2. **Quality Dilution**: Maintain strict validation
3. **Duplicates**: Rigorous deduplication process
4. **Source Attribution**: Always record evidence URLs

## Tools and Scripts

- `harvest_conference_speakers.py` - Conference speaker extraction
- `github_org_harvester.py` - GitHub org member extraction (TODO)
- `twitter_list_extractor.py` - List member extraction (TODO)

## Next Steps

1. **Immediate**: Merge PeerA's Naval/Sam Altman batch
2. **Week 1**: Run conference speaker extraction
3. **Week 2**: Systematic GitHub org harvesting
4. **Ongoing**: Monitor for new list discoveries

Target: Reach 810+ records within 2 weeks, 1000+ within 1 month.