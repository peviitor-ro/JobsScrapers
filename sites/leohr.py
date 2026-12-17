#
#
#
#
## LeoHR > https://www.leohr.ro/jobs

import os
import subprocess
import time

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from sites.website_scraper_selenium import SeleniumScraper


class LeohrScraper(SeleniumScraper):
    
    """
    A class for scraping job data from LeoHr website.
    """
    url = 'https://www.leohr.ro/jobs'
    url_logo = 'https://www.leohr.ro/images/firma-de-recrutare.png'
    company_name = 'Leohr'
    _xvfb_proc = None
    
    def __init__(self):
        """
        Initialize the SeleniumScraper class.
        """
        super().__init__(self.company_name, self.url_logo)
        
    def driver(self):
        # The site is protected by bot-detection that blocks headless browsers.
        # Run Chrome in headed mode under a virtual display.
        if not os.environ.get("DISPLAY"):
            self._xvfb_proc = subprocess.Popen(
                ["Xvfb", ":99", "-screen", "0", "1920x1080x24"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            os.environ["DISPLAY"] = ":99"
            time.sleep(1)

        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option('excludeSwitches', ['enable-automation', 'enable-logging'])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument(
            'user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 '
            '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
        )

        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
            'source': """
Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
window.chrome = {runtime: {}, loadTimes: function(){}, csi: function(){}};
Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']});
Object.defineProperty(navigator, 'plugins', {get: () => { const p=[1,2,3,4,5]; p.length=5; return p; }});
Object.defineProperty(navigator, 'mimeTypes', {get: () => { const m=[1,2,3]; m.length=3; return m; }});
"""
        })
        try:
            self.driver.maximize_window()
        except Exception:
            pass

    def close_browser(self):
        super().close_browser()
        if self._xvfb_proc is not None:
            self._xvfb_proc.terminate()
            try:
                self._xvfb_proc.wait(timeout=5)
            except Exception:
                self._xvfb_proc.kill()
            self._xvfb_proc = None

    def get_response(self):
        self.driver()
        self.open_website(self.url)
        self.set_expected_wait()
        # Wait for bot-protection challenge to resolve and jobs to render.
        for _ in range(30):
            if "One moment" not in self.driver.title:
                break
            time.sleep(2)
        time.sleep(2)
        self.soup = BeautifulSoup(self.driver.page_source, 'lxml')
    
    def scrape_jobs(self):
        """
        Scrape job data from LeoHr website.
        """

        job_titles_elements = self.soup.select('section.section-60.section-md-50 h6 > a')
        job_urls_elements = self.soup.select('.buton-job')
        job_cities_elements = self.soup.select("div.page > main > section > div > div > div > div > div > p")
        
        self.job_titles = [' '.join(el.get_text(" ", strip=True).split()) for el in job_titles_elements]
        self.job_urls = [el.get('href', '').strip() for el in job_urls_elements]
        self.job_cities = [' '.join(el.get_text(" ", strip=True).split()) for el in job_cities_elements]

        self.format_data()
        
    def sent_to_future(self):
        self.send_to_viitor()
    
    def return_data(self):
        self.get_response()
        self.scrape_jobs()
        self.close_browser()
        return self.formatted_data, self.company_name

    def format_data(self):
        """
        Iterate over all job details and send to the create jobs dictionary.
        """
    
        for job_title, job_city, job_url in zip(self.job_titles, self.job_cities, self.job_urls):
            if not job_title or not job_url:
                continue
            job_url = job_url.strip()
            if job_url.startswith('/'):
                job_url = 'https://www.leohr.ro' + job_url
            cities = [c.strip() for c in job_city.replace("Bucharest", "Bucuresti").split(",") if c.strip()]
            if not cities:
                cities = ["Bucuresti"]
            self.create_jobs_dict(job_title, job_url, "Romania", cities)
            
            

if __name__ == "__main__":
    Leohr = LeohrScraper()
    Leohr.get_response()
    Leohr.scrape_jobs()
    Leohr.sent_to_future()
    Leohr.close_browser()
