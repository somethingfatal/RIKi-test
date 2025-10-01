BASE_URL = "https://ariregister.rik.ee/est/"
SEARCH_INPUT_SELECTOR = '#company_search'
RESULT_LINK_SELECTOR = 'a[href*="/company/"]'
REGISTRY_CODE = "12413859"
NEGATIVE_QUERY = "gjoe4keoihej5egk"
NO_RESULTS_TEXT = "tulemusi ei leitud"

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time, re, sys

def start():
    svc = ChromeService(ChromeDriverManager().install())
    opts = webdriver.ChromeOptions()
    # opts.add_argument('--headless=new')  # uncomment to run headless
    return webdriver.Chrome(service=svc, options=opts)

def find_css(driver, css, timeout=6):
    try:
        return WebDriverWait(driver, timeout).until(EC.element_to_be_clickable((By.CSS_SELECTOR, css)))
    except:
        return None

def positive(driver):
    driver.get(BASE_URL)
    inp = find_css(driver, SEARCH_INPUT_SELECTOR, timeout=6)
    if inp:
        try:
            inp.clear()
        except: pass
        inp.click()
        inp.send_keys(REGISTRY_CODE + Keys.ENTER)
        time.sleep(1)
        try:
            link = driver.find_element(By.CSS_SELECTOR, RESULT_LINK_SELECTOR)
            link.click()
        except:
            driver.get(f"{BASE_URL}company/{REGISTRY_CODE}")
    else:
        driver.get(f"{BASE_URL}company/{REGISTRY_CODE}")

    time.sleep(1)
    src = driver.page_source
    assert REGISTRY_CODE in src, "Registry code not found on page"
    m = re.search(r'BasseiniMeister', src, re.I)
    if not m:
        print("Note: exact company-name fragment not found. This is optional.")
    print("Positive OK")

def negative(driver):
    driver.get(BASE_URL)
    inp = find_css(driver, SEARCH_INPUT_SELECTOR, timeout=6)
    if not inp:
        # fallback: try visiting a search-result-like URL (best-effort)
        driver.get(f"{BASE_URL}company/{NEGATIVE_QUERY}")
        time.sleep(1)

    else:
        try:
            inp.clear()
        except: pass
        inp.click()
        inp.send_keys(NEGATIVE_QUERY + Keys.ENTER)

    # wait up to timeout seconds for the "no results" message to appear
    timeout = 8
    poll = 0.5
    waited = 0.0
    while waited < timeout:
        src_lower = driver.page_source.lower()
        if NO_RESULTS_TEXT in src_lower:
            print("Negative OK: 'Tulemusi ei leitud' message found")
            return
        time.sleep(poll)
        waited += poll

    # if we reach here the no-results text never appeared
    # fail the test and provide a short diagnostic
    snippet = driver.page_source[:1000].replace('\n', ' ')
    raise AssertionError(f"Negative failed: 'Tulemusi ei leitud' not found within {timeout}s. Page snippet: {snippet!s}")

def main():
    d = start()
    try:
        positive(d)
        negative(d)
        print("All done.")
    except AssertionError as e:
        print("ASSERTION:", e)
        sys.exit(1)
    except Exception as e:
        print("ERROR:", e)
        raise
    finally:
        time.sleep(0.5)
        d.quit()

if __name__ == "__main__":
    main()