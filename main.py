import datetime
import os
import random
import time
import re
import shutil
import undetected_chromedriver as uc
import pandas as pd
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException



#  Configuration Constants 
BASE_URL = "https://www.homedepot.com/"
ERROR_DIR = "./screenshots"

# Ensure screenshot directory exists
os.makedirs(ERROR_DIR, exist_ok=True)

#  Humanization Functions 
# A combination of these functions help to avoid anti-bot measures on Home Depot's website.

def random_sleep(min_sec=1.3, max_sec=2.9):
    '''Used to pause execution for a random duration.'''
    time.sleep(random.uniform(min_sec, max_sec))

# Simulates human scrolling
def human_scroll(driver, total_scrolls=3):
    '''Simulates human-like (smooth) scrolling.'''
    for _ in range(total_scrolls):
        height = driver.execute_script("return document.body.scrollHeight") or 2000
        pos = random.uniform(0.5, 1.2) * height
        driver.execute_script(f"window.scrollTo({{top: {pos}, left: 0, behavior: 'smooth'}});")
        random_sleep(1.0, 2.5)


def fake_mouse_move(driver, moves=3):
    '''Simulates human-like mouse movement'''
    for _ in range(moves):
        driver.execute_script("""
            document.dispatchEvent(new MouseEvent('mousemove', {
                clientX: Math.random() * window.innerWidth,
                clientY: Math.random() * window.innerHeight,
                bubbles: true
            }));
        """)
        random_sleep(0.9, 2.5)

# If the script encounters errors, it saves screenshots for debugging purposes. Although not always useful, better than nothing. 
def _screenshot(driver, filename):
    driver.save_screenshot(os.path.join(ERROR_DIR, filename))

#  Driver Management Functions 
# These functions are used as reinforcements to the above. Helps to get around anti-bot detection.

# Clears cookies, local storage, and session storage
def clear_storage(driver):
    try:
        driver.delete_all_cookies()
        driver.execute_script("window.localStorage.clear();")
        driver.execute_script("window.sessionStorage.clear();")
    except WebDriverException as e:
        print(f'WARNING: Failed to clear storage, (expected, but noted) error: {e}')
        pass

def create_driver(profile_dir=None):
    '''Optimized for Undetected Chromedriver without Stealth-plugin conflicts.'''
    
    # List of many user agents to rotate between. #! IMPORTANT TO CHANGE FOR WINDOWS.

    user_agents = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:124.0) Gecko/20100101 Firefox/124.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Safari/605.1.15",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 Edg/124.0.0.0"
    ]
    
    options = uc.ChromeOptions()
    
    if profile_dir:
        # Crucial: Ensure the directory is clean for a fresh session identity
        if os.path.exists(profile_dir):
            shutil.rmtree(profile_dir, ignore_errors=True)
        os.makedirs(profile_dir, exist_ok=True)
        options.add_argument(f"--user-data-dir={profile_dir}")

    # Randomize screen resolution
    viewport_choices = [(1366, 768), (1440, 900), (1920, 1080)]
    width, height = random.choice(viewport_choices)
    options.add_argument(f"--window-size={width},{height}")

    options.add_argument(f"user-agent={random.choice(user_agents)}")
    options.add_argument("--disable-blink-features=AutomationControlled")
    
    # Initialize driver
    driver = uc.Chrome(options=options)

    # Manual patch for the webdriver flag - Execute this on every page load if possible
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    return driver


#  Home Depot Action Functions 

def _warm_up_session(driver):
    """Initializes the browser session with a non-target site - when scraping home depot, I had issues going straight to the site, probably have some sort of detection to see where I was routed from."""
    driver.get("https://www.google.com")
    random_sleep(2.0, 4.0)
    # random_sleep(0.5, 1.2)
    human_scroll(driver, total_scrolls=1)
    fake_mouse_move(driver, moves=2)
    random_sleep(0.5, 1.2)

# Used to do some random things throughout the scrape, another attempt at hiding the bot... yeesh 
def perform_noise(driver):
    """Random interaction with the website to try to get around anti-bot measures"""
    actions = ActionChains(driver)
    try:
        # 1. Grab all links
        all_links = driver.find_elements(By.TAG_NAME, 'a')

        # 2. Filter for links that are actually visible and have a size
        visible_links = [link for link in all_links[:30] if link.is_displayed()]

        if visible_links:
            random_sleep(3, 5)
            # 3. Pick a link from the visible ones
            target_link = random.choice(visible_links)

            # Use move_to_element only on elements that we KNOW are there
            actions.move_to_element(target_link).pause(random.uniform(0.3, 1.0)).perform()

        # Small scroll
        random_scroll_num = random.randint(-200, 200)
        driver.execute_script(f'window.scrollBy(0, {random_scroll_num});')

    except Exception as e:
        print(f'ERROR with perform_noise function: {e}')


