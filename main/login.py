import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.firefox.options import Options
import requests
import json

# Load configuration
with open('config.json', 'r') as f:
    config = json.load(f)

# Use the first profile
profile = config['profiles'][0]
url = profile['url']
username = profile['payload']['user']
password = profile['payload']['password']
target_url = profile['target_url']
firefox_profile = profile['firefox_options']['profile']

# Create Firefox options
firefox_options = Options()
# Set the Firefox profile directory (update this path as needed)
firefox_options.profile = firefox_profile
# Initialize driver with options only (no firefox_profile argument)
driver = webdriver.Firefox(options=firefox_options)

try:
    driver.get(url)

    elem = driver.find_element(By.NAME, 'user')
    elem.send_keys(username)

    elem = driver.find_element(By.NAME, 'password')
    elem.send_keys(password + Keys.RETURN)

    # Wait for a short time to allow any redirection to complete
    time.sleep(10)

    # --- Old logic for reference ---
    # try:
    #     # Wait for the URL to match target_url
    #     WebDriverWait(driver, 60).until(EC.url_to_be(target_url))
    #     print("Login successful.")
    # except TimeoutException:
    #     print("Timeout: No URL redirection within the specified time.")

    # Check reachability of the target URL
    try:
        response = requests.get(target_url, timeout=60)
        if response.status_code == 200:
            print("Login successful.")
        else:
            print("Login failed.")
    except requests.RequestException:
        print("Login failed.")
finally:
    # Quit the WebDriver gracefully
    print("Closing the browser...")
    driver.quit()