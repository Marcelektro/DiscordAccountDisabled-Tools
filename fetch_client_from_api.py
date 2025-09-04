#!/usr/bin/env python3

import argparse
import os
from pathlib import Path

import requests

# api routes
USERS_API_URL = "https://discord.com/api/v9/users/{}"
AVATAR_API_URL = "https://cdn.discordapp.com/avatars/{}/{}.png?size=1024"
BANNER_API_URL = "https://cdn.discordapp.com/banners/{}/{}.png?size=1024"
# nameplates
COLLECTIBLES_ANIMATED_API_URL = "https://cdn.discordapp.com/assets/collectibles/{}/asset.webm"
COLLECTIBLES_STATIC_API_URL = "https://cdn.discordapp.com/assets/collectibles/{}/static.png"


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


def save_asset_by_url(url, output_file):
    response = requests.get(url, stream=True)
    if response.status_code == 200:
        with open(output_file, 'wb') as f:
            for chunk in response.iter_content(1024):
                f.write(chunk)
        print(f"[*] Saved asset to `{output_file}`")
    else:
        print(f"[!] Failed to fetch asset from {url}: {response.status_code}: {response.text}")



def save_avatar_by_id(client_id, avatar_id, output_file):
    req_url = AVATAR_API_URL.format(client_id, avatar_id)
    return save_asset_by_url(req_url, output_file)

def save_banner_by_id(client_id, banner_id, output_file):
    req_url = BANNER_API_URL.format(client_id, banner_id)
    return save_asset_by_url(req_url, output_file)

def save_collectible_by_id(collectible_id, animated_file, static_file):

    # if ends with /, remove last / to avoid 404
    if collectible_id.endswith('/'):
        collectible_id = collectible_id[:-1]

    if animated_file:
        animated_url = COLLECTIBLES_ANIMATED_API_URL.format(collectible_id)
        save_asset_by_url(animated_url, animated_file)

    if static_file:
        static_url = COLLECTIBLES_STATIC_API_URL.format(collectible_id)
        save_asset_by_url(static_url, static_file)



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
                user_file = Path(args.output_dir) / f"{uid}.json"

                if os.path.exists(user_file):
                    print(f"[!] Warning: `{user_file}` already exists.")

                    new_name = user_file.with_name(f"{uid}_{len(list(Path(args.output_dir).glob(f'{uid}_*.json'))) + 1}.json")
                    print(f"[i] Renaming to `{new_name}`")
                    user_file = new_name

                with open(user_file, 'w', encoding='utf-8') as f:
                    import json
                    json.dump(client_info, f, indent=2)
                print(f"[*] Saved client info for user ID {uid} to `{user_file}`")


                user_avatar = client_info.get('avatar')

                if user_avatar:
                    avatar_file = Path(args.output_dir) / f"{uid}_{user_avatar}_avatar.png"

                    if avatar_file.exists():
                        print(f"[!] Skipping saving avatar: `{avatar_file}`.") # can skip cuz the filename is a hash (cant change unless the filename changes)
                    else:
                        save_avatar_by_id(client_id=uid, avatar_id=user_avatar, output_file=avatar_file)


                user_banner = client_info.get('banner')

                if user_banner:
                    banner_file = Path(args.output_dir) / f"{uid}_{user_banner}_banner.png"

                    if banner_file.exists():
                        print(f"[!] Skipping saving banner: `{banner_file}`.") # can skip cuz the filename is a hash (cant change unless the filename changes)
                    else:
                        save_banner_by_id(client_id=uid, banner_id=user_banner, output_file=banner_file)


                user_collectibles = client_info.get('collectibles', {})

                if user_collectibles and len(user_collectibles) > 0:
                    nameplate = user_collectibles.get('nameplate', {})

                    if nameplate:
                        anim_file = Path(args.output_dir) / f"{uid}_{nameplate.get('sku_id')}_nameplate.webm"
                        stat_file = Path(args.output_dir) / f"{uid}_{nameplate.get('sku_id')}_nameplate.png"

                        if anim_file.exists():
                            print(f"[!] Skipping saving nameplate animated: `{anim_file}`.")
                            anim_file = None
                        if stat_file.exists():
                            print(f"[!] Skipping saving nameplate static: `{stat_file}`.")
                            stat_file = None

                        save_collectible_by_id(collectible_id=nameplate.get('asset'), animated_file=anim_file, static_file=stat_file)

                    # idk what other collectibles there are xD

                print("-" * 20)

            print(f"User ID: {uid}")
            print(f"Username: {client_info.get('username')}#{client_info.get('discriminator')}")
            print(f"ID: {client_info.get('id')}")
            print(f"Avatar: {client_info.get('avatar')}")
            print(f"Bot: {client_info.get('bot', False)}")
            print("-" * 40)

