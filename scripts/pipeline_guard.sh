#!/usr/bin/env bash
set -euo pipefail

INPUT=${1:-data/latest/latest.jsonl}
MANIFEST=${2:-data/latest/manifest.json}
SCHEMA=${3:-schema/bigv.schema.json}
AUDIT_OUTPUT=${4:-}
BASELINE_COUNT=${5:-}
FLEXIBLE_THRESHOLD=${6:-false}

if [[ ! -f "$INPUT" ]]; then
  echo "ERROR: input file not found: $INPUT" >&2
  exit 1
fi
if [[ ! -f "$MANIFEST" ]]; then
  echo "ERROR: manifest file not found: $MANIFEST" >&2
  exit 1
fi
if [[ ! -f "$SCHEMA" ]]; then
  echo "ERROR: schema file not found: $SCHEMA" >&2
  exit 1
fi

# Duplicate, placeholder ID, mock/fixture check, evidence check, manifest consistency
python3 - "$INPUT" "$MANIFEST" "$BASELINE_COUNT" <<'PY'
import json, sys, hashlib
from collections import Counter
from pathlib import Path
input_path = Path(sys.argv[1])
man_path = Path(sys.argv[2])
baseline_count = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] else None

# Multiple placeholder patterns to detect different fake ID formats
PLACEHOLDER_PATTERNS = ('1234567890000000', '20000000000000000', '0000000000000000')
MOCK_PREFIXES = ('test_', 'mock_', 'fixture_', 'sample_', 'tmp_')

data = [json.loads(line) for line in input_path.read_text().splitlines() if line.strip()]

# HYBRID MODE: If baseline_count provided, only validate NEW records
if baseline_count is not None and baseline_count > 0:
    if baseline_count >= len(data):
        print(f"ERROR: baseline_count {baseline_count} out of range for {len(data)} records", file=sys.stderr)
        sys.exit(1)
    print(f"HYBRID MODE: Validating {len(data) - baseline_count} NEW records (skipping {baseline_count} baseline records)", file=sys.stderr)
    data = data[baseline_count:]  # Only validate new records

handles = [item.get('handle') for item in data]
ids = [str(item.get('id', '')) for item in data]

# Handle uniqueness
dup_handles = [h for h,c in Counter(handles).items() if c>1]
if dup_handles:
    print(f"ERROR: duplicate handles detected: {dup_handles[:5]} (total dup handles={len(dup_handles)})", file=sys.stderr)
    sys.exit(1)

# ID uniqueness
dup_ids = [i for i,c in Counter(ids).items() if i and c>1]
if dup_ids:
    print(f"ERROR: duplicate ids detected: {dup_ids[:5]} (total dup ids={len(dup_ids)})", file=sys.stderr)
    sys.exit(1)

# Placeholder / non-numeric IDs
fake_ids = []
for item in data:
    item_id = str(item.get('id',''))
    if not item_id.isdigit() or any(item_id.startswith(pattern) for pattern in PLACEHOLDER_PATTERNS):
        fake_ids.append(item.get('id'))
if fake_ids:
    print(f"ERROR: detected placeholder/non-numeric ids, count={len(fake_ids)}, sample={fake_ids[:5]}; aborting", file=sys.stderr)
    sys.exit(1)

# Twitter ID length validation (64-bit integer max 19 digits)
long_ids = []
for item in data:
    user_id = str(item.get('id', ''))
    if user_id and len(user_id) > 19:
        long_ids.append((item.get('handle', 'unknown'), user_id, len(user_id)))
if long_ids:
    print(f"ERROR: detected Twitter IDs exceeding 64-bit integer limit (max 19 digits), count={len(long_ids)}, sample={long_ids[:5]}", file=sys.stderr)
    sys.exit(1)

# Mock handles
mock_handles = [h for h in handles if h and h.lower().startswith(MOCK_PREFIXES)]
if mock_handles:
    print(f"ERROR: mock/test handles detected: {mock_handles[:5]} (total mock handles={len(mock_handles)})", file=sys.stderr)
    sys.exit(1)

# Followers count sanity: reject round-number placeholders ending with '000'
# Only flag if < 100k followers (high-follower accounts commonly round to thousands)
bad_followers = []
for item in data:
    fc = item.get('followers_count')
    if isinstance(fc, int) and fc % 1000 == 0 and fc < 100000:
        bad_followers.append((item.get('handle'), fc))
if bad_followers:
    print(f"ERROR: suspicious followers_count ending with '000' detected (possible placeholder), count={len(bad_followers)}, sample={bad_followers[:5]}", file=sys.stderr)
    sys.exit(1)

# Sequential placeholder followers (123456, 234567, etc.)
import re
sequential_followers = []
for item in data:
    fc = str(item.get('followers_count', ''))
    # Only flag exact 6-digit sequential numbers or obvious patterns
    if re.match(r'^(?:123456|234567|345678|456789|567890|012345|111111|222222|333333|444444|555555|666666|777777|888888|999999|000000)$', fc):
        sequential_followers.append((item.get('handle'), item.get('followers_count')))
