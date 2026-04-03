import requests
import time
import re
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

# ===== API =====
API_URL = "http://147.135.212.197/crapi/had/viewstats"
TOKEN = "R1NQRTRSQopzh1aHZHSCfmiCklpycXSBeFV3QmaAdGtidFJeWItQ"

# ===== WhatsApp Target =====
CHANNEL_CHAT_ID = "0029VbBg9Wi5EjxqjzFYlw33"
GROUP_NAME = "Sami Hacker"
CHANNEL_LINK = "https://whatsapp.com/channel/0029VbBg9Wi5EjxqjzFYlw33"

sent = set()

# ===== Country Data =====
COUNTRY_MAP = {
    "49": ("Germany", "🇩🇪"),
    "92": ("Pakistan", "🇵🇰"),
    "91": ("India", "🇮🇳"),
    "44": ("UK", "🇬🇧"),
    "1": ("USA", "🇺🇸"),
}

# ===== Get Messages =====
def get_msgs():
    try:
        res = requests.get(API_URL, params={"token": TOKEN, "records": 5}, timeout=10)
        data = res.json()

        msgs = []
        if data["status"] == "success":
            for i in data["data"]:
                msg = i["message"]
                if msg not in sent:
                    sent.add(msg)
                    msgs.append(msg)
        return msgs
    except Exception as e:
        print("API Error:", e)
        return []

# ===== Format Message =====
def format_msg(raw_msg):
    number_match = re.search(r"\+?\d{7,15}", raw_msg)
    number = number_match.group(0) if number_match else "Unknown"

    masked = number[:5] + "*****" + number[-4:] if len(number) > 9 else number

    otp_match = re.search(r"\b\d{3}[- ]?\d{3}\b|\b\d{4,6}\b", raw_msg)
    otp = otp_match.group(0) if otp_match else "N/A"

    country_name = "Unknown"
    flag = "🏳️"

    if number.startswith("+"):
        for code in COUNTRY_MAP:
            if number.startswith("+" + code):
                country_name, flag = COUNTRY_MAP[code]
                break

    if "facebook" in raw_msg.lower():
        service = "FACEBOOK"
        icon = "📘"
    elif "whatsapp" in raw_msg.lower():
        service = "WHATSAPP"
        icon = "💬"
    else:
        service = "OTP"
        icon = "📌"

    now = time.strftime("%Y-%m-%d %H:%M:%S")

    final_msg = f"""\
{flag} New {country_name} {service} OTP!

🕰 Time: {now}
{flag} Country: {country_name}
{icon} Service: {service}
📞 Number: {masked}
🔑 OTP: {otp}

📩 Full Message:
{raw_msg}

🥶SAMI HACKER 😈
"""
    return final_msg

# ===== Browser Setup =====
options = Options()
options.binary_location = os.getenv("CHROME_BIN", "/usr/bin/chromium")
options.add_argument("--headless")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")
options.add_argument("--window-size=1920,1080")

service = Service(os.getenv("CHROMEDRIVER_PATH", "/usr/bin/chromedriver"))
driver = webdriver.Chrome(service=service, options=options)
driver.get("https://web.whatsapp.com")

print("Waiting for WhatsApp Web to load...")
time.sleep(15)

# ===== Open Chat =====
def open_chat():
    try:
        search = driver.find_element(By.XPATH, '//div[@title="Search input textbox"]')
        search.send_keys(CHANNEL_CHAT_ID)
        time.sleep(3)
        search.send_keys(Keys.ENTER)
        print("Opened by Chat ID")
        return
    except:
        print("Chat ID failed")

    try:
        search = driver.find_element(By.XPATH, '//div[@title="Search input textbox"]')
        search.clear()
        search.send_keys(GROUP_NAME)
        time.sleep(3)
        search.send_keys(Keys.ENTER)
        print("Opened by Name")
        return
    except:
        print("Name failed")

    try:
        driver.get(CHANNEL_LINK)
        time.sleep(5)
        print("Opened by Link")
    except:
        print("All methods failed")
        driver.quit()
        exit()

open_chat()

# ===== LOOP =====
while True:
    try:
        messages = get_msgs()

        if messages:
            box = driver.find_element(By.XPATH, '//div[@title="Type a message"]')

            for m in messages:
                formatted = format_msg(m)
                box.send_keys(formatted)
                box.send_keys(Keys.ENTER)
                time.sleep(1)

            print("Sent:", len(messages))
        else:
            print("No new OTP")

        time.sleep(10)

    except Exception as e:
        print("Loop Error:", e)
        time.sleep(5)