def switch_store(driver, store_number):
    """Navigates to HD and switches the local store."""
    wait = WebDriverWait(driver, 30)
    print(f"  Attempting store switch to {store_number}...")
    
    _warm_up_session(driver)
    # clear_storage(driver) #! Might be suspicious to clear storage after each store change, going to try without. If working then delete this line
    driver.get(BASE_URL)
    # random_sleep(1.5, 2.5)
    random_sleep(3.0, 5.0)
    # human_scroll(driver, total_scrolls=random.randint(1, 3)) 
    human_scroll(driver, total_scrolls=random.randint(3, 5)) 
    fake_mouse_move(driver, moves=3) # 4

    try:
        # 1. Click "My Store"
        store_btn = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="my-store-button"]'))
        )
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", store_btn)
        random_sleep(1.0, 2.0)
        store_btn.click()
        random_sleep(1.5, 3.1)

        # 2. Enter store number
        input_box = wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, 'input[placeholder*="Store #"]'))
        )
        input_box.click()
        random_sleep(1.0, 2.0)
        input_box.send_keys(Keys.CONTROL, "a", Keys.BACK_SPACE)
        random_sleep(0.8, 1.5)
        for digit in str(store_number):
            input_box.send_keys(digit)
            time.sleep(random.uniform(0.28, 0.63))
        random_sleep(1.0, 2.5)
        input_box.send_keys(Keys.ENTER)
        random_sleep(1.0, 2.0)

        # 3. Click "Shop This Store"
        shop_btn_wait = WebDriverWait(driver, 15)
        shop_btn = shop_btn_wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="store-pod-localize__button"]'))
        )

        shop_buttons = driver.find_elements(By.CSS_SELECTOR, '[data-testid="store-pod-localize__button"]')
        shop_btn_final = next((b for b in shop_buttons if b.is_displayed() and b.is_enabled()), None)

        if not shop_btn_final:
            raise RuntimeError("No visible 'Shop This Store' button found after search.")

        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", shop_btn_final)
        random_sleep(1.0, 2.0)
        shop_btn_final.click()
        random_sleep(3.5, 5.5)
        return True

    except Exception as e:
        _screenshot(driver, f"ERROR_STORE_SWITCH_{store_number}.png")
        print(f"  [ERROR] Store switch failed: {e}")
        return False

def _search_sku_human(driver, sku):
    """Performs a human-like search action for the SKU."""
    driver.execute_script("window.scrollTo({top:0,left:0,behavior:'smooth'});")
    random_sleep(1.5, 3.0)

    search_selectors = [
        '[data-testid="global-search-input"]',
        '#headerSearch',
        'input[type="search"]'
    ]

    search_box = None
    for sel in search_selectors:
        try:
            search_box = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.CSS_SELECTOR, sel)))
            if search_box:
                break
        except Exception as e:
            print('\n')
            continue

    if not search_box:
        _screenshot(driver, f"ERROR_SEARCH_INPUT_{sku}.png")
        raise RuntimeError(f"Failed to find search input for SKU {sku}.")

    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", search_box)
    random_sleep(0.5, 1.0)
    search_box.click()
    random_sleep(0.8, 1.5)
    search_box.clear()
    random_sleep(0.6, 1.2)

    # Humanized typing
    for char in str(sku):
        search_box.send_keys(char)
        time.sleep(random.uniform(0.1, 0.4)) # Slight burst capability
        if random.random() < 0.15:
            time.sleep(random.uniform(1.0, 3.0)) # ~15% chance of 'thinking' pause
    
    random_sleep(1.2, 2.8)
    search_box.send_keys(Keys.ENTER)
    random_sleep(3.0, 5.0)


