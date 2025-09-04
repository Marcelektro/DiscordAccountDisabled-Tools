# Discord "Account Disabled" Email Parser

A set of scripts to quickly parse and extract information from Discord emails.


## Background

On Aug 19th 2025 at 3 AM UTC+2, I received over 100 emails from Discord stating that my account and all of my bots were disabled due to violations of the Developer Compliance.  

I wrote an appeal explaining the whole situation, but got no response since (It's been 14 days now). Neither did I get any response to my follow-up support ticket in a different department.


Now I'm worried about my account and all data being gone, forever. 
So to make sure I save as much as possible, I first wanted to take care of the bots. 
I had quite a few, so I don't remember them all, and especially I don't have the list of the names and avatars I set for them over the past 5 years.


## Features
- Parse Discord "Account Disabled" emails to extract bot/account information.
- Save extracted information in a structured format (JSON).
- Retrieve client public information using Discord API by client ID.


## What's going on?

I received a ton of emails, each for a different bot account, containing just the client ID and the exact same disablement reason.

<img src="/.github/email_spam_screenshot.webp" alt="Discord Account Disabled Emails Screenshot" width="300"/>

Each email had a client ID in it which I had to extract.  
So I exported all the relevant emails using Thunderbird (my email client) as plaintext and saved them to a dir.  
Then I wrote `extract_email_bot_ids.py` to parse all the emails in that dir and extract the client IDs and save them to a json array.

The file now contains all of my bots I ever created on my account basically. RIP :(

<br>

Next up, I needed to get the public information of each bot, like username#discriminator, avatar and banner.

For that I made `fetch_client_from_api.py` which I later turned into a more powerful thing letting me also save all the assets locally, including collectibles (nameplates) and avatar decorations.  

<img src="/.github/fetch_tool_local_files_output.png" alt="Fetch Tool Local Files Output Screenshot" width="500"/>

This will be enough to at least remember what my account had, in case I never get it back :(


The next step is to automate it and run it through all the client IDs I extracted earlier.  
So updated the script to take a json file as input and loop through all the IDs.  

Done! I have probably saved everything I possibly could for the bots.

Now, I just need to wait for Discord to respond to my appeals, and hope for the best...