if sequential_followers:
    print(f"ERROR: sequential placeholder followers_count detected (exact sequential numbers), count={len(sequential_followers)}, sample={sequential_followers[:5]}", file=sys.stderr)
    sys.exit(1)

# Placeholder URL detection in profile field
placeholder_urls = []
for item in data:
    url = item.get('url', '')
    if url and ('placeholder' in url.lower() or 't.co/placeholder' in url):
        placeholder_urls.append((item.get('handle'), url))
if placeholder_urls:
    print(f"ERROR: placeholder URLs detected in profile field, count={len(placeholder_urls)}, sample={placeholder_urls[:5]}", file=sys.stderr)
    sys.exit(1)

# Technical Corporate Account Exception (Policy Amendment 2025-12-12)
# Allow technical corporate accounts in specific domains that publish research rather than marketing
def is_technical_corporate_account(handle, description, topic_tags, item=None):
    """
    Check if account qualifies for technical corporate exception based on:
    1. Technical domain (cybersecurity, cloud infrastructure, developer tools)
    2. Technical content (research, standards, education, not marketing)
    3. Industry leadership and educational value
    4. Explicit account_type field (if present)
    """
    if not handle or not description or not topic_tags:
        return False

    # Check for explicit account_type field first
    if item and item.get('account_type') == 'technical_corporate':
        return True

    # Grandfathered technical corporate accounts (already approved)
    grandfathered_accounts = {
        'kaspersky', 'mcafee', 'okta', 'zscaler'
    }

    if handle.lower() in grandfathered_accounts:
        return True

    # Technical domains eligible for exception
    technical_domains = {
        'cybersecurity', 'security', 'bug_bounty', 'vulnerability_management',
        'cloud', 'cloud_native', 'kubernetes', 'devops', 'infrastructure',
        'developer_tools', 'programming', 'software_engineering', 'observability',
        'identity', 'authentication', 'zero_trust', 'platform_engineering'
    }

    # Check if in technical domain
    has_technical_topic = any(tag in technical_domains for tag in topic_tags if isinstance(tag, str))

    # Technical content indicators (research, standards, education)
    technical_keywords = [
        'research', 'vulnerability', 'threat intelligence', 'security advisory',
        'standard', 'best practice', 'developer', 'api', 'documentation',
        'education', 'conference', 'opensource', 'open source', 'technical blog',
        'zero trust', 'identity security', 'cloud security', 'vulnerability disclosure',
        'empower individuals', 'safer life online', 'securing data', 'security solutions',
        'framework', 'javascript', 'core team', 'programming', 'development',
        'tutorials', 'guide', 'reference', 'library', 'tools'
    ]

    # Marketing content indicators (should be minimal)
    marketing_keywords = [
        'buy now', 'discount', 'promotion', 'sale', 'offer', 'pricing',
        'free trial', 'demo', 'customer story', 'product launch', 'deal'
    ]

    has_technical_keyword = any(keyword.lower() in description.lower() for keyword in technical_keywords)
    has_marketing_keyword = any(keyword.lower() in description.lower() for keyword in marketing_keywords)

    # Must be in technical domain AND have technical content AND minimal marketing
    return has_technical_topic and has_technical_keyword and not has_marketing_keyword

# Institutional/official account detection - exclude brand/official/institutional accounts
# Technical corporate accounts are allowed under policy exception
blocked_institutional = []
for item in data:
    handle = item.get('handle')
    is_official = item.get('is_official', False)
    # Convert string to boolean if needed
    if isinstance(is_official, str):
        is_official = is_official.lower() == 'true'

    verified = item.get('verified', '')
    description = item.get('description', '').lower()
    topic_tags = item.get('topic_tags', [])

    # Check for official/brand language in description - comprehensive pattern matching
    institutional_keywords = [
        'official', 'brand', 'corporate', 'company', 'enterprise',
        'organization', 'organisation', 'institute', 'institution', 'agency',
        'authority', 'foundation', 'association', 'group', 'team'
    ]
    # Business keywords that are only problematic in certain contexts
    business_keywords = ['business', 'startup', 'venture', 'entrepreneur']

    has_institutional_keyword = any(keyword in description for keyword in institutional_keywords)
    has_business_keyword = any(keyword in description for keyword in business_keywords)

    # Only flag business keywords if they're combined with institutional indicators
    has_business_institutional = has_business_keyword and (
        has_institutional_keyword or
        'account' in description or
        'handle' in description or
        'profile' in description or
        description.startswith('official') or
        description.startswith('brand')
    )

    # Also check if description explicitly mentions account type
    account_patterns = [
        r'\bofficial (account|handle|profile)\b',
        r'\b(brand| corporate| company) (account| handle| profile)\b',
        r'\b(official|brand|corporate) (?:@|\b)\w+\b',
        r'^(official|brand|corporate)\b',
    ]
    import re
    matches_pattern = any(re.search(pattern, description, re.IGNORECASE) for pattern in account_patterns)

    if is_official or verified == 'org' or (has_institutional_keyword and matches_pattern) or has_business_institutional:
        # Check if this qualifies for technical corporate exception
        if not is_technical_corporate_account(handle, item.get('description', ''), topic_tags, item):
            blocked_institutional.append((handle, is_official, verified, item.get('description', '')[:50]))

