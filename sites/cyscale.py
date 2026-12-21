#
#
#
# cyscale > https://cyscale.com/careers/

from sites.website_scraper_bs4 import BS4Scraper


class CyscaleScraper(BS4Scraper):

    """
    A class for scraping job data from cyscale website.
    """
    url = 'https://cyscale.com/careers/'
    url_logo = 'https://www.c-scale.ro/images/logo.png'
    company_name = 'cyscale'

    def __init__(self):
        """
        Initialize the BS4Scraper class.
        """
        super().__init__(self.company_name, self.url_logo)

    def get_response(self):
        self.get_content(self.url)

    def scrape_jobs(self):
        """
        Scrape job data from cyscale website.
        """
        job_cards = self.get_jobs_elements('css_', 'section#open-positions a[href^="/careers/"]')

        self.job_titles = []
        self.job_urls = []
        self.job_cities = []
        self.job_remote = []

        for card in job_cards:
            title_el = card.select_one('strong')
            if not title_el:
                continue

            title = ' '.join(title_el.get_text(strip=True).split())
            job_url = 'https://cyscale.com' + card.get('href', '')

            location_el = card.select_one('span.w-2\\/12')
            location = ' '.join(location_el.get_text(strip=True).split()) if location_el else 'Romania'

            is_romania = 'romania' in location.lower()
            city = location.split(',')[0].strip() if ',' in location else location

            self.job_titles.append(title)
            self.job_urls.append(job_url)
            self.job_cities.append(city)
            self.job_remote.append('remote' if is_romania else 'on-site')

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
        for job_title, job_url, job_city, job_remote in zip(self.job_titles, self.job_urls, self.job_cities, self.job_remote):
            self.create_jobs_dict(job_title, job_url, "România", job_city, remote=job_remote)


if __name__ == "__main__":
    cyscale = CyscaleScraper()
    cyscale.get_response()
    cyscale.scrape_jobs()
    cyscale.sent_to_future()
