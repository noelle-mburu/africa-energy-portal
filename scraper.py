"""
Africa Energy Portal Scraper Module
This module contains the AfricaEnergyScraper class which automates
the downloading of datasets from the Africa Energy Portal using Selenium.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import logging
import sys
from pathlib import Path
from . import config

# Windows-safe symbols (fallback to ASCII if Unicode fails)
try:
    CHECK = "✓"
    CROSS = "✗"
    # Test if these work
    sys.stdout.buffer.write(CHECK.encode('utf-8'))
    sys.stdout.buffer.write(CROSS.encode('utf-8'))
except:
    CHECK = "[OK]"
    CROSS = "[X]"

logger = logging.getLogger(__name__)


class AfricaEnergyScraper:
    """Main scraper class for Africa Energy Portal"""
    
    def __init__(self, headless=None):
        """Initialize the scraper"""
        logger.info("Initializing Africa Energy Scraper...")
        
        if headless is None:
            headless = config.HEADLESS_MODE
        
        self.headless = headless
        self.driver = None
        self.wait = None
        self.files_downloaded = 0
        self.files_expected = len(config.MAIN_CATEGORIES) * len(config.YEARS)
        
        logger.info(f"Expected downloads: {self.files_expected}")
    
    def setup_browser(self):
        """Setup Chrome browser with Selenium"""
        logger.info("Setting up Chrome browser...")
        
        options = webdriver.ChromeOptions()
        
        prefs = {
            "download.default_directory": str(config.DOWNLOADS_DIR.absolute()),
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True
        }
        options.add_experimental_option("prefs", prefs)
        
        if self.headless:
            options.add_argument('--headless')
            logger.info("Running in headless mode")
        
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--log-level=3')
        options.add_experimental_option('excludeSwitches', ['enable-logging'])
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        self.wait = WebDriverWait(self.driver, config.BROWSER_TIMEOUT)
        
        logger.info(f"{CHECK}  Browser ready")
    
    def navigate_to_database(self):
        """Navigate to the Africa Energy Portal database page"""
        logger.info(f"Navigating to: {config.BASE_URL}")
        
        try:
            self.driver.get(config.BASE_URL)
            
            # Wait for page to be ready
            logger.info("  Waiting for page to load...")
            time.sleep(config.DELAY_AFTER_PAGE_LOAD)
            
            # Wait for body to load
            self.wait.until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Wait for Select2 to be initialized (key indicator page is ready)
            logger.info("  Waiting for page elements to initialize...")
            self.wait.until(
                EC.presence_of_element_located((
                    By.CLASS_NAME,
                    "select2-selection__rendered"
                ))
            )
            
            # Extra time for JavaScript to fully initialize
            time.sleep(3)
            
            logger.info(f"{CHECK}  Page loaded and ready")
            return True
            
        except Exception as e:
            logger.error(f"{CROSS}  Navigation failed: {e}")
            return False
    
    def select_main_grouping(self, category):
        """Select main grouping from dropdown"""
        logger.info(f"  Selecting category: {category}")
        
        try:
            # Wait for element to be present
            time.sleep(2)
            
            # Get current selection
            current_selection = self.wait.until(
                EC.presence_of_element_located((
                    By.CLASS_NAME,
                    "select2-selection__rendered"
                ))
            )
            
            # Check if already selected
            if current_selection.text == category:
                logger.info(f"  {CHECK}  Already selected: {category}")
                return True
            
            # Need to change selection - click to open dropdown
            logger.info(f"  Current: '{current_selection.text}', changing to: '{category}'")
            current_selection.click()
            logger.info(f"  {CHECK}  Opened dropdown")
            time.sleep(config.DELAY_AFTER_SELECTION)
            
            # Click the new option (visible since not currently selected)
            option_xpath = f"//li[contains(@class, 'select2-results__option') and normalize-space(text())='{category}']"
            option = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, option_xpath))
            )
            option.click()
            time.sleep(config.DELAY_AFTER_SELECTION)
            
            logger.info(f"  {CHECK}  Selected: {category}")
            
            # CRITICAL FIX: Close the dropdown by clicking elsewhere or pressing ESC
            # The dropdown can cover the SELECT ALL THEMES button
            logger.info("  Closing dropdown to reveal SELECT ALL THEMES...")
            try:
                # Method 1: Click on a neutral area to close dropdown
                # Click on the body or a safe area away from interactive elements
                self.driver.execute_script("document.body.click();")
                time.sleep(1)
                logger.info(f"  {CHECK}  Dropdown closed")
            except:
                # Method 2: Press ESC key as fallback
                try:
                    from selenium.webdriver.common.keys import Keys
                    from selenium.webdriver.common.action_chains import ActionChains
                    ActionChains(self.driver).send_keys(Keys.ESCAPE).perform()
                    time.sleep(1)
                    logger.info(f"  {CHECK}  Dropdown closed (ESC)")
                except:
                    logger.warning("  Could not explicitly close dropdown, continuing...")
            
            return True
            
        except Exception as e:
            logger.error(f"  {CROSS}  Could not select category: {e}")
            return False
    
    def click_select_all_themes(self):
        """Click the SELECT ALL THEMES checkbox with multiple strategies"""
        logger.info("  Clicking SELECT ALL THEMES...")
        
        try:
            # Wait a bit longer for dropdown to fully close and element to be accessible
            time.sleep(2)
            
            # Try multiple selectors based on actual page structure
            # Priority order: most specific to most general
            selectors = [
                (By.XPATH, "//span[@class='checkbox-label' and text()='SELECT ALL THEMES']"),  # Exact match
                (By.XPATH, "//label[@class='checkbox-wrapper checkbox-text-small']"),  # The label wrapper
                (By.XPATH, "//span[@class='checkbox-label']"),  # Any checkbox-label span
                (By.XPATH, "//span[text()='SELECT ALL THEMES']"),  # Any span with exact text
                (By.XPATH, "//*[text()='SELECT ALL THEMES']"),  # Any element with exact text
                (By.XPATH, "//*[contains(text(), 'SELECT ALL')]"),  # Fallback to contains
            ]
            
            element_found = None
            for by_type, selector in selectors:
                try:
                    elements = self.driver.find_elements(by_type, selector)
                    for elem in elements:
                        # Check if element is displayed and contains the right text
                        if elem.is_displayed() and 'SELECT ALL THEMES' in elem.text:
                            element_found = elem
                            logger.info(f"  Found SELECT ALL THEMES")
                            break
                    if element_found:
                        break
                except:
                    continue
            
            if not element_found:
                raise Exception("Could not find SELECT ALL THEMES element with any selector")
            
            # Scroll into view
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element_found)
            time.sleep(1)
            
            # Try JavaScript click first (most reliable)
            try:
                self.driver.execute_script("arguments[0].click();", element_found)
                logger.info(f"  {CHECK}  Clicked SELECT ALL THEMES (JS click)")
            except:
                # Fallback to normal click
                element_found.click()
                logger.info(f"  {CHECK}  Clicked SELECT ALL THEMES (normal click)")
            
            time.sleep(config.DELAY_AFTER_SELECTION)
            
            # CRITICAL: After selecting themes, click APPLY button
            logger.info("  Clicking APPLY button after theme selection...")
            try:
                apply_btn = self.wait.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "a.apply-btn"))
                )
                self.driver.execute_script("arguments[0].click();", apply_btn)
                logger.info(f"  {CHECK}  Clicked APPLY button (after themes)")
                time.sleep(3)  # Wait for filters to apply
            except Exception as e:
                logger.warning(f"  Could not find/click APPLY button after themes: {e}")
                # Continue anyway - maybe there's no APPLY needed
            
            return True
            
        except Exception as e:
            logger.warning(f"  [!]  Could not click SELECT ALL: {e}")
            return False
    
    def select_year(self, year):
        """Select year from custom dropdown"""
        logger.info(f"  Selecting year: {year}")
        
        try:
            # Find specifically the "Select Year" dropdown
            year_dropdown = self.wait.until(
                EC.presence_of_element_located((
                    By.XPATH,
                    "//a[contains(@class, 'custom-dropdown-label') and contains(text(), 'Select Year')]"
                ))
            )
            
            # Scroll into view
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", year_dropdown)
            time.sleep(1)
            
            # Use JavaScript click to bypass click interception
            self.driver.execute_script("arguments[0].click();", year_dropdown)
            logger.info(f"  {CHECK}  Opened year dropdown")
            time.sleep(2)
            
            # CRITICAL FIX: Uncheck year 2022 if it's selected (it's auto-selected by default)
            if year != 2022:
                logger.info("  Unchecking default year 2022...")
                try:
                    year_2022_xpath = "//span[@class='checkbox-label' and normalize-space(text())='2022']"
                    year_2022_checkbox = self.driver.find_element(By.XPATH, year_2022_xpath)
                    
                    # Check if it's selected (look for 'selected' class or checked attribute on parent)
                    parent = year_2022_checkbox.find_element(By.XPATH, "./..")
                    is_selected = 'selected' in parent.get_attribute('class') or parent.find_element(By.TAG_NAME, 'input').is_selected()
                    
                    if is_selected:
                        # Click to uncheck it
                        self.driver.execute_script("arguments[0].click();", year_2022_checkbox)
                        logger.info(f"  {CHECK}  Unchecked year 2022")
                        time.sleep(1)
                    else:
                        logger.info("  Year 2022 not selected, skipping uncheck")
                except Exception as e:
                    logger.warning(f"  Could not uncheck 2022 (might not be selected): {e}")
                    # Continue anyway - maybe it wasn't selected
            
            # Try to find an input field to type the year
            try:
                # Look for a search/filter input in the dropdown
                search_input = self.driver.find_element(By.CSS_SELECTOR, 
                    "input[type='text'], input[type='search'], input.filter-input")
                search_input.clear()
                search_input.send_keys(str(year))
                logger.info(f"  {CHECK}  Typed year: {year} into search")
                time.sleep(1)
            except:
                logger.info("  No search input found, using direct selection")
            
            # Now try to find and click the target year checkbox
            year_xpath = f"//span[@class='checkbox-label' and normalize-space(text())='{year}']"
            
            # SPECIAL CASE: For year 2022, check if it's already selected
            if year == 2022:
                logger.info("  Checking if year 2022 is already selected...")
                try:
                    year_checkbox = self.driver.find_element(By.XPATH, year_xpath)
                    parent = year_checkbox.find_element(By.XPATH, "./..")
                    checkbox_input = parent.find_element(By.TAG_NAME, 'input')
                    
                    if checkbox_input.is_selected():
                        logger.info(f"  {CHECK}  Year 2022 already selected, skipping click")
                        # Don't click - it's already selected!
                    else:
                        # Not selected, need to click it
                        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", year_checkbox)
                        time.sleep(0.5)
                        self.driver.execute_script("arguments[0].click();", year_checkbox)
                        logger.info(f"  {CHECK}  Clicked year: {year}")
                except Exception as e:
                    logger.warning(f"  Could not check 2022 selection status: {e}")
                    # Try clicking anyway as fallback
                    year_checkbox = self.driver.find_element(By.XPATH, year_xpath)
                    self.driver.execute_script("arguments[0].click();", year_checkbox)
                    logger.info(f"  {CHECK}  Clicked year: {year} (fallback)")
            else:
                # For all other years (not 2022), click normally
                try:
                    # Wait for the specific year to appear
                    year_checkbox = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.XPATH, year_xpath))
                    )
                    
                    # Scroll it into view within its container
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", year_checkbox)
                    time.sleep(0.5)
                    
                    # Click with JavaScript
                    self.driver.execute_script("arguments[0].click();", year_checkbox)
                    logger.info(f"  {CHECK}  Clicked year: {year}")
                    
                except:
                    # Fallback: Find parent container and scroll within it
                    logger.info(f"  Trying alternative scroll method...")
                    
                    # Find the dropdown content container
                    dropdown_containers = self.driver.find_elements(By.CSS_SELECTOR,
                        ".custom-dropdown-content, .dropdown-content, .year-dropdown, [class*='dropdown']")
                    
                    for container in dropdown_containers:
                        try:
                            # Calculate scroll position (each year ~30px, need to scroll to year 2020)
                            # Years go from 2000-2022, so 2020 is position 20
                            year_position = int(year) - 2000
                            scroll_amount = year_position * 30  # Approximate pixels per year
                            
                            self.driver.execute_script(f"arguments[0].scrollTop = {scroll_amount};", container)
                            time.sleep(1)
                            
                            # Now try to find the year again
                            year_checkbox = self.driver.find_element(By.XPATH, year_xpath)
                            if year_checkbox.is_displayed():
                                self.driver.execute_script("arguments[0].click();", year_checkbox)
                                logger.info(f"  {CHECK}  Clicked year after scrolling container: {year}")
                                break
                        except:
                            continue
                    else:
                        raise Exception(f"Could not find or click year {year}")
            
            time.sleep(config.DELAY_AFTER_SELECTION)
            
            # Click APPLY button to confirm year selection
            logger.info("  Clicking APPLY button for year selection...")
            apply_btn = self.wait.until(
                EC.element_to_be_clickable((
                    By.CSS_SELECTOR,
                    "a.apply-btn"
                ))
            )
            apply_btn.click()
            logger.info(f"  {CHECK}  Clicked APPLY button for year")
            
            # Wait for page to refresh after APPLY
            time.sleep(3)
            
            logger.info(f"  {CHECK}  Year selected and applied: {year}")
            return True
            
        except Exception as e:
            logger.error(f"  {CROSS}  Could not select year: {e}")
            return False
    
    def click_download(self):
        """Click the download button with multiple fallback strategies"""
        logger.info("  Clicking download...")
        
        try:
            # Strategy 1: Wait longer for page to fully settle after APPLY
            logger.info("  Waiting for page to fully load after APPLY...")
            time.sleep(5)  # Longer wait to ensure visualizations render
            
            # Find the download button
            download_btn = self.wait.until(
                EC.presence_of_element_located((
                    By.CSS_SELECTOR,
                    ".download-btn-1"
                ))
            )
            
            # Strategy 2: Scroll to make button fully visible
            logger.info("  Scrolling to download button...")
            self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", download_btn)
            time.sleep(2)
            
            # Strategy 3: Move overlapping elements out of the way if possible
            try:
                # Try to hide the overlapping visualization div
                self.driver.execute_script("""
                    var overlay = document.querySelector('.visulisation-top-left');
                    if (overlay) {
                        overlay.style.zIndex = '-1';
                        overlay.style.pointerEvents = 'none';
                    }
                """)
                time.sleep(0.5)
            except:
                pass  # If this fails, continue anyway
            
            # Strategy 4: Try JavaScript click first (most reliable)
            try:
                self.driver.execute_script("arguments[0].click();", download_btn)
                logger.info(f"  {CHECK}  Download initiated (JS click)")
                return True
            except:
                pass  # If JS click fails, try normal click
            
            # Strategy 5: Try normal Selenium click as fallback
            try:
                download_btn.click()
                logger.info(f"  {CHECK}  Download initiated (normal click)")
                return True
            except:
                pass
            
            # Strategy 6: Try moving to element then clicking
            try:
                from selenium.webdriver.common.action_chains import ActionChains
                actions = ActionChains(self.driver)
                actions.move_to_element(download_btn).click().perform()
                logger.info(f"  {CHECK}  Download initiated (action chain)")
                return True
            except:
                pass
            
            # If all strategies failed
            raise Exception("All click strategies failed")
            
        except Exception as e:
            logger.error(f"  {CROSS}  Could not click download: {e}")
            return False
    
    def wait_for_download(self, timeout=None):
        """Wait for file download to complete"""
        if timeout is None:
            timeout = config.DOWNLOAD_TIMEOUT
        
        logger.info("  Waiting for download to complete...")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            downloading = list(config.DOWNLOADS_DIR.glob("*.crdownload"))
            
            if not downloading:
                time.sleep(2)
                logger.info("  ✓ Download complete")
                return True
            
            time.sleep(0.5)
        
        logger.error("  ✗ Download timeout!")
        return False
    
    def rename_latest_file(self, category, year):
        """Rename downloaded file to include category and year"""
        try:
            excel_files = list(config.DOWNLOADS_DIR.glob("*.xlsx"))
            
            if not excel_files:
                logger.error("  ✗ No file found to rename!")
                return False
            
            latest_file = max(excel_files, key=lambda p: p.stat().st_mtime)
            
            category_clean = category.replace(" and ", "_").replace(" ", "_")
            new_name = f"Database_{category_clean}_{year}.xlsx"
            new_path = config.DOWNLOADS_DIR / new_name
            
            if new_path.exists():
                new_path.unlink()
            
            latest_file.rename(new_path)
            logger.info(f"  {CHECK}  Renamed to: {new_name}")
            return True
        except Exception as e:
            logger.error(f"  {CROSS}  Rename error: {e}")
            return False
    
    def download_single_file(self, category, year):
        """Download one file for a specific category and year"""
        logger.info(f"Downloading: {category} - {year}")
        
        try:
            if not self.select_main_grouping(category):
                return False
            
            self.click_select_all_themes()
            
            if not self.select_year(year):
                return False
            
            if not self.click_download():
                return False
            
            if not self.wait_for_download():
                return False
            
            if not self.rename_latest_file(category, year):
                return False
            
            self.files_downloaded += 1
            logger.info(f"{CHECK} Progress: {self.files_downloaded}/{self.files_expected}")
            
            # Removed the delay here since we're refreshing the page anyway
            
            return True
        except Exception as e:
            logger.error(f"{CROSS}  Download failed: {e}")
            return False
    
    def download_all(self):
        """Download all files for all categories and years"""
        logger.info("\n" + "="*60)
        logger.info("STARTING DOWNLOAD PROCESS")
        logger.info("="*60)
        
        try:
            self.setup_browser()
            
            if not self.navigate_to_database():
                raise Exception("Could not navigate to database page")
            
            successful = 0
            failed = 0
            
            for category in config.MAIN_CATEGORIES:
                logger.info(f"\n{'='*60}")
                logger.info(f"Category: {category}")
                logger.info(f"{'='*60}")
                
                for year in config.YEARS:
                    if self.download_single_file(category, year):
                        successful += 1
                        
                        # KEY FIX: Refresh page between downloads
                        if successful + failed < self.files_expected:
                            logger.info("  Refreshing page for next download...")
                            if not self.navigate_to_database():
                                logger.error("  ✗ Failed to refresh page")
                            else:
                                logger.info("  ✓ Page refreshed and ready")
                    else:
                        failed += 1
                        logger.warning(f"[!]  Skipping {category}/{year}")
                        
                        # Also refresh after failure for clean state
                        if successful + failed < self.files_expected:
                            logger.info("  Refreshing page after failure...")
                            if not self.navigate_to_database():
                                logger.error("  ✗ Failed to refresh page")
                            else:
                                logger.info("  ✓ Page refreshed and ready")
            
            logger.info("\n" + "="*60)
            logger.info("DOWNLOAD COMPLETE")
            logger.info("="*60)
            logger.info(f"Successful: {successful}/{self.files_expected}")
            logger.info(f"Failed: {failed}")
            
            return successful, failed
        except Exception as e:
            logger.error(f"Fatal error: {e}")
            raise
        finally:
            self.close()
    
    def close(self):
        """Clean up and close browser"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Browser closed")
            except:
                pass


def download_all_data(headless=True):
    """Convenience function to download all data"""
    scraper = AfricaEnergyScraper(headless=headless)
    return scraper.download_all()