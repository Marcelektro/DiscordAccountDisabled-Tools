#!/usr/bin/env python3

import argparse
import re
from pathlib import Path
import json

def extract_account_ids(eml_dir, output_dir):
    account_ids = set()
    eml_pattern = re.compile(r'App ID: (\d+)')

    skipped_eml_files = 0
    processed_eml_files = 0

    for eml_file in eml_dir.glob('*.eml'):
        with eml_file.open('r', encoding='utf-8') as f:
            content = f.read()
            processed_eml_files += 1
            matches = eml_pattern.findall(content)

            if not matches:
                print(f"[!] No account IDs found in `{eml_file}`")
                skipped_eml_files += 1
                continue

            account_ids.update(matches)

    print(f"[*] Processed {processed_eml_files} .eml files, skipped {skipped_eml_files}")

    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / 'account_ids.json'

    if output_file.exists():
        print(f"[!] Warning: `{output_file}` already exists")

        new_name = output_file.with_name(f"account_ids_{len(list(output_dir.glob('account_ids_*.json')))+1}.json")
        print(f"[i] Renaming to `{new_name}`")
        output_file = new_name


    with output_file.open('w', encoding='utf-8') as f:
        json.dump(sorted(map(int, account_ids)), f, indent=2)

    print(f"[*] Extracted {len(account_ids)} unique account IDs to `{output_file}`")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Extract account IDs from .eml files.')
    parser.add_argument('eml_dir', type=Path, help='Directory containing .eml files')
    parser.add_argument('output_dir', type=Path, help='Directory to save the output JSON file')

    args = parser.parse_args()
    extract_account_ids(args.eml_dir, args.output_dir)
