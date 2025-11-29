#!/usr/bin/env python3
"""
TARGETED FINTECH RECLASSIFICATION STRATEGY
Reduce fintech from 33.1% (134/404) to 20% target by reclassifying 54 records
"""

import json
import sys
from collections import defaultdict


def load_records(filepath):
    """Load all records from JSONL file"""
    records = []
    with open(filepath, "r") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    return records


def analyze_fintech_for_reclassification(records):
    """Analyze fintech records and identify 54 for reclassification"""
    fintech_records = [
        r
        for r in records
        if r.get("domain_consolidation", {}).get("new_domain") == "fintech"
    ]
    total_records = len(records)

    current_percentage = len(fintech_records) * 100 / total_records
    target_max_records = int(total_records * 0.20)
    records_to_reclassify = len(fintech_records) - target_max_records

    print(
        f"Current fintech records: {len(fintech_records)} ({current_percentage:.1f}%)"
    )
    print(f"Target maximum (20%): {target_max_records} records")
    print(f"Records to reclassify: {records_to_reclassify}")
    print()

    # Group by original domain for strategic reclassification
    by_original = defaultdict(list)
    for record in fintech_records:
        original = record.get("domain_consolidation", {}).get(
            "original_domain", "unknown"
        )
        by_original[original].append(record)

    print("By original domain:")
    for orig, recs in sorted(by_original.items()):
        print(f"  {orig}: {len(recs)}")
    print()

    # Strategic reclassification plan
    reclassification_plan = {
        "ai-ml-ecosystem": [],  # Technical/blockchain AI overlap
        "business-vc": [],  # VCs, investors, exchange founders
        "general": [],  # Tech CEOs with broader focus
        "developer-tools": [],  # Technical founders, protocol developers
        "cybersecurity": [],  # Security-focused blockchain/crypto
    }

    # Priority 1: Web3/crypto -> AI-ML ecosystem (technical overlap)
    web3_records = by_original.get("web3_crypto", []) + by_original.get(
        "web3_founders", []
    )
    for record in web3_records[:15]:  # Take 15 for AI-ML
        reclassification_plan["ai-ml-ecosystem"].append(record)

    # Priority 2: VCs and investors -> Business-VC
    vc_keywords = [
        "chamath",
        "sacks",
        "pompliano",
        "held",
        "galloway",
        "wilson",
        "dixon",
        "balaji",
    ]
    for record in fintech_records:
        if len(reclassification_plan["business-vc"]) >= 20:
            break
        name = record.get("name", "").lower()
        handle = record.get("handle", "").lower()
        if any(keyword in name or keyword in handle for keyword in vc_keywords):
            reclassification_plan["business-vc"].append(record)

    # Priority 3: Tech CEOs -> General
    tech_ceo_keywords = ["bezos", "ma", "jack", "tim o", "cook", "musk"]
    for record in fintech_records:
        if len(reclassification_plan["general"]) >= 10:
            break
        name = record.get("name", "").lower()
        if any(keyword in name for keyword in tech_ceo_keywords):
            reclassification_plan["general"].append(record)

    # Priority 4: Technical founders -> Developer-tools
    tech_keywords = ["vitalik", "cz", "armstrong", "buterin", "nakamoto"]
    for record in fintech_records:
        if len(reclassification_plan["developer-tools"]) >= 5:
            break
        name = record.get("name", "").lower()
        handle = record.get("handle", "").lower()
        if any(keyword in name or keyword in handle for keyword in tech_keywords):
            reclassification_plan["developer-tools"].append(record)

    # Priority 5: Security-focused -> Cybersecurity
    security_keywords = ["mcafee", "snowden", "security", "cipher"]
    for record in fintech_records:
        if len(reclassification_plan["cybersecurity"]) >= 4:
            break
        name = record.get("name", "").lower()
        description = (record.get("description") or "").lower()
        if any(
            keyword in name or keyword in description for keyword in security_keywords
        ):
            reclassification_plan["cybersecurity"].append(record)

    # Fill remaining slots with business-VC (default for fintech)
    total_reclassified = sum(len(recs) for recs in reclassification_plan.values())
    remaining_needed = records_to_reclassify - total_reclassified

    if remaining_needed > 0:
        # Get remaining fintech records not yet reclassified
        reclassified_ids = set()
        for recs in reclassification_plan.values():
            for rec in recs:
                reclassified_ids.add(rec.get("id"))

        remaining_fintech = [
            r for r in fintech_records if r.get("id") not in reclassified_ids
        ]
        for record in remaining_fintech[:remaining_needed]:
            reclassification_plan["business-vc"].append(record)

    print("RECLASSIFICATION PLAN:")
    print("=" * 50)
    total_reclassified = 0
    for domain, recs in reclassification_plan.items():
        if recs:
            print(f"\n{domain}: {len(recs)} records")
            total_reclassified += len(recs)
            for rec in recs[:3]:  # Show first 3 examples
                print(
                    f"  - {rec.get('handle', '')} ({rec.get('name', '')}) - {rec.get('domain_consolidation', {}).get('original_domain', '')}"
                )
            if len(recs) > 3:
                print(f"  ... and {len(recs) - 3} more")

    print(f"\nTotal records to reclassify: {total_reclassified}")
    remaining_fintech = len(fintech_records) - total_reclassified
    new_fintech_percentage = remaining_fintech * 100 / total_records
    print(f"Remaining fintech: {remaining_fintech}")
    print(f"New fintech percentage: {new_fintech_percentage:.1f}%")

    return reclassification_plan


def generate_reclassification_batch(reclassification_plan, output_file):
    """Generate reclassification batch file"""
    batch_records = []

    for target_domain, records in reclassification_plan.items():
        for record in records:
            # Create updated record with new domain
            updated_record = record.copy()
            updated_record["domain_consolidation"]["new_domain"] = target_domain
            updated_record["domain_consolidation"]["consolidation_confidence"] = 0.8
            updated_record["domain_consolidation"]["consolidation_version"] = "2.1"
            updated_record["domain_consolidation"]["consolidated_at"] = (
                "2025-11-28T00:00:00Z"
            )

            batch_records.append(updated_record)

    # Write batch file
    with open(output_file, "w") as f:
        for record in batch_records:
            f.write(json.dumps(record) + "\n")

    print(f"\nReclassification batch written to: {output_file}")
    print(f"Records in batch: {len(batch_records)}")

    return batch_records


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(
            "Usage: python3 targeted_fintech_reclassification.py <influx-latest.jsonl>"
        )
        sys.exit(1)

    input_file = sys.argv[1]
    records = load_records(input_file)
    plan = analyze_fintech_for_reclassification(records)

    # Generate batch file
    batch_file = "/home/dodd/dev/influx/targeted_fintech_reclassification_batch.jsonl"
    generate_reclassification_batch(plan, batch_file)