def _handle_search_results(driver, sku):
    """
    Finds the product URL on the search page and navigates directly, 
    bypassing the need to click a potentially obscured element.
    """
    sku_str = str(sku) # Ensure SKU is a string for matching
    
    if "search" in driver.current_url.lower() or "/s/" in driver.current_url:
        print(f"  → On search results for {sku_str}. Attempting URL extraction...")
        
        source = driver.page_source
        
        # 1. Look for the product link using the common /p/SKU pattern
        # This regex looks for any URL containing '/p/' followed by the SKU
        # Example match: href="/p/HDX-8-Gauge-100-ft-Jumper-Cables-176645/100067645"
        # Note: SKUs often appear as part of the URL path, sometimes with extra digits.
        url_match = re.search(rf'href\s*=\s*["\']([^"\']*?/p/[^"\']*?{sku_str}[^"\']*)["\']', source)

        if url_match:
            relative_url = url_match.group(1).split("?")[0] # Get the path, remove query params
            full_url = "https://www.homedepot.com" + relative_url
            
            print(f"  ✅ Found and navigating directly to: {full_url}")
            driver.get(full_url)
            random_sleep(4.0, 6.0) # Longer sleep for full product page load
            return
        
        else:
            print(f"  ❌ URL extraction failed for SKU {sku_str}. Falling back to click attempt...")
            
            #  FALLBACK CLICK ATTEMPT (Keep this in case URL pattern changes) 
            robust_selector = 'div[data-testid="product-image__wrapper"]:first-of-type a' 
            try:
                first_item = WebDriverWait(driver, 5).until( 
                    EC.element_to_be_clickable((By.CSS_SELECTOR, robust_selector))
                )
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", first_item)
                random_sleep(1.0, 1.5)
                driver.execute_script("arguments[0].click();", first_item)
                print("  Successfully clicked the first product link.")
                random_sleep(3.0, 4.5)
            except Exception as e:
                print(f"  [CRITICAL] Click failed too. SKU info extraction might fail. Error: {e}") 
                _screenshot(driver, f"PRODUCT_CARD_CLICK_FAIL_CRITICAL_{sku_str}.png")
                pass

 
def _extract_sku_info(driver, sku):
    """Extracts price and stock status."""
    stock_status = "Unknown"
    price = None

    #  Price Extraction: Specific data-testid first, then Fallback 
    try:
        source = driver.page_source
        # Target: data-testid="sticky-nav__price-value--5.48"
        price_match = re.search(r'data-testid="sticky-nav__price-value--([\d\.]+)"', source)
        
        if price_match:
            price_text = price_match.group(1)
            price = float(price_text)
            print(f"  Price found → Specific data-testid match: ${price_text}")
        else:
            # FALLBACK: General price search 
            fallback_price_selectors = ['[data-testid="price"]', '.price-format__price']
            for sel in fallback_price_selectors:
                try:
                    elem = driver.find_element(By.CSS_SELECTOR, sel)
                    text = elem.text.strip()
                    if text.startswith('$') and len(text) > 1:
                        price = float(re.sub(r'[^\d.]', '', text))
                        print(f"  Price found → Fallback selector ({sel}): {text}")
                        break
                except NoSuchElementException:
                    continue
            
            if price is None:
                print(f"  [WARNING] PRICE NOT FOUND for SKU {sku}.")
                _screenshot(driver, f"PRICE_MISSING_{sku}.png")

    except Exception as e:
        print(f"  [ERROR] Price extraction failed: {e}")

    #  Stock Status Extraction 
    stock_selectors = [
        '.sui-ml-1'
    ]

    for sel in stock_selectors:
        try:
            elem = WebDriverWait(driver, 3).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, sel))
            )
            stock_status = elem.text.strip()
            if "stock" in stock_status.lower() or "available" in stock_status.lower() or "pickup" in stock_status.lower():
                print(f"  Stock Status found → {sel}: {stock_status}")
                break
        except (TimeoutException, NoSuchElementException):
            continue

    if stock_status == "Unknown":
        print(f"  [WARNING] STOCK STATUS UNKNOWN for SKU {sku}.")
        _screenshot(driver, f"STOCK_MISSING_{sku}.png")

    return {"stock": stock_status, "price": price}

def get_sku_info(driver, sku):
    """Main function to check a single SKU's price and stock."""
    try:
        _search_sku_human(driver, sku)
        _handle_search_results(driver, sku)
        sku_info = _extract_sku_info(driver, sku)
        print(f"  RESULT → SKU {sku}: ${sku_info['price']} | {sku_info['stock']}\n")
        return sku_info

    except Exception as e:
        print(f"  [ERROR] Total SKU check failure for {sku}: {e}")
        _screenshot(driver, f"ERROR_SKU_CHECK_TOTAL_{sku}.png")
        return {"stock": "Unknown (Error)", "price": None}

#  Main Entrypoint Function 

