# Naukri Profile Auto-Updater

A Python automation script that uses Selenium to keep your Naukri profile marked as "Active today", ensuring maximum visibility to recruiters.

## How It Works

Recruiters on Naukri often filter candidates using the "Active in 1 Day" parameter. Profiles that aren't regularly updated are pushed to the bottom of the database search results. 

This script automates the process of "updating" your profile to trick the algorithm into prioritizing you. It logs in via your browser's saved session cookies (to bypass strict Cloudflare/Captcha bot detection), navigates to your profile, and toggles a small string (` | JavaScript.`) at the end of your resume headline. This registers as a profile update and refreshes your activity status.

By setting this script up on a cron job on an Ubuntu server, you can automatically run it 3 times a day to maintain permanent placement on the first page of recruiter searches!

## Deployment

Refer to `steps.md` for full instructions on how to install and configure this script on an Ubuntu server, including how to extract the necessary `cookies.json` file.
