import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    StaleElementReferenceException,
)
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BumbleAutoSwiper:
    def __init__(self, headless=False, attach_to_existing=False, debugger_address="127.0.0.1:9222"):
        """
        Initialize the Bumble auto swiper.
        
        Args:
            headless (bool): Run browser in headless mode if True
            attach_to_existing (bool): Attach to an existing Chrome session
            debugger_address (str): Debugger address for existing Chrome session
        """
        self.driver = None
        self.wait = None
        self.headless = headless
        self.attach_to_existing = attach_to_existing
        self.debugger_address = debugger_address
        self.swipe_count = 0
        self.like_count = 0
        self.pass_count = 0

    def setup_driver(self):
        """Set up the Chrome WebDriver."""
        try:
            options = webdriver.ChromeOptions()
            
            if self.attach_to_existing:
                options.add_experimental_option("debuggerAddress", self.debugger_address)
                if self.headless:
                    logger.warning("Headless mode is ignored when attaching to an existing Chrome session")
            elif self.headless:
                options.add_argument("--headless")
            
            # Add common arguments for better compatibility
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
            
            # Use webdriver-manager to automatically download and manage ChromeDriver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            self.wait = WebDriverWait(self.driver, 10)
            logger.info("WebDriver initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {e}")
            raise

    def debugger_port_open(self):
        """Check if the remote debugging port is reachable."""
        if not self.attach_to_existing:
            return True
        try:
            import socket
            host, port = self.debugger_address.split(":")
            with socket.create_connection((host, int(port)), timeout=2):
                return True
        except Exception:
            return False

    def open_bumble(self, navigate=True):
        """Open the Bumble website."""
        try:
            if self.attach_to_existing and not navigate:
                logger.info("Attach mode: using the currently active tab without navigation")
                return
            self.driver.get("https://bumble.com")
            logger.info("Navigated to Bumble.com")
            time.sleep(3)  # Wait for page to load
            
        except Exception as e:
            logger.error(f"Failed to open Bumble: {e}")
            raise

    def login(self, email, password):
        """
        Log in to Bumble.
        
        Args:
            email (str): Bumble account email
            password (str): Bumble account password
        """
        try:
            logger.info("Attempting to log in...")
            
            # Click on log in button if available
            try:
                login_button = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Log in')]"))
                )
                login_button.click()
                logger.info("Clicked log in button")
                time.sleep(2)
            except TimeoutException:
                logger.warning("Log in button not found, might already be logged in")
                return
            
            # Enter email
            email_input = self.wait.until(
                EC.presence_of_element_located((By.NAME, "email"))
            )
            email_input.clear()
            email_input.send_keys(email)
            logger.info("Entered email")
            
            # Enter password
            password_input = self.driver.find_element(By.NAME, "password")
            password_input.clear()
            password_input.send_keys(password)
            logger.info("Entered password")
            
            # Click submit button
            submit_button = self.driver.find_element(
                By.XPATH, "//button[contains(text(), 'Log in')]"
            )
            submit_button.click()
            logger.info("Submitted login form")
            
            # Wait for page to load after login
            time.sleep(5)
            
        except Exception as e:
            logger.error(f"Login failed: {e}")
            raise

    def find_like_button(self):
        """
        Find the like button on the current profile.
        
        Returns:
            WebElement or None: The like button element
        """
        try:
            # Try multiple possible selectors for like button
            selectors = [
                "//button[contains(@aria-label, 'Like')]",
                "//button[contains(@aria-label, 'like')]",
                "//button[@aria-label='Like this profile']",
                "//svg[contains(@viewBox, '0 0')]/ancestor::button",
                "//button[contains(@class, 'Button-like')]",
            ]
            
            for selector in selectors:
                try:
                    like_button = self.driver.find_element(By.XPATH, selector)
                    if like_button.is_displayed() and like_button.is_enabled():
                        return like_button
                except NoSuchElementException:
                    continue
            
            return None
            
        except Exception as e:
            logger.debug(f"Error finding like button: {e}")
            return None

    def find_pass_button(self):
        """
        Find the pass/dislike button on the current profile.
        
        Returns:
            WebElement or None: The pass button element
        """
        try:
            # Try multiple possible selectors for pass/dislike button
            selectors = [
                "//button[contains(@aria-label, 'Pass')]",
                "//button[contains(@aria-label, 'pass')]",
                "//button[@aria-label='Pass on this profile']",
                "//button[contains(@class, 'Button-pass')]",
            ]
            
            for selector in selectors:
                try:
                    pass_button = self.driver.find_element(By.XPATH, selector)
                    if pass_button.is_displayed() and pass_button.is_enabled():
                        return pass_button
                except NoSuchElementException:
                    continue
            
            return None
            
        except Exception as e:
            logger.debug(f"Error finding pass button: {e}")
            return None

    def like_profile(self):
        """Like the current profile using right arrow key."""
        try:
            # Try using keyboard arrow key first (more reliable)
            self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.RIGHT)
            self.like_count += 1
            self.swipe_count += 1
            logger.info(f"Liked profile using arrow key (Total likes: {self.like_count})")
            time.sleep(1)
            return True
                
        except Exception as e:
            logger.warning(f"Arrow key failed, trying button click: {e}")
            try:
                like_button = self.find_like_button()
                if like_button:
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", like_button)
                    time.sleep(0.5)
                    like_button.click()
                    self.like_count += 1
                    self.swipe_count += 1
                    logger.info(f"Liked profile using button (Total likes: {self.like_count})")
                    time.sleep(1)
                    return True
                else:
                    logger.warning("Like button not found")
                    return False
            except Exception as e2:
                logger.error(f"Failed to like profile: {e2}")
                return False

    def pass_profile(self):
        """Pass on the current profile using left arrow key."""
        try:
            # Try using keyboard arrow key first (more reliable)
            self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.LEFT)
            self.pass_count += 1
            self.swipe_count += 1
            logger.info(f"Passed on profile using arrow key (Total passes: {self.pass_count})")
            time.sleep(1)
            return True
                
        except Exception as e:
            logger.warning(f"Arrow key failed, trying button click: {e}")
            try:
                pass_button = self.find_pass_button()
                if pass_button:
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", pass_button)
                    time.sleep(0.5)
                    pass_button.click()
                    self.pass_count += 1
                    self.swipe_count += 1
                    logger.info(f"Passed on profile using button (Total passes: {self.pass_count})")
                    time.sleep(1)
                    return True
                else:
                    logger.warning("Pass button not found")
                    return False
            except Exception as e2:
                logger.error(f"Failed to pass profile: {e2}")
                return False

    def auto_swipe(self, num_swipes=10, like_ratio=0.7):
        """
        Automatically swipe through profiles.
        
        Args:
            num_swipes (int): Number of profiles to swipe
            like_ratio (float): Ratio of likes vs passes (0.0 to 1.0)
        """
        import random
        
        logger.info(f"Starting auto swipe: {num_swipes} swipes with {like_ratio*100}% like ratio")
        
        for i in range(num_swipes):
            try:
                # Randomly decide to like or pass based on ratio
                should_like = random.random() < like_ratio
                
                if should_like:
                    success = self.like_profile()
                else:
                    success = self.pass_profile()
                
                if not success:
                    logger.warning(f"Swipe {i+1} failed, continuing...")
                    time.sleep(2)
                
                # Random delay between swipes to appear human-like
                delay = random.uniform(2, 4)
                time.sleep(delay)
                
            except Exception as e:
                logger.error(f"Error during swipe {i+1}: {e}")
                time.sleep(2)
                continue
        
        logger.info(f"Auto swipe completed. Total swipes: {self.swipe_count}, Likes: {self.like_count}, Passes: {self.pass_count}")

    def get_stats(self):
        """Get current swiping statistics."""
        return {
            "total_swipes": self.swipe_count,
            "likes": self.like_count,
            "passes": self.pass_count,
        }

    def close(self):
        """Close the WebDriver."""
        if self.driver:
            self.driver.quit()
            logger.info("WebDriver closed")