def main():
    """ Main program control where all functions are utilized. """

    # timing how long a full run takes
    start_time = datetime.datetime.now()

    #  1. Load Input Data 
    print("Loading 'ref_book.xlsx'...")
    try:
        data_file = pd.ExcelFile('ref_book.xlsx')
        
        # Read the sheets
        # We need 'item_name' from skus and 'store_location' from stores
        skus_df = pd.read_excel(data_file, 'skus')
        stores_df = pd.read_excel(data_file, 'stores')

        # Clean/Standardize types to strings to ensure merging works
        skus_df['hd_skus'] = skus_df['hd_skus'].astype(str).str.strip()
        stores_df['hd_store_num'] = stores_df['hd_store_num'].astype(str).str.strip()

        # Create lists for iteration
        hd_skus_list = skus_df['hd_skus'].tolist()
        hd_store_nums = stores_df['hd_store_num'].tolist()

    except Exception as e:
        print(f"[CRITICAL] Failed to load excel file: {e}")
        return

    collected_data = []
    any_success = False

    #  2. Iterate Stores and SKUs 
    for store_number in hd_store_nums:
        print(f"\n{'='*50}\n- STARTING STORE {store_number} -\n{'='*50}")
        
        profile_dir = f"./hd_temp_profile_{store_number}"
        driver = None

        try:
            #  NEW: Check and delete profile before starting driver 
            if os.path.exists(profile_dir):
                print(f"  → Deleting old profile directory: {profile_dir}")
                # Use shutil.rmtree to remove the directory and all its contents
                shutil.rmtree(profile_dir, ignore_errors=True) 

            # The driver will now create a fresh profile directory if it doesn't exist
            driver = create_driver(profile_dir=profile_dir)
            
            # Navigate to the store
            if not switch_store(driver, store_number):
                print(f"Store {store_number} switch failed - skipping SKUs for this store.")
                continue

            any_success = True

            # Record the current date
            current_date = datetime.datetime.now().strftime("%Y-%m-%d, %H:%M:%S")

            # Iterate through every SKU for this specific store
            for sku in hd_skus_list:
                print(f"\nChecking SKU {sku} at store {store_number}...")
                
                # Use perform_noise to do something random 30% of the time
                if random.random() <= 0.30:
                    perform_noise(driver)

                # Get the data
                sku_info = get_sku_info(driver, sku)
                
                # Append raw data to list
                collected_data.append({
                    'hd_store_num': store_number, # Will match 'hd_stores' in excel for merging
                    'online_sku': sku,            # Will match 'hd_skus' in excel for merging
                    'price': sku_info['price'],
                    'stock': sku_info['stock'],
                    'store_name': 'Home Depot',    # Hardcoded for now
                    'timestamp': current_date
                })

                random_sleep(3.6, 6.3)

        except WebDriverException as e:
            print(f"\n[CRITICAL ERROR] WebDriver failed for store {store_number}. {e}")
        except Exception as e:
            print(f"\n[CRITICAL ERROR] Unexpected error with store {store_number}: {e}")

        finally:
            if driver:
                driver.quit()
                time.sleep(random.uniform(15, 20))
                print(f"\nBrowser closed for store {store_number}")
            
            #  Delete the profile after the browser is closed 
            if os.path.exists(profile_dir):
                try:
                    print(f"  → Cleaning up profile directory: {profile_dir}")
                    shutil.rmtree(profile_dir)
                    print(f"  Profile {profile_dir} deleted successfully.")
                except Exception as e:
                    print(f"  [WARNING] Failed to clean up directory {profile_dir}: {e}")


    #  3. Process and Save Data 
    if not collected_data:
        print("\nNo data collected. Exiting without saving.")
        return

    print("\nProcessing data and saving to CSV...")
    
    # Convert list of dicts to DataFrame
    results_df = pd.DataFrame(collected_data)

    #  Merge 1: Add 'item_name' 
    results_df = pd.merge(
        results_df, 
        skus_df[['hd_skus', 'item_name']], 
        left_on='online_sku', 
        right_on='hd_skus', 
        how='left'
    )

    #  Merge 2: Add 'store_location' 
    # Merge on Store Number. (results has 'hd_store_num', excel has 'hd_stores')
    results_df = pd.merge(
        results_df, 
        stores_df[['hd_store_num', 'store_location']], 
        left_on='hd_store_num', 
        right_on='hd_store_num', 
        how='left'
    )


    # Specify final columns and order here
    final_cols = [
        'store_name', 
        'item_name', 
        'hd_store_num', 
        'online_sku', 
        'store_location', 
        'stock', 
        'price',
        'timestamp'
    ]
    
    # Filter and reorder columns
    final_df = results_df.reindex(columns=final_cols)

    # Save to CSV
    output_filename = 'hd_data.csv'

    # Check if CSV exits
    file_exists = os.path.exists(output_filename)

    # 1. If file exists, append the data without creating a new header, i.e. mode='a'
    # 2. If the file does not exist, create it and write the header
    final_df.to_csv(
        output_filename,
        mode='a' if file_exists else 'w',
        header=not file_exists,
        index=False
    )
    
    print(f"\n Success! Results {'appended to' if file_exists else 'saved to'} '{output_filename}'")

    # Print out how long the program ran for
    print(f'Total run time: {datetime.datetime.now() - start_time}')
    
if __name__ == "__main__":
    main()