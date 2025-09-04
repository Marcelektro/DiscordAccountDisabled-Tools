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