def main():
    """Main function to run the Bumble auto swiper."""
    
    # Initialize the swiper to attach to an existing Chrome session
    debugger_address = input("Debugger address (default 127.0.0.1:9222): ").strip() or "127.0.0.1:9222"
    if debugger_address.isdigit():
        debugger_address = f"127.0.0.1:{debugger_address}"
    swiper = BumbleAutoSwiper(headless=False, attach_to_existing=True, debugger_address=debugger_address)
    
    try:
        logger.info("Attach mode enabled. Make sure Chrome is running with remote debugging and you are logged in.")
        input("Press Enter after Bumble is open and logged in...")

        if not swiper.debugger_port_open():
            logger.error(f"Cannot reach Chrome debugging port at {debugger_address}. Start Chrome with --remote-debugging-port and try again.")
            return
        
        # Setup and attach to browser
        swiper.setup_driver()
        swiper.open_bumble(navigate=not swiper.attach_to_existing)
        
        # Wait for user to navigate to the discover/swipe page if needed
        logger.info("Please navigate to the swipe/discover page manually if needed")
        time.sleep(3)
        
        # Get number of swipes from user
        num_swipes = int(input("How many profiles do you want to swipe? "))
        like_ratio = float(input("What percentage of likes? (0.0-1.0, e.g., 0.7 for 70%): "))
        
        # Start auto swiping
        swiper.auto_swipe(num_swipes=num_swipes, like_ratio=like_ratio)
        
        # Print final stats
        stats = swiper.get_stats()
        logger.info(f"Final stats: {stats}")
        
        # Keep browser open for a while
        logger.info("Keeping browser open for 5 seconds. Press Ctrl+C to exit earlier.")
        time.sleep(5)
        
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        swiper.close()


if __name__ == "__main__":
    main()
