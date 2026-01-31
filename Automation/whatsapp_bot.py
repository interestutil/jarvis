"""WhatsApp Automation Bot using Selenium"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import os


def send_whatsapp_message(contact: str, message: str) -> bool:
    """
    Send WhatsApp message using Selenium
    
    Args:
        contact: Contact name or phone number
        message: Message to send
        
    Returns:
        True if successful, False otherwise
    """
    
    driver = None
    try:
        # Setup Chrome driver
        options = webdriver.ChromeOptions()
        user_data_dir = os.path.join(os.getcwd(), "whatsapp_session")
        os.makedirs(user_data_dir, exist_ok=True)
        options.add_argument(f'--user-data-dir={user_data_dir}')  # Save session
        
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        driver.get("https://web.whatsapp.com/")
        
        print("⏳ Please scan QR code if needed...")
        
        # Wait for WhatsApp to load (user scans QR if first time)
        WebDriverWait(driver, 60).until(
            EC.presence_of_element_located((By.XPATH, "//div[@contenteditable='true'][@data-tab='3']"))
        )
        
        print("✓ WhatsApp loaded")
        
        # Search for contact
        search_box = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//div[@contenteditable='true'][@data-tab='3']"))
        )
        search_box.click()
        search_box.send_keys(contact)
        time.sleep(2)
        
        # Click first result
        try:
            contact_elem = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, f"//span[@title='{contact}']"))
            )
            contact_elem.click()
        except:
            # Try alternative selector
            contact_elem = driver.find_element(By.XPATH, f"//span[contains(@title, '{contact}')]")
            contact_elem.click()
        
        time.sleep(2)
        
        # Type message
        message_box = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//div[@contenteditable='true'][@data-tab='10']"))
        )
        message_box.send_keys(message)
        time.sleep(1)
        
        # Send message
        send_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//span[@data-icon='send']"))
        )
        send_btn.click()
        
        time.sleep(2)
        driver.quit()
        
        return True
        
    except Exception as e:
        print(f"❌ WhatsApp error: {e}")
        if driver:
            driver.quit()
        return False
