
import os
import time
import uuid
import pytest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait


APP_URL = os.getenv("APP_URL", "http://localhost:3000")
SELENIUM_URL = os.getenv(
    "SELENIUM_URL",
    "http://localhost:4444/wd/hub"
)


@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    browser = None

    for attempt in range(30):
        try:
            browser = webdriver.Remote(
                command_executor=SELENIUM_URL,
                options=options
            )
            break
        except Exception:
            if attempt == 29:
                raise
            time.sleep(2)

    yield browser

    if browser:
        browser.quit()


def test_homepage_title(driver):
    driver.get(APP_URL)

    assert driver.title == "Student Management System"
    assert driver.find_element(By.TAG_NAME, "h1").text == (
        "Student Management System"
    )


def test_add_student(driver):
    driver.get(APP_URL)

    name = "Test Student"
    email = f"student-{uuid.uuid4().hex[:8]}@example.com"

    driver.find_element(By.ID, "name").send_keys(name)
    driver.find_element(By.ID, "email").send_keys(email)
    driver.find_element(By.ID, "addButton").click()

    student = WebDriverWait(driver, 10).until(
        lambda browser: browser.find_element(
            By.XPATH,
            f"//li[contains(text(), '{email}')]"
        )
    )

    assert name in student.text


def test_student_list_exists(driver):
    driver.get(APP_URL)

    student_list = driver.find_element(By.ID, "studentList")

    assert student_list is not None
