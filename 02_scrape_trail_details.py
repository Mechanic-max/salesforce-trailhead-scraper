import csv
import time

import chromedriver_binary  # noqa: F401
import pandas as pd
from scrapy.selector import Selector
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


class TrailheadDetailsScraper:
    """Scrapes trail metadata, modules/projects, and unit links from Trailhead pages."""

    def start(self):
        options = Options()
        options.add_experimental_option("detach", True)
        # options.add_argument("--headless")
        # options.add_argument("--no-sandbox")
        # options.add_argument("--disable-gpu")
        options.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36"
        )
        options.add_argument("start-maximized")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        options.add_argument("--disable-blink-features=AutomationControlled")
        self.driver = webdriver.Chrome(options=options)

    def target_url(self, url):
        self.driver.get(url)
        time.sleep(12)
        self.open_urls()

    def open_urls(self, input_csv="all_url_from_trail.csv"):
        with open(input_csv, "r", encoding="utf-8") as input_file:
            reader = csv.reader(input_file, delimiter=",")
            for row in reader:
                link = str(row[1])
                self.driver.get(link)
                time.sleep(5)
                html = self.driver.page_source
                resp = Selector(text=html)
                self.scrape(resp, link)

    def scrape(self, resp, url):
        total_module = 0
        total_project = 0
        item_type = ""

        trail_name = resp.xpath("normalize-space(//h1/text())").extract_first()
        trail_short_description = resp.xpath(
            "normalize-space(//h1/following-sibling::p/text())"
        ).extract_first()
        trail_points = resp.xpath(
            'normalize-space(//div[@class="tds-content-header slds-text-body_small '
            'tds-color_meteorite slds-is-relative tds-box-shadow_small"]'
            '//span[@class="tds-badge slds-badge slds-grid_vertical-align-center" '
            'and contains(text(),"points")]/text())'
        ).extract_first()
        trail_total_read_time = resp.xpath(
            'normalize-space(//div[@class="tds-content-header slds-text-body_small '
            'tds-color_meteorite slds-is-relative tds-box-shadow_small"]'
            '//div[@class="slds-grow-none slds-grid slds-grid_vertical-align-center '
            'slds-text-align_right"]//text())'
        ).extract_first()

        panels = resp.xpath(
            '//div[@class="tds-content-panel slds-text-body_small '
            'tds-color_meteorite slds-is-relative slds-wrap"]'
        )
        for panel in panels:
            type_label = panel.xpath(
                'normalize-space(.//div[@class="slds-m-top_x-small"]/div/text())'
            ).extract_first()
            if type_label == "Module":
                total_module = len(panels)
                item_type = "Module"
            else:
                total_project = len(panels)
                item_type = "Project"

            module_project_name = panel.xpath(
                'normalize-space(.//h2[@class="tds-text-size_6 slds-hyphenate '
                'tds-text_bold slds-m-bottom_xx-small"]//text())'
            ).extract_first()
            module_project_points = panel.xpath(
                'normalize-space(.//span[contains(text(),"points")]/text())'
            ).extract_first()
            module_project_read_time = panel.xpath(
                'normalize-space(.//div[@class="slds-grid tds-content-panel_body '
                'slds-border_bottom"]//div[@class="slds-grow-none slds-grid '
                'slds-grid_vertical-align-center slds-text-align_right"]/span/text())'
            ).extract_first()

            units = panel.xpath(
                './/div[@class="tds-content-panel__unit-incomplete '
                'tds-content-panel__unit slds-grid slds-border_bottom"]'
            )
            for unit in units:
                sub_heading = unit.xpath(
                    './/div[@class="slds-grow slds-m-vertical_small slds-m-right_large"]/a/text()'
                ).extract_first()
                sub_heading_url = unit.xpath(
                    './/div[@class="slds-grow slds-m-vertical_small slds-m-right_large"]/a/@href'
                ).extract_first()
                if sub_heading_url:
                    sub_heading_url = "https://trailhead.salesforce.com" + str(
                        sub_heading_url
                    )
                unit_time = unit.xpath(
                    './/div[@class="tds-color_meteorite"]/text()'
                ).extract_first()

                self.save(
                    trail_name,
                    trail_short_description,
                    trail_points,
                    trail_total_read_time,
                    total_project,
                    total_module,
                    item_type,
                    module_project_name,
                    module_project_points,
                    module_project_read_time,
                    sub_heading,
                    sub_heading_url,
                    unit_time,
                    url,
                )

    def save(
        self,
        trail_name,
        trail_short_description,
        trail_points,
        trail_total_read_time,
        total_project,
        total_module,
        item_type,
        module_project_name,
        module_project_points,
        module_project_read_time,
        module_project_sub_heading,
        module_project_sub_heading_url,
        module_project_time,
        url,
    ):
        print()
        print("Trail_Name", trail_name)
        print("Trail_short_Description", trail_short_description)
        print("Trail_Points", trail_points)
        print("Trail_Total_read_time", trail_total_read_time)
        print("total_project", total_project)
        print("total_module", total_module)
        print("type", item_type)
        print("module_project_name", module_project_name)
        print("module_project_points", module_project_points)
        print("module_project_read_time", module_project_read_time)
        print("module_project_sub_heading", module_project_sub_heading)
        print("module_project_sub_heading_url", module_project_sub_heading_url)
        print("module_project_time", module_project_time)
        print("url", url)
        print()

        data = {
            "Trail Name": [trail_name],
            "Trail short Description": [trail_short_description],
            "Trail Points": [trail_points],
            "Trail Total read time": [trail_total_read_time],
            "Total Project": [total_project],
            "Total Module": [total_module],
            "Type": [item_type],
            "Module/Project name": [module_project_name],
            "Module/Project points": [module_project_points],
            "Module/Project read_time": [module_project_read_time],
            "Module/Project sub_heading": [module_project_sub_heading],
            "Module/Project sub_heading_url": [module_project_sub_heading_url],
            "Module/Project time": [module_project_time],
            "Scraped Url": [url],
        }

        current_df = pd.DataFrame(data)
        output_excel = "trailhead_details_trails_data.xlsx"

        try:
            existing_df = pd.read_excel(output_excel)
            updated_df = pd.concat([existing_df, current_df], ignore_index=True)
        except FileNotFoundError:
            updated_df = current_df

        updated_df.to_excel(output_excel, index=False)


if __name__ == "__main__":
    scraper = TrailheadDetailsScraper()
    scraper.start()
    base_url = "https://trailhead.salesforce.com/"
    # scraper.target_url(base_url)
    scraper.open_urls()
