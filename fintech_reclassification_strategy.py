#!/usr/bin/env python3
"""
FINTECH RECLASSIFICATION STRATEGY
Analysis and reclassification plan for fintech over-representation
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


def analyze_fintech_records(records):
    """Analyze fintech records for reclassification opportunities"""
    fintech_records = [
        r
        for r in records
        if r.get("domain_consolidation", {}).get("new_domain") == "fintech"
    ]

    print(f"Total fintech records: {len(fintech_records)}")
    print(f"Total records: {len(records)}")
    print(
        f"Current fintech percentage: {len(fintech_records) * 100 / len(records):.1f}%"
    )
    print()

    # Group by original domain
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

    # Analyze reclassification potential
    reclassification_plan = {
        "ai-ml-ecosystem": [],
        "business-vc": [],
        "general": [],
        "developer-tools": [],
        "cybersecurity": [],
        "climate-tech": [],
        "health-tech": [],
        "media": [],
    }

    for record in fintech_records:
        handle = record.get("handle", "")
        name = record.get("name", "")
        description = record.get("description", "") or ""
        original = record.get("domain_consolidation", {}).get("original_domain", "")

        # Web3/crypto founders -> AI-ML ecosystem (technical/blockchain AI overlap)
        if original in ["web3_crypto", "web3_founders"]:
            if any(
                keyword in name.lower() for keyword in ["vitalik", "andreas", "balaji"]
            ):
                reclassification_plan["ai-ml-ecosystem"].append(record)
            else:
                reclassification_plan["business-vc"].append(record)

        # VCs and investors -> Business-VC
        elif any(
            keyword in name.lower()
            for keyword in ["chamath", "sacks", "pompliano", "held", "galloway"]
        ):
            reclassification_plan["business-vc"].append(record)

        # Exchange founders/CEOs -> Business-VC
        elif any(
            keyword in name.lower() for keyword in ["cz", "armstrong", "winklevoss"]
        ):
            reclassification_plan["business-vc"].append(record)

        # Tech CEOs with broader focus -> General
        elif any(
            keyword in name.lower() for keyword in ["bezos", "ma", "jack", "tim o"]
        ):
            reclassification_plan["general"].append(record)

        # Technical founders -> Developer-tools
        elif (
            any(
                keyword in description.lower()
                for keyword in ["developer", "engineer", "code", "protocol"]
            )
            if description
            else False
        ):
            reclassification_plan["developer-tools"].append(record)

        # Default to business-vc for remaining fintech
        else:
            reclassification_plan["business-vc"].append(record)

    print("RECLASSIFICATION PLAN:")
    print("=" * 50)
    total_reclassified = 0
    for domain, recs in reclassification_plan.items():
        if recs:
            print(f"\n{domain}: {len(recs)} records")
            total_reclassified += len(recs)
            for rec in recs[:5]:  # Show first 5 examples
                print(
                    f"  - {rec.get('handle', '')} ({rec.get('name', '')}) - {rec.get('domain_consolidation', {}).get('original_domain', '')}"
                )
            if len(recs) > 5:
                print(f"  ... and {len(recs) - 5} more")

    print(f"\nTotal records to reclassify: {total_reclassified}")
    remaining_fintech = len(fintech_records) - total_reclassified
    new_total = len(records)
    new_fintech_percentage = remaining_fintech * 100 / new_total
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
        print("Usage: python3 fintech_reclassification.py <influx-latest.jsonl>")
        sys.exit(1)

    input_file = sys.argv[1]
    records = load_records(input_file)
    plan = analyze_fintech_records(records)

    # Generate batch file
    batch_file = "/home/dodd/dev/influx/fintech_reclassification_batch.jsonl"
    generate_reclassification_batch(plan, batch_file)
