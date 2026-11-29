#
#
#
# ppromania > https://ppromania.ro/en/career-opportunities/

from sites.website_scraper_bs4 import BS4Scraper
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
import html
import re
import json


class ppromaniaScraper(BS4Scraper):

    """
    A class for scraping job data from ppromania website.
    """
    url = 'https://ppromania.ro/jm-ajax/get_listings/'
    url_logo = 'https://ppromania.ro/wp-content/uploads/2021/04/pp-Logo-web.png'
    company_name = 'ppromania'

    def __init__(self):
        """
        Initialize the BS4Scraper class.
        """
        super().__init__(self.company_name, self.url_logo)

    def scrape_jobs(self):
        """
        Scrape job data from ppromania website.
        """
        data = self._fetch_jobs_api()

        if not data or "html" not in data:
            print("WARNING: Could not fetch job data - site may be protected by bot detection")
            self.job_titles = []
            self.job_urls = []
            self.job_cities = []
            return

        self.job_titles = [html.unescape(title) for title in re.findall(r'<h3>(.*?)<\/h3>', data["html"])]
        self.job_urls = re.findall(r'<a href="(.*?)">\n', data["html"])
        self.job_cities = re.findall(r'class="location">\n\t\t\t(.*?)\t\t</div>', data["html"])

        self.format_data()

    def _fetch_jobs_api(self):
        """
        Fetch jobs from the API endpoint after clearing the site's JS challenge.
        """
        options = Options()
        options.add_argument('--headless=new')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
        options.add_experimental_option('excludeSwitches', ['enable-automation', 'enable-logging'])
        driver = webdriver.Chrome(options=options)

        try:
            driver.get('https://ppromania.ro/en/career-opportunities/')
            WebDriverWait(driver, 90).until(
                lambda browser: browser.title and 'One moment' not in browser.title
            )
            response = driver.execute_async_script(
                """
                const done = arguments[arguments.length - 1];
                fetch(arguments[0], {
                    method: 'POST',
                    credentials: 'include',
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest',
                        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'
                    }
                })
                    .then(result => result.text())
                    .then(text => done(text))
                    .catch(error => done(''));
                """,
                self.url,
            )
        finally:
            driver.quit()

        try:
            return json.loads(response)
        except (json.JSONDecodeError, TypeError):
            return {"html": ""}
        
    def sent_to_future(self):
        self.send_to_viitor()
    
    def return_data(self):
        self.scrape_jobs()
        return self.formatted_data, self.company_name

    def format_data(self):
        """
        Iterate over all job details and send to the create jobs dictionary.
        """
        for job_title, job_city, job_url in zip(self.job_titles, self.job_cities, self.job_urls):
            job_city = job_city.split('|')[0].replace(' / Ilfov', '').strip()
            job_city = re.sub(r',\s*Romania$', '', job_city).strip()

            if "Remote" in job_city:
                job_city = "all"
                remote = "remote"
            else:
                remote = "On-site"
                if job_city in ("East Romania", "Romania"):
                    job_city = "all"
                elif job_city == "Bucharest":
                    job_city = "Bucuresti"

            self.create_jobs_dict(job_title, job_url, "România", job_city.split(), remote)

if __name__ == "__main__":
    ppromania = ppromaniaScraper()
    ppromania.scrape_jobs()
    ppromania.sent_to_future()
    
    

