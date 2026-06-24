"""
TripAdvisor Review Scraper
"""
import requests
import re
import json
import time
import logging
from bs4 import BeautifulSoup
from typing import List, Dict, Tuple, Optional

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
    from selenium.common.exceptions import NoSuchElementException, TimeoutException
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HotelScraper:
    """Scrape hotel reviews from TripAdvisor"""
    
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate, br',
        'DNT': '1',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)
        self.reviews = []
    
    def extract_hotel_info(self, url: str) -> Tuple[Optional[str], str]:
        """Extract hotel ID and name from URL"""
        hotel_id = re.search(r'd([0-9]+)-Reviews-', url)
        hotel_id = hotel_id.group(1) if hotel_id else None
        
        hotel_name = re.search(r'Reviews-(.+?)\.html', url)
        hotel_name = hotel_name.group(1).replace('_', ' ') if hotel_name else "Unknown Hotel"
        
        return hotel_id, hotel_name
    
    def _parse_review_card(self, card) -> Dict:
        """Parse a single review card from BeautifulSoup"""
        review = {
            'title': '', 'text': '', 'rating': None,
            'review_date': '', 'author': 'Anonymous',
            'date_of_stay': '', 'trip_type': 'Unknown'
        }
        
        try:
            title = (card.find('span', class_='noQuotes') or 
                    card.find('a', class_='ui_header') or 
                    card.find('div', {'data-testid': 'review-title'}))
            review['title'] = title.get_text(strip=True) if title else ''
            
            text = (card.find('p', class_='partial_entry') or 
                   card.find('span', class_=re.compile(r'._T')) or 
                   card.find('div', {'data-testid': 'review-text'}))
            if text:
                for a in text.find_all('a'): a.decompose()
                review['text'] = text.get_text(strip=True)
            
            bubble = (card.find('span', class_=re.compile(r'ui_bubble_rating')) or 
                     card.find('div', {'data-testid': 'review-rating'}))
            if bubble:
                aria = bubble.get('aria-label', '')
                match = re.search(r'(\d+)', aria)
                if match:
                    review['rating'] = int(match.group(1))
                else:
                    classes = bubble.get('class', [])
                    for c in classes:
                        if 'bubble_' in c:
                            review['rating'] = int(c.split('_')[-1]) // 10
                            break
            
            date = (card.find('span', class_='ratingDate') or 
                   card.find('span', class_=re.compile(r'teHYY')) or 
                   card.find('div', {'data-testid': 'review-date'}))
            review['review_date'] = date.get_text(strip=True) if date else ''
            
            author = (card.find('div', class_='info_text') or 
                     card.find('a', href=re.compile(r'/Profile/')))
            review['author'] = author.get_text(strip=True) if author else 'Anonymous'
            
        except Exception:
            pass
        
        return review
    
    def _parse_jsonld_reviews(self, soup) -> List[Dict]:
        """Parse reviews from JSON-LD structured data"""
        reviews = []
        scripts = soup.find_all('script', type='application/ld+json')
        
        for script in scripts:
            try:
                data = json.loads(script.string)
                if isinstance(data, list):
                    for item in data:
                        if item.get('@type') == 'Review':
                            reviews.append({
                                'title': item.get('name', ''),
                                'text': item.get('reviewBody', ''),
                                'rating': item.get('reviewRating', {}).get('ratingValue'),
                                'author': item.get('author', {}).get('name', 'Anonymous'),
                                'review_date': item.get('datePublished', ''),
                                'date_of_stay': '', 'trip_type': 'Unknown'
                            })
                elif isinstance(data, dict) and data.get('@type') == 'Review':
                    reviews.append({
                        'title': data.get('name', ''),
                        'text': data.get('reviewBody', ''),
                        'rating': data.get('reviewRating', {}).get('ratingValue'),
                        'author': data.get('author', {}).get('name', 'Anonymous'),
                        'review_date': data.get('datePublished', ''),
                        'date_of_stay': '', 'trip_type': 'Unknown'
                    })
            except Exception:
                continue
        
        return reviews
    
    def scrape_with_requests(self, url: str, max_reviews: int = 200) -> List[Dict]:
        """Scrape using requests + BeautifulSoup"""
        reviews = []
        offset = 0
        page = 1
        
        while len(reviews) < max_reviews:
            if '?' in url:
                page_url = f"{url}&start={offset}"
            else:
                page_url = f"{url}?start={offset}"
            
            logger.info(f"Fetching page {page} (offset: {offset})...")
            
            try:
                response = self.session.get(page_url, timeout=30)
                if response.status_code != 200:
                    logger.warning(f"HTTP {response.status_code}")
                    break
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                review_cards = (
                    soup.find_all('div', {'data-testid': 'review-card'}) or
                    soup.find_all('div', {'data-automation': 'reviewCard'}) or
                    soup.find_all('div', class_='review-container') or
                    soup.find_all('div', class_=re.compile(r'review'))
                )
                
                review_cards = [c for c in review_cards if c.find('p') or c.find('div', {'data-testid': 'review-text'})]
                
                if not review_cards:
                    jsonld_reviews = self._parse_jsonld_reviews(soup)
                    if jsonld_reviews:
                        reviews.extend(jsonld_reviews[:max_reviews - len(reviews)])
                    break
                
                logger.info(f"Found {len(review_cards)} review cards")
                
                for card in review_cards:
                    review = self._parse_review_card(card)
                    if review and review['text'] and len(review['text']) > 20:
                        reviews.append(review)
                        if len(reviews) >= max_reviews:
                            break
                
                if len(review_cards) < 5:
                    break
                
                offset += len(review_cards)
                page += 1
                time.sleep(1.5)
                
            except Exception as e:
                logger.error(f"Error on page {page}: {e}")
                break
        
        return reviews
    
    def scrape_with_selenium(self, url: str, max_reviews: int = 200) -> List[Dict]:
        """Scrape using Selenium for JavaScript-rendered pages"""
        if not SELENIUM_AVAILABLE:
            logger.warning("Selenium not available")
            return []
        
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        options.add_argument(f'user-agent={self.HEADERS["User-Agent"]}')
        
        driver = None
        reviews = []
        
        try:
            driver = webdriver.Chrome(options=options)
            driver.get(url)
            wait = WebDriverWait(driver, 20)
            
            try:
                cookie_btn = wait.until(EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(text(), 'Accept') or contains(text(), 'I agree') or contains(text(), 'Accept All')]")))
                cookie_btn.click()
                time.sleep(1)
            except (TimeoutException, NoSuchElementException):
                pass
            
            collected = 0
            page_num = 1
            
            while collected < max_reviews:
                try:
                    wait.until(EC.presence_of_all_elements_located(
                        (By.CSS_SELECTOR, "[data-testid='review-card']")))
                except TimeoutException:
                    try:
                        wait.until(EC.presence_of_all_elements_located(
                            (By.CSS_SELECTOR, "[data-automation='reviewCard']")))
                    except TimeoutException:
                        break
                
                cards = driver.find_elements(By.CSS_SELECTOR, "[data-testid='review-card']") or \
                       driver.find_elements(By.CSS_SELECTOR, "[data-automation='reviewCard']")
                
                logger.info(f"Selenium found {len(cards)} cards")
                
                for card in cards:
                    try:
                        title_elem = card.find_elements(By.CSS_SELECTOR, "[data-testid='review-title']") or \
                                    card.find_elements(By.CSS_SELECTOR, "[data-test-target='review-title']")
                        title = title_elem[0].text if title_elem else ''
                        
                        text_elem = card.find_elements(By.CSS_SELECTOR, "[data-testid='review-text']") or \
                                   card.find_elements(By.CSS_SELECTOR, "[data-test-target='review-body']")
                        text = text_elem[0].text if text_elem else ''
                        
                        rating_elem = card.find_elements(By.CSS_SELECTOR, "[data-testid='review-rating']")
                        rating = None
                        if rating_elem:
                            aria = rating_elem[0].get_attribute('aria-label') or ''
                            match = re.search(r'(\d+)', aria)
                            if match:
                                rating = int(match.group(1))
                        
                        date_elem = card.find_elements(By.CSS_SELECTOR, "[data-testid='review-date']")
                        date = date_elem[0].text if date_elem else ''
                        
                        if text and len(text) > 20:
                            reviews.append({
                                'title': title,
                                'text': text,
                                'rating': rating,
                                'review_date': date,
                                'author': 'Unknown',
                                'date_of_stay': '',
                                'trip_type': 'Unknown'
                            })
                            collected += 1
                    except Exception:
                        continue
                
                try:
                    next_btn = driver.find_element(By.CSS_SELECTOR, "[data-testid='next-page']") or \
                              driver.find_element(By.CSS_SELECTOR, "[aria-label='Next page']")
                    driver.execute_script("arguments[0].scrollIntoView();", next_btn)
                    next_btn.click()
                    time.sleep(2)
                    page_num += 1
                except NoSuchElementException:
                    break
                    
        except Exception as e:
            logger.error(f"Selenium error: {e}")
        finally:
            if driver:
                driver.quit()
        
        return reviews
    
    def scrape(self, url: str, max_reviews: int = 200, use_selenium: bool = False) -> Tuple[List[Dict], str]:
        """Main scraping method"""
        hotel_id, hotel_name = self.extract_hotel_info(url)
        logger.info(f"Scraping: {hotel_name} (ID: {hotel_id})")
        
        if use_selenium and SELENIUM_AVAILABLE:
            reviews = self.scrape_with_selenium(url, max_reviews)
        else:
            reviews = self.scrape_with_requests(url, max_reviews)
            
            if not reviews and SELENIUM_AVAILABLE:
                logger.info("No reviews with requests, trying Selenium...")
                reviews = self.scrape_with_selenium(url, max_reviews)
        
        self.reviews = reviews
        logger.info(f"Total reviews scraped: {len(reviews)}")
        return reviews, hotel_name