from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec
from selenium.common.exceptions import NoSuchElementException,TimeoutException
import time
import os


ACCOUNT_EMAIL = "mamidalasivabalaji@gmail.com"
ACCOUNT_PASSWORD = "qwerty123"
GYM_URL = "https://appbrewery.github.io/gym/"


chrome_options = webdriver.ChromeOptions()
chrome_options.add_experimental_option("detach", True)

user_data_dir = os.path.join(os.getcwd(), "chrome_profile")
chrome_options.add_argument(f"--user-data-dir={user_data_dir}")

driver = webdriver.Chrome(options=chrome_options)

driver.get(GYM_URL)
wait=WebDriverWait(driver,2)

def retry(func, retries=7, description=None):
    for i in range(retries):
        print(f"Trying {description}. Attempt: {i + 1}")
        try:
            return func()
        except TimeoutException:
            if i == retries - 1:
                raise
            time.sleep(1)

def login():
    login=wait.until(ec.element_to_be_clickable((By.ID,"login-button")))

    login.click()

    email_entry=wait.until(ec.presence_of_element_located((By.ID,"email-input")))
    email_entry.clear()
    email_entry.send_keys(ACCOUNT_EMAIL)
    password_entry=driver.find_element(By.ID,"password-input")
    password_entry.clear()
    password_entry.send_keys(ACCOUNT_PASSWORD)
    click_submit=driver.find_element(By.ID,"submit-button")
    click_submit.click()

    wait.until(ec.presence_of_element_located((By.ID,"schedule-page")))

def book_class(booking_button):
    booking_button.click()
    wait.until(lambda d: booking_button.text == "Booked")

retry(login, description="login")
# buttons=driver.find_elements(By.CSS_SELECTOR,"[id^='book-button-']")
# for button in buttons:
#     btn=button.get_attribute("id")
#     parts=btn.split("-")
#     time_part=parts[-1]
#     day_part="-".join(parts[-4:-1])
#     date_obj = datetime.strptime(day_part, "%Y-%m-%d")
#     if time_part=="1700" and date_obj.weekday()==1:
#         class_name = driver.find_element(By.XPATH, "./ancestor::div[contains(@id, 'class-name-')]").text
#         # if button.text=="Booked":
#         print(class_name)
#
#         # button.click()
#         # print(f"Booked your class on {day_part} at {time_part}")

class_cards = driver.find_elements(By.CSS_SELECTOR, "div[id^='class-card-']")
Booked_count=0
already_booked_count=0
waitlist_count=0
processed_classes=[]

for card in class_cards:
    day_group = card.find_element(By.XPATH, "./ancestor::div[contains(@id, 'day-group-')]")
    day_title = day_group.find_element(By.TAG_NAME, "h2").text
    if "Tue" in day_title or "Thu" in day_title:
        time_text = card.find_element(By.CSS_SELECTOR, "p[id^='class-time-']").text
        if "6:00 PM" in time_text:
            class_name = card.find_element(By.CSS_SELECTOR, "h3[id^='class-name-']").text
            button = card.find_element(By.CSS_SELECTOR, "button[id^='book-button-']")
            class_info=f"{class_name} on {day_title}"
            if button.text == "Booked":
                print(f"Already Booked: {class_info}")
                Booked_count+=1
                processed_classes.append(f"[Already_Booked] {class_info}")
                time.sleep(0.5)
            elif button.text == "Join Waitlist":
                retry(lambda: book_class(button), description="Waitlisting")

                print(f"✓ Joined waitlist for: {class_info}")
                waitlist_count+=1
                processed_classes.append(f"[New_Booking] {class_info}")
                time.sleep(0.5)
            elif button.text == "Waitlisted":
                print(f"Already in the waitlist{class_info}")
                already_booked_count+=1
                processed_classes.append(f"[Already_Waitlisted] {class_info}")
                time.sleep(0.5)
            else:
                retry(lambda: book_class(button), description="Booking")

                print(f"✓ Successfully booked: {class_info}")
                already_booked_count+=1
                processed_classes.append(f"[New_Booking] {class_info}")
                time.sleep(0.5)

total_booking=Booked_count+already_booked_count+waitlist_count
print(f"\n--Total Tuesday/Thursday 6pm classes:{len(processed_classes)}--")
print(f"\n--- VERIFYING ON MY BOOKINGS PAGE ---")
def get_my_bookings():
    my_bookings_link = wait.until(ec.element_to_be_clickable((By.ID, "my-bookings-link")))
    my_bookings_link.click()
    wait.until(ec.presence_of_element_located((By.ID, "my-bookings-page")))

    cards = driver.find_elements(By.CSS_SELECTOR, "div[id*='card-']")

    if not cards:
        raise TimeoutException("No booking cards found - page may not have loaded")
    return cards

all_cards = retry(get_my_bookings, description="Get my bookings")
verified_count=0
for card in all_cards:
    try:
        when_paragraph=card.find_element(By.XPATH,".//p[strong[text()='When:']]")
        when_text=when_paragraph.text

        if ("Tue" in when_text or "Thu" in when_text) and "6:00 PM" in when_text:
            class_name=card.find_element(By.TAG_NAME,"h3").text
            print(f"✓ Verified: {class_name}")
            verified_count += 1
    except NoSuchElementException:
        pass

print(f"\n--Verification Result--")
print(f"Excepted:{total_booking} bookings")
print(f"Found:{verified_count}bookings")

if total_booking==verified_count:
    print("✅ SUCCESS: All bookings verified!")
else:
    print(f"❌ MISMATCH: Missing {total_booking - verified_count} bookings")


# print("\n-------Booking Summary--------")
# print(f"Booked_count={Booked_count}")
# print(f"waitlist_count={waitlist_count}")
# print(f"Already_booked/waitlist={already_booked_count}")
# print(f"No.of classes booked on Tue is {Booked_count + waitlist_count + already_booked_count}")
# print("\n-------Detailed Summary--------")
# print(len(processed_classes))
# for class_detail in processed_classes:
#     print(f"{class_detail}")
