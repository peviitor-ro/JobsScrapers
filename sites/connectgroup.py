#
#
#
# connectgroup > https://www.connectgroup.com/careers/?_country=Romania

from sites.website_scraper_bs4 import BS4Scraper

class connectgroupScraper(BS4Scraper):

    """
    A class for scraping job data from connectgroup website.
    """
    url = 'https://www.connectgroup.com/careers/?_country=Romania'
    url_logo = 'https://www.connectgroup.com/images/logo-connectgroup.svg'
    company_name = 'connectgroup'

    def __init__(self):
        """
        Initialize the BS4Scraper class.
        """
        super().__init__(self.company_name, self.url_logo)

    def get_response(self):
        self.get_content(self.url)

    def scrape_jobs(self):
        """
        Scrape job data from connectgroup website.
        """
        job_cards = self.get_jobs_elements('css_', 'article.vacancie')

        self.job_titles = []
        self.job_countries = []
        self.job_urls = []

        for card in job_cards:
            title_el = card.select_one('.post_title')
            country_el = card.select_one('.usg_post_custom_field_1 .w-post-elm-value')
            url_el = card.select_one('.w-grid-item-anchor')

            if not title_el or not url_el:
                continue

            title = ' '.join(title_el.get_text(strip=True).split())
            country = ' '.join(country_el.get_text(strip=True).split()) if country_el else 'Romania'
            job_url = url_el.get('href', '')

            self.job_titles.append(title)
            self.job_countries.append(country)
            self.job_urls.append(job_url)

        self.format_data()

    def sent_to_future(self):
        self.send_to_viitor()

    def return_data(self):
        self.get_response()
        self.scrape_jobs()
        return self.formatted_data, self.company_name

    def format_data(self):
        """
        Iterate over all job details and send to the create jobs dictionary.
        """
        for job_title, job_country, job_url in zip(self.job_titles, self.job_countries, self.job_urls):
            self.create_jobs_dict(job_title, job_url, job_country.replace("Romania", "România"), "Oradea")

if __name__ == "__main__":
    connectgroup = connectgroupScraper()
    connectgroup.get_response()
    connectgroup.scrape_jobs()
    connectgroup.sent_to_future()
