#!/usr/bin/env python3
"""
Clean batch file - Remove duplicates and accounts already in main dataset
"""

import json
import sys
import hashlib
from datetime import datetime

def load_dataset(filename):
    """Load existing dataset"""
    dataset = {}
    try:
        with open(filename, 'r') as f:
            for line in f:
                data = json.loads(line.strip())
                handle = data.get('handle', data.get('username', ''))
                if handle:
                    dataset[handle] = data
    except FileNotFoundError:
        pass
    return dataset

def clean_batch(batch_file):
    """Clean batch file by removing duplicates"""
    # Load existing dataset
    dataset = load_dataset('/home/dodd/dev/influx/data/release/influx-latest.jsonl')

    # Load batch
    batch_accounts = []
    with open(batch_file, 'r') as f:
        for line in f:
            data = json.loads(line.strip())
            batch_accounts.append(data)

    # Track duplicates
    seen_handles = set()
    duplicates_in_batch = 0
    new_accounts = []
    already_in_dataset = 0

    for account in batch_accounts:
        handle = account.get('handle', account.get('username', ''))

        if not handle:
            continue

        # Check if already seen in batch
        if handle in seen_handles:
            duplicates_in_batch += 1
            continue

        # Check if already in dataset
        if handle in dataset:
            already_in_dataset += 1
            continue

        seen_handles.add(handle)
        new_accounts.append(account)

    # Generate cleaned batch filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    cleaned_file = batch_file.replace('.jsonl', f'_cleaned_{timestamp}.jsonl')

    # Write cleaned batch
    with open(cleaned_file, 'w') as f:
        for account in new_accounts:
            f.write(json.dumps(account) + '\n')

    print(f"Original batch: {len(batch_accounts)} accounts")
    print(f"Duplicate in batch: {duplicates_in_batch}")
    print(f"Already in dataset: {already_in_dataset}")
    print(f"New unique accounts: {len(new_accounts)}")
    print(f"Cleaned batch written to: {cleaned_file}")

    return cleaned_file, len(new_accounts)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 clean_batch.py <batch_file>")
        sys.exit(1)

    batch_file = sys.argv[1]
    cleaned_file, count = clean_batch(batch_file)

    if count == 0:
        print("No new accounts to add!")
    else:
        print(f"\nReady to merge {count} new accounts")