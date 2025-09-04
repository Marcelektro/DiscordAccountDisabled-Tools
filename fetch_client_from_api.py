#!/usr/bin/env python3

import argparse
import os
import time
from pathlib import Path

import requests

# api routes
USERS_API_URL = "https://discord.com/api/v9/users/{}"
AVATAR_API_URL = "https://cdn.discordapp.com/avatars/{}/{}.png?size=1024"
BANNER_API_URL = "https://cdn.discordapp.com/banners/{}/{}.png?size=1024"
# nameplates
COLLECTIBLES_ANIMATED_API_URL = "https://cdn.discordapp.com/assets/collectibles/{}/asset.webm"
COLLECTIBLES_STATIC_API_URL = "https://cdn.discordapp.com/assets/collectibles/{}/static.png"
AVATAR_DECORATION_API_URL = "https://cdn.discordapp.com/avatar-decoration-presets/{}.png?size=1024&passthrough=true"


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
    pass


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
    pass

def save_avatar_decoration_by_id(decoration_id, output_file):
    req_url = AVATAR_DECORATION_API_URL.format(decoration_id)
    return save_asset_by_url(req_url, output_file)


def perform_full_user_dump(client_info, user_id, output_dir):

    if client_info.get('id') != str(user_id): # sanity check
        print(f"[!] Error: Mismatched user ID in client info for {user_id}, skipping dump.")
        return

    user_file = output_dir / f"{user_id}.json"

    if os.path.exists(user_file):
        print(f"[!] Warning: `{user_file}` already exists.")

        new_name = user_file.with_name(f"{user_id}_{len(list(output_dir.glob(f'{user_id}_*.json'))) + 1}.json")
        print(f"[i] Renaming to `{new_name}`")
        user_file = new_name

    with open(user_file, 'w', encoding='utf-8') as f:
        import json
        json.dump(client_info, f, indent=2)
    print(f"[*] Saved client info for user ID {user_id} to `{user_file}`")


    user_avatar = client_info.get('avatar')

    if user_avatar:
        avatar_file = output_dir / f"{user_id}_{user_avatar}_avatar.png"

        if avatar_file.exists():
            print(f"[!] Skipping saving avatar: `{avatar_file}`.") # can skip cuz the filename is a hash (cant change unless the filename changes)
        else:
            save_avatar_by_id(client_id=user_id, avatar_id=user_avatar, output_file=avatar_file)


    user_banner = client_info.get('banner')

    if user_banner:
        banner_file = output_dir / f"{user_id}_{user_banner}_banner.png"

        if banner_file.exists():
            print(f"[!] Skipping saving banner: `{banner_file}`.") # can skip cuz the filename is a hash (cant change unless the filename changes)
        else:
            save_banner_by_id(client_id=user_id, banner_id=user_banner, output_file=banner_file)


    user_collectibles = client_info.get('collectibles', {})

    if user_collectibles and len(user_collectibles) > 0:
        nameplate = user_collectibles.get('nameplate', {})

        if nameplate:
            sku_id = nameplate.get('sku_id')
            anim_file = output_dir / f"{user_id}_{sku_id}_nameplate.webm"
            stat_file = output_dir / f"{user_id}_{sku_id}_nameplate.png"

            if anim_file.exists():
                print(f"[!] Skipping saving nameplate animated: `{anim_file}`.")
                anim_file = None
            if stat_file.exists():
                print(f"[!] Skipping saving nameplate static: `{stat_file}`.")
                stat_file = None

            save_collectible_by_id(collectible_id=nameplate.get('asset'), animated_file=anim_file, static_file=stat_file)

        # don't know what other collectibles there are xD


    user_avatar_decoration = client_info.get('avatar_decoration_data')

    if user_avatar_decoration:
        sku_id = user_avatar_decoration.get('sku_id')
        asset = user_avatar_decoration.get('asset')

        decoration_file = output_dir / f"{user_id}_{sku_id}_avatar_decoration.png" # even tho it's a png, it's animated (HOW XD) (open it in a browser to see)

        if decoration_file.exists():
            print(f"[!] Skipping saving avatar decoration: `{decoration_file}`.")
        else:
            save_avatar_decoration_by_id(decoration_id=asset, output_file=decoration_file)

    pass


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Fetch client info from Discord API using user IDs.')
    parser.add_argument('-y', '--yes', action='store_true', help='Assume yes to all prompts (optional)')
    parser.add_argument('-o', '--output-dir', type=str, help='Directory to save output files (optional)')
    parser.add_argument('-f', '--file', type=str, help='File containing JSON array of user IDs to fetch info for (optional)')
    parser.add_argument('user_ids', type=int, nargs='*', help='List of user IDs to fetch info for')

    args = parser.parse_args()

    yes_to_all = args.yes

    bot_token = os.environ.get("DISCORD_BOT_TOKEN")

    if not bot_token:
        print("[!] Please set the DISCORD_BOT_TOKEN environment variable.")
        exit(1)

    # list of user ids to process
    user_ids = []

    # add user ids from command line
    if args.user_ids:
        user_ids.extend(args.user_ids)

    # add user ids from file
    if args.file:
        if not os.path.exists(args.file):
            print(f"[!] File `{args.file}` does not exist.")
            exit(1)

        if not args.output_dir:
            print(f"[!] Please specify an output directory when using --file option.")
            exit(1)

        with open(args.file, 'r', encoding='utf-8') as ids_f:
            import json
            try:
                file_user_ids = json.load(ids_f)
                if not isinstance(file_user_ids, list):
                    print(f"[!] Error: JSON file must contain an array of user IDs.")
                    exit(1)

                for uid in file_user_ids:
                    try:
                        user_ids.append(int(uid)) # ensure it's an int
                    except ValueError:
                        print(f"[!] Warning: Skipping invalid user ID `{uid}` in file.")

            except json.JSONDecodeError as e:
                print(f"[!] Error parsing JSON file: {e}")
                exit(1)

    out_dir = Path(args.output_dir) if args.output_dir else None

    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        print(f"[*] Output directory set to `{out_dir}`")

    if not user_ids:
        print("[!] No user IDs provided.")
        exit(1)

    print(f"[*] Fetching info for {len(user_ids)} user(s).")

    if len(user_ids) > 1 and not yes_to_all:
        resp = input(f"[?] You are about to fetch info for {len(user_ids)} users. This may take a while due to rate limits. Continue? (y/N): ")
        if not resp.lower() in ['y', 'yes']:
            print("[*] Aborting.")
            exit(0)

    for uid in user_ids:
        cl_info = fetch_client_info(bot_auth_token=bot_token, user_id=uid)
        if not cl_info:
            print(f"[!] Skipping {uid} due to fetch error.")
            continue

        print("-" * 40)

        if out_dir:
            perform_full_user_dump(client_info=cl_info, user_id=uid, output_dir=out_dir)
            print("-" * 20)

        print(f"User ID: {uid}")
        print(f"Username: {cl_info.get('username')}#{cl_info.get('discriminator')}")
        print(f"ID: {cl_info.get('id')}")
        print(f"Avatar: {cl_info.get('avatar')}")
        print(f"Bot: {cl_info.get('bot', False)}")
        print("-" * 40)

        if len(user_ids) > 1:
            time.sleep(1) # goofy ratelimit handling xD

    pass