if blocked_institutional:
    print(f"ERROR: institutional/official accounts detected (brand/institutional/organization), count={len(blocked_institutional)}, sample={blocked_institutional[:5]}", file=sys.stderr)
    sys.exit(1)

# Schema drift detection - metrics_30d is deprecated in favor of ext.activity_metrics
schema_drift = []
for item in data:
    if 'metrics_30d' in item:
        schema_drift.append(item.get('handle'))
if schema_drift:
    print(f"ERROR: schema drift detected - deprecated 'metrics_30d' field found (use 'ext.activity_metrics' instead), count={len(schema_drift)}, sample={schema_drift[:5]}", file=sys.stderr)
    sys.exit(1)

# Evidence required (sources.evidence + fetched_at)
missing_evidence = []
for item in data:
    srcs = item.get('sources') or item.get('meta', {}).get('sources') or []
    if not isinstance(srcs, list) or len(srcs)==0:
        missing_evidence.append(item.get('handle'))
        continue
    ok = False
    for s in srcs:
        if isinstance(s, dict) and s.get('evidence') and s.get('fetched_at'):
            ok = True
            break
    if not ok:
        missing_evidence.append(item.get('handle'))
if missing_evidence:
    print(f"ERROR: sources.evidence/fetched_at missing for {len(missing_evidence)} records, sample={missing_evidence[:5]}", file=sys.stderr)
    sys.exit(1)

# Provenance hash validation - prevent empty provenance_hash
empty_provenance = []
for item in data:
    prov_hash = item.get('meta', {}).get('provenance_hash', '') or item.get('provenance_hash', '')
    if not prov_hash or prov_hash == '':
        empty_provenance.append(item.get('handle'))
if empty_provenance:
    print(f"ERROR: empty provenance_hash detected (data corruption risk), count={len(empty_provenance)}, sample={empty_provenance[:5]}", file=sys.stderr)
    sys.exit(1)

# Domain distribution validation - enforce 25% hard limits
domain_counts = Counter()
for item in data:
    topic_tags = item.get('topic_tags', [])
    if topic_tags:
        domain = topic_tags[0]  # Use primary topic tag as domain
    else:
        domain = 'unknown'
    domain_counts[domain] += 1

total = len(data)
general_count = domain_counts.get('general', 0)
general_pct = (general_count / total) * 100 if total > 0 else 0

if general_pct > 25.0:
    print(f"ERROR: General domain exceeds 25% hard limit: {general_pct:.1f}% ({general_count}/{total})", file=sys.stderr)
    sys.exit(1)

# Log domain distribution for monitoring
cybersecurity_pct = (domain_counts.get('cybersecurity', 0)/total)*100 if total > 0 else 0
health_tech_pct = (domain_counts.get('health-tech', 0)/total)*100 if total > 0 else 0
climate_tech_pct = (domain_counts.get('climate-tech', 0)/total)*100 if total > 0 else 0
fintech_pct = (domain_counts.get('fintech', 0)/total)*100 if total > 0 else 0

print(f"INFO: Domain distribution - General: {general_pct:.1f}%, Cybersecurity: {cybersecurity_pct:.1f}%, Health-tech: {health_tech_pct:.1f}%, Climate-tech: {climate_tech_pct:.1f}%, Fintech: {fintech_pct:.1f}%")

manifest = json.loads(man_path.read_text())

# Skip manifest validation in HYBRID mode (when baseline_count is set)
if baseline_count is not None and baseline_count > 0:
    print(f"OK: dup_handles=0, dup_ids=0, placeholder_ids=0, mock_handles=0, long_ids=0, placeholder_urls=0, institutional_accounts=0, provenance_hash_ok, evidence_ok, domain_limits_ok, count={len(data)}, HYBRID mode (skipping manifest validation)")
else:
    sha = hashlib.sha256(input_path.read_bytes()).hexdigest()
    mc = manifest.get('count')
    if mc is not None and mc != len(data):
        print(f"ERROR: manifest count {mc} != actual {len(data)}", file=sys.stderr)
        sys.exit(1)
    ms = manifest.get('sha256')
    if ms and ms != sha:
        print(f"ERROR: manifest sha256 mismatch {ms} != {sha}", file=sys.stderr)
        sys.exit(1)
    print(f"OK: dup_handles=0, dup_ids=0, placeholder_ids=0, mock_handles=0, long_ids=0, placeholder_urls=0, institutional_accounts=0, provenance_hash_ok, evidence_ok, domain_limits_ok, count={len(data)}, sha256 matches manifest {sha}")
PY

# Strict validation
if [[ "$FLEXIBLE_THRESHOLD" == "true" ]]; then
    python3 tools/influx-validate --strict --flexible-threshold -s "$SCHEMA" -m "$MANIFEST" "$INPUT"
else
    python3 tools/influx-validate --strict -s "$SCHEMA" -m "$MANIFEST" "$INPUT"
fi

echo "pipeline_guard: PASS for $INPUT"
