import time
import json
import os
import random
import logging
import requests
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler("updater.log"),
        logging.StreamHandler()
    ]
)

# Load environment variables from .env file
load_dotenv()

NAUKRI_PROFILE_URL = "https://www.naukri.com/mnjuser/profile"
COOKIES_FILE = "cookies.json"
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")

def send_discord_notification(message, is_error=False):
    """Sends a notification to the configured Discord webhook."""
    if not DISCORD_WEBHOOK_URL:
        logging.info("No Discord webhook URL configured. Skipping notification.")
        return

    try:
        color = 16711680 if is_error else 65280 # Red for error, Green for success
        title = "❌ Naukri Updater Error" if is_error else "✅ Naukri Updater Success"
        
        payload = {
            "username": "Naukri Auto-Updater",
            "embeds": [{
                "title": title,
                "description": message,
                "color": color
            }]
        }
        
        response = requests.post(DISCORD_WEBHOOK_URL, json=payload)
        response.raise_for_status()
        logging.info("Discord notification sent successfully.")
    except Exception as e:
        logging.error(f"Failed to send Discord notification: {e}")

def get_driver():
    """Sets up and returns a headless Chrome WebDriver."""
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    
    # Use a generic user agent to avoid basic bot detection
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    # Disable automation flags
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    driver = webdriver.Chrome(options=chrome_options)
    
    # Execute CDP command to remove webdriver property
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": """
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            })
        """
    })
    
    return driver

def load_cookies(driver):
    """Loads cookies from cookies.json into the driver."""
    if not os.path.exists(COOKIES_FILE):
        logging.error(f"Cookie file '{COOKIES_FILE}' not found! Please export cookies from your browser and save them here.")
        return False

    with open(COOKIES_FILE, 'r') as file:
        cookies = json.load(file)

    # We need to navigate to the domain first before setting cookies
    driver.get("https://www.naukri.com")
    time.sleep(2) # Wait a bit for page to load

    for cookie in cookies:
        # Selenium expects specific keys, some exported cookies might have extra keys we need to clean up
        cookie_dict = {
            'name': cookie.get('name'),
            'value': cookie.get('value'),
            'domain': cookie.get('domain'),
            'path': cookie.get('path', '/'),
            'secure': cookie.get('secure', False)
        }
        
        # Handle expiry if present
        if 'expirationDate' in cookie:
            cookie_dict['expiry'] = int(cookie['expirationDate'])
        elif 'expiry' in cookie:
            cookie_dict['expiry'] = int(cookie['expiry'])
            
        try:
            driver.add_cookie(cookie_dict)
        except Exception as e:
            # Some cookies (like those with leading dots in domain) might fail, usually it's fine
            logging.debug(f"Failed to add cookie {cookie.get('name')}: {e}")

    logging.info("Cookies loaded successfully.")
    return True

def update_resume_headline(driver):
    """Navigates to profile and toggles a full-stop in the resume headline."""
    logging.info("Navigating to Naukri Profile page...")
    driver.get(NAUKRI_PROFILE_URL)
    
    wait = WebDriverWait(driver, 20)
    
    try:
        # Wait for profile page to load (checking for presence of user name or main profile container)
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, 'resumeHeadline')))
        logging.info("Profile page loaded.")
        
        # Adding a random delay to mimic human behavior
        time.sleep(random.uniform(2.0, 4.0))

        # Find the Resume Headline section and its edit button
        logging.info("Looking for the Resume Headline edit button...")
        
        # Naukri's DOM changes sometimes, but usually the edit button is within the resumeHeadline div
        # Using a broad XPath to find the edit span within the resumeHeadline widget
        edit_button = wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//div[contains(@class, 'resumeHeadline')]//span[text()='editOneTheme' or contains(@class, 'edit')] | //div[contains(@class, 'resumeHeadline')]//a[contains(text(), 'Edit')]")
        ))
        
        # Scroll to it just in case
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", edit_button)
        time.sleep(1)
        edit_button.click()
        logging.info("Clicked edit button. Waiting for modal...")

        # Wait for the modal textarea
        textarea = wait.until(EC.presence_of_element_located((By.XPATH, "//div[contains(@class, 'action')]//textarea | //form//textarea")))
        time.sleep(random.uniform(1.0, 2.0))
        
        current_headline = textarea.get_attribute("value")
        logging.info(f"Current headline length: {len(current_headline)}")
        
        # Toggle a visible trailing string for easier verification
        suffix = " | JavaScript."
        if current_headline.endswith(suffix):
            new_headline = current_headline[:-len(suffix)]
        else:
            # If the current headline ends with a period, we might want to strip it first to avoid ".. | JavaScript."
            if current_headline.endswith("."):
                new_headline = current_headline[:-1] + suffix
            else:
                new_headline = current_headline + suffix
            
        textarea.clear()
        time.sleep(0.5)
        textarea.send_keys(new_headline)
        logging.info("Modified headline text.")
        
        time.sleep(random.uniform(1.0, 2.0))
        
        # Click the Save button in the modal
        save_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[text()='Save' or text()='SAVE']")))
        save_button.click()
        logging.info("Clicked Save button.")
        
        # Wait for modal to disappear or success message
        time.sleep(5)
        logging.info("Successfully updated resume headline! Profile marked as 'Active today'.")
        
        # Send Discord Notification
        send_discord_notification(f"Profile updated successfully!\nNew Headline: `{new_headline}`")
        
        return True

    except Exception as e:
        logging.error(f"Failed to update headline: {e}")
        # Save a screenshot for debugging
        driver.save_screenshot("error_screenshot.png")
        logging.info("Saved error_screenshot.png for debugging.")
        send_discord_notification(f"Failed to update headline. Error: `{e}`", is_error=True)
        return False

def main():
    logging.info("Starting Naukri Auto-Updater Script")
    driver = None
    try:
        driver = get_driver()
        if not load_cookies(driver):
            return
            
        # Add some delay after loading cookies before navigating to profile
        time.sleep(2)
        
        update_resume_headline(driver)
        
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")
        send_discord_notification(f"An unexpected error occurred during execution: `{e}`", is_error=True)
    finally:
        if driver:
            driver.quit()
            logging.info("Browser closed. Script finished.")

if __name__ == "__main__":
    main()
