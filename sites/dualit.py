#
#
#
# dualit > https://dualitsoft.com/careers/

import ast
import re

import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse

from sites.website_scraper_bs4 import BS4Scraper

class dualitScraper(BS4Scraper):
    
    """
    A class for scraping job data from dualit website.
    """
    url = 'https://dualitsoft.com/careers/'
    url_logo = 'https://raw.githubusercontent.com/peviitor-ro/firme-peviitor/main/assets/dualit.jpg'
    company_name = 'dualit'
    
    def __init__(self):
        """
        Initialize the BS4Scraper class.
        """
        super().__init__(self.company_name, self.url_logo)
        
    def get_response(self):
        self._set_headers()
        self.session = requests.Session()
        self.session.headers.update(self.DEFAULT_HEADERS)
        response = self.session.get(self.url, verify=False, timeout=600)
        if "One moment, please..." in response.text:
            self.solve_challenge(response.text)
            response = self.session.get(self.url, verify=False, timeout=600)
        self.soup = BeautifulSoup(response.content, 'lxml')

    def solve_challenge(self, html):
        path = re.search(r"J='([^']+)'", html).group(1)
        ts = re.search(r"'ts','([^']+)'", html).group(1)
        pdata = re.search(r"r='([^']+)'", html).group(1)
        first = self.evaluate_js_expression(re.search(r'F=\+(\(.*?\)),X=', html).group(1))
        second = self.evaluate_js_expression(re.search(r'L=\+(\(.*?\)),e=', html).group(1))
        parsed_url = urlparse(self.url)
        self.session.get(
            f"{parsed_url.scheme}://{parsed_url.netloc}{path}",
            params={
                'wsidchk': first + second,
                'pdata': pdata,
                'ts': ts,
                'cttl': '0',
            },
            verify=False,
            timeout=600,
        )

    def evaluate_js_expression(self, expression):
        expression = re.sub(r'\+!\+\[\]', '1', expression)
        expression = (expression
            .replace('+![]', '0')
            .replace('!![]', 'True')
            .replace('!+[]', 'True')
            .replace('![]', 'False')
            .replace('[]', '""'))
        tree = ast.parse(expression, mode='eval')

        def js_string(value):
            if value is True:
                return 'true'
            if value is False:
                return 'false'
            return str(value)

        def js_number(value):
            if value is True:
                return 1
            if value is False:
                return 0
            if isinstance(value, str):
                return int(value) if value else 0
            return value

        def evaluate(node):
            if isinstance(node, ast.Constant):
                return node.value
            if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.UAdd):
                return js_number(evaluate(node.operand))
            if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
                left = evaluate(node.left)
                right = evaluate(node.right)
                if isinstance(left, str) or isinstance(right, str):
                    return js_string(left) + js_string(right)
                return js_number(left) + js_number(right)
            raise ValueError("Unsupported challenge expression")

        return js_number(evaluate(tree.body))

    def scrape_jobs(self):
        """
        Scrape job data from dualit website.
        """

        job_elements = self.get_jobs_elements('class_', "fusion-column-anchor")
        
        self.job_urls = self.get_jobs_details_href(job_elements)
        self.job_titles = [job_title.replace("https://dualitsoft.com/careers/", "").replace("-", " ").replace("/", "").replace("ui ux", "ui/ux").title() for job_title in self.job_urls]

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
        for job_title, job_url in zip(self.job_titles, self.job_urls):
            self.create_jobs_dict(job_title.replace("Java Developer 2", "Java Developer"), job_url, "România", "Cluj-Napoca", "remote")

if __name__ == "__main__":
    dualit = dualitScraper()
    dualit.get_response()
    dualit.scrape_jobs()
    dualit.sent_to_future()
    
    

