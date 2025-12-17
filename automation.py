import os
import time
import logging
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Ensure folders exist
os.makedirs("logs", exist_ok=True)
os.makedirs("data", exist_ok=True)

# Logging configuration
logging.basicConfig(
    filename="logs/automation.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def run_automation(data):
    driver = None
    try:
        logging.info("Automation started")

        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service)
        driver.maximize_window()

        wait = WebDriverWait(driver, 30)

        # Open site
        driver.get("https://opensource-demo.orangehrmlive.com/")
        logging.info("Opened OrangeHRM site")

        # ✅ WAIT FOR LOGIN PAGE PROPERLY
        wait.until(EC.presence_of_element_located((By.NAME, "username")))
        wait.until(EC.presence_of_element_located((By.NAME, "password")))

        # Login
        driver.find_element(By.NAME, "username").send_keys(data["username"])
        driver.find_element(By.NAME, "password").send_keys(data["password"])
        driver.find_element(By.XPATH, "//button[@type='submit']").click()

        logging.info("Login submitted")

        # ✅ WAIT FOR DASHBOARD (LOGIN SUCCESS CONFIRMATION)
        wait.until(EC.presence_of_element_located((By.XPATH, "//h6[text()='Dashboard']")))
        logging.info("Login successful")

        # Navigate to PIM
        wait.until(EC.element_to_be_clickable((By.XPATH, "//span[text()='PIM']"))).click()
        wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Add']"))).click()

        # Add employee
        wait.until(EC.presence_of_element_located((By.NAME, "firstName"))).send_keys(data["first_name"])
        driver.find_element(By.NAME, "lastName").send_keys(data["last_name"])

        emp_id = driver.find_element(By.XPATH, "//label[text()='Employee Id']/../following-sibling::div/input")
        emp_id.clear()
        emp_id.send_keys(data["emp_id"])

        driver.find_element(By.XPATH, "//button[@type='submit']").click()
        time.sleep(5)

        # Extract employee table
        table = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "oxd-table-body")))
        rows = table.find_elements(By.XPATH, ".//div[@role='row']")

        records = []
        for row in rows:
            cols = [cell.text for cell in row.find_elements(By.XPATH, ".//div[@role='cell']")]
            if cols:
                records.append(cols)

        if records:
            pd.DataFrame(records).to_csv("data/employees.csv", index=False)
            logging.info("Employee data saved to CSV")
        else:
            logging.warning("No employee rows found")

        # Logout
        driver.find_element(By.CLASS_NAME, "oxd-userdropdown-tab").click()
        wait.until(EC.element_to_be_clickable((By.XPATH, "//a[text()='Logout']"))).click()

        logging.info("Automation completed successfully")
        return "SUCCESS"

    except Exception as e:
        logging.error(f"Automation failed: {e}")
        if driver:
            driver.save_screenshot("logs/error.png")
        return "FAILED"

    finally:
        if driver:
            driver.quit()
