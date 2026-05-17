# Naukri Auto-Updater Setup Instructions (Ubuntu Server)

These instructions will guide you through setting up the Naukri auto-updater script on your Ubuntu server to keep your profile active by running 3 times a day.

## Step 1: Clone the repository to your server

SSH into your Ubuntu server and clone the repository from GitHub:

```bash
git clone https://github.com/<your-username>/naukri-auto-updater.git
cd naukri-auto-updater
```

## Step 2: Install Google Chrome Headless

Since Selenium needs a real browser to interact with the page, you must install Google Chrome on your server. Run these commands:

```bash
sudo apt update
sudo apt install -y wget unzip default-jre
wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo apt install -y ./google-chrome-stable_current_amd64.deb
```

## Step 3: Set up Python Virtual Environment

Navigate to the project directory and create a virtual environment:

```bash
cd /path/to/naukri-auto-updater  # Replace with your actual path
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

*(Note: The script uses `webdriver-manager`, so it will automatically download the correct chromedriver matching your installed Google Chrome version on its first run.)*

## Step 4: Export your Naukri Cookies

Naukri has strict bot protection (Cloudflare) that prevents simple Selenium email/password logins. We bypass this by injecting your real browser session cookies.

1. On your personal computer (Chrome or Firefox), install an extension like **Cookie-Editor**.
2. Go to `https://www.naukri.com` and log in normally.
3. Once logged in and on the dashboard, click the Cookie-Editor extension icon and click **Export** (it copies the cookies as JSON to your clipboard).
4. Go to your server, inside the `naukri-auto-updater` directory, create a file named `cookies.json`:
   ```bash
   nano cookies.json
   ```
5. Paste the copied JSON, save, and exit (`Ctrl+O`, `Enter`, `Ctrl+X`).

> **Note**: These cookies might expire after a few weeks/months depending on Naukri's session policies. If the script stops working and `updater.log` says it can't find the profile elements, you just need to re-export fresh cookies.

## Step 5: Configure Discord Notifications (Optional)

If you want to receive a ping on your Discord server every time the script runs (success or error), you can provide a Webhook URL:

1. Inside the `naukri-auto-updater` directory, create a `.env` file:
   ```bash
   nano .env
   ```
2. Add your webhook URL like this:
   ```env
   DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/your_webhook_id/your_webhook_token
   ```
3. Save and exit (`Ctrl+O`, `Enter`, `Ctrl+X`).

## Step 6: Test the Script Manually

Run the script manually to ensure everything is working:

```bash
# Make sure you are in the directory and venv is activated
python naukri_updater.py
```

Check the terminal output or the `updater.log` file. It should say `Successfully updated resume headline!`. Check your Naukri profile to confirm the period was toggled in your headline.

## Step 7: Automate with Cron

Once it works manually, set it to run automatically 3 times a day.

1. Open your cron table:
   ```bash
   crontab -e
   ```
2. Add the following line at the bottom. This example runs it at 9:00 AM, 1:00 PM (13:00), and 5:00 PM (17:00) every day.
   
   *(Important: Replace `/home/ubuntu/naukri-auto-updater` with the absolute path to your folder)*

   ```cron
   0 9,13,17 * * * cd /home/ubuntu/naukri-auto-updater && /home/ubuntu/naukri-auto-updater/venv/bin/python naukri_updater.py >> /home/ubuntu/naukri-auto-updater/cron.log 2>&1
   ```

3. Save and exit. The cron job will now handle keeping your profile at the top of the recruiter search!
