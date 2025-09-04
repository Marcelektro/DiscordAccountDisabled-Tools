#!/usr/bin/env python3

import argparse
import os
from pathlib import Path

import requests

# api routes
USERS_API_URL = "https://discord.com/api/v9/users/{}"


def fetch_client_info(bot_auth_token, user_id):
    headers = {
        "User-Agent": "discordAccountDisabled (v0.1)",
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Authorization": f"Bot {bot_auth_token}"
    }

    response = requests.get(USERS_API_URL.format(user_id), headers=headers)

    if response.status_code == 200:
        return response.json()
    else:
        print(f"[!] Failed to fetch data for user ID {user_id}: {response.status_code}: {response.text}")
        return None


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Fetch client info from Discord API using user IDs.')
    parser.add_argument('-o', '--output-dir', type=str, help='Directory to save output files (optional)')
    parser.add_argument('user_ids', type=int, nargs='+', help='List of user IDs to fetch info for')

    args = parser.parse_args()

    bot_token = os.environ.get("DISCORD_BOT_TOKEN")

    if not bot_token:
        print("[!] Please set the DISCORD_BOT_TOKEN environment variable.")
        exit(1)

    if args.output_dir:
        os.makedirs(args.output_dir, exist_ok=True)

    for uid in args.user_ids:
        client_info = fetch_client_info(bot_auth_token=bot_token, user_id=uid)
        if client_info:

            print("-" * 40)

            if args.output_dir:
                output_file = Path(args.output_dir) / f"{uid}.json"

                if os.path.exists(output_file):
                    print(f"[!] Warning: `{output_file}` already exists.")

                    new_name = output_file.with_name(f"{uid}_{len(list(Path(args.output_dir).glob(f'{uid}_*.json')))+1}.json")
                    print(f"[i] Renaming to `{new_name}`")
                    output_file = new_name

                with open(output_file, 'w', encoding='utf-8') as f:
                    import json
                    json.dump(client_info, f, indent=2)
                print(f"[*] Saved client info for user ID {uid} to `{output_file}`")

                print("-" * 20)

            print(f"User ID: {uid}")
            print(f"Username: {client_info.get('username')}#{client_info.get('discriminator')}")
            print(f"ID: {client_info.get('id')}")
            print(f"Avatar: {client_info.get('avatar')}")
            print(f"Bot: {client_info.get('bot', False)}")
            print("-" * 40)

