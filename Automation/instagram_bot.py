"""Instagram Automation Bot using Selenium"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import os


def send_instagram_message(contact: str, message: str) -> bool:
    """
    Send Instagram DM using Selenium
    
    Args:
        contact: Instagram username
        message: Message to send
        
    Returns:
        True if successful, False otherwise
    """
    
    # NOTE: This requires Instagram credentials stored securely
    # You should store these in environment variables or a config file
    
    instagram_username = os.getenv("INSTAGRAM_USERNAME", "")
    instagram_password = os.getenv("INSTAGRAM_PASSWORD", "")
    
    if not instagram_username or not instagram_password:
        print("⚠️  Instagram credentials not found. Set INSTAGRAM_USERNAME and INSTAGRAM_PASSWORD environment variables.")
        return False
    
    driver = None
    try:
        # Setup Chrome driver
        options = webdriver.ChromeOptions()
        # options.add_argument('--headless')  # Uncomment for headless mode
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        driver.get("https://www.instagram.com/")
        
        time.sleep(2)
        
        # Login
        username_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )
        username_input.send_keys(instagram_username)
        
        password_input = driver.find_element(By.NAME, "password")
        password_input.send_keys(instagram_password)
        password_input.send_keys(Keys.RETURN)
        
        time.sleep(5)
        
        # Navigate to DMs
        driver.get(f"https://www.instagram.com/direct/inbox/")
        time.sleep(3)
        
        # Click New Message
        try:
            new_message_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//div[text()='Send message']"))
            )
            new_message_btn.click()
            time.sleep(2)
        except:
            # Try alternative selector
            new_message_btn = driver.find_element(By.XPATH, "//a[contains(@href, '/direct/new/')]")
            new_message_btn.click()
            time.sleep(2)
        
        # Search for contact
        search_box = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//input[@placeholder='Search...']"))
        )
        search_box.send_keys(contact)
        time.sleep(2)
        
        # Click first result
        first_result = driver.find_element(By.XPATH, "//div[@role='button']")
        first_result.click()
        time.sleep(1)
        
        # Click Next
        next_btn = driver.find_element(By.XPATH, "//div[text()='Next']")
        next_btn.click()
        time.sleep(2)
        
        # Type message
        message_box = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//textarea[@placeholder='Message...']"))
        )
        message_box.send_keys(message)
        time.sleep(1)
        
        # Send
        send_btn = driver.find_element(By.XPATH, "//button[text()='Send']")
        send_btn.click()
        
        time.sleep(2)
        driver.quit()
        
        return True
        
    except Exception as e:
        print(f"❌ Instagram error: {e}")
        if driver:
            driver.quit()
        return False
