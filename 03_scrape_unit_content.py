import os
import re
import time

import chromedriver_binary  # noqa: F401
import pandas as pd
from scrapy.selector import Selector
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


class TrailheadUnitScraper:
    """Scrapes full unit text content and organizes output into Trail/Module folders."""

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
        time.sleep(60)

    def saving_creating(self, excel_file_path="trailhead_details_trails_data.xlsx"):
        df = pd.read_excel(excel_file_path)

        script_directory = os.path.dirname(os.path.abspath(__file__))
        project_folder_path = os.path.join(script_directory, "project")
        os.makedirs(project_folder_path, exist_ok=True)

        for index, row in df.iterrows():
            trail_name = re.sub(r'[<>:"/\\|?*]', "_", str(row["Trail Name"]))
            module_project_name = re.sub(
                r'[<>:"/\\|?*]', "_", str(row["Module/Project name"])
            )
            sub_heading = re.sub(
                r'[<>:"/\\|?*]', "_", str(row["Module/Project sub_heading"])
            )
            sub_heading_url = str(row["Module/Project sub_heading_url"])

            trail_folder_path = os.path.join(project_folder_path, trail_name)
            os.makedirs(trail_folder_path, exist_ok=True)

            module_project_folder_path = os.path.join(
                trail_folder_path, module_project_name
            )
            os.makedirs(module_project_folder_path, exist_ok=True)

            txt_file_path = os.path.join(
                module_project_folder_path, f"{sub_heading}.txt"
            )

            with open(txt_file_path, "w", encoding="utf-8") as file:
                self.driver.get(sub_heading_url)
                time.sleep(5)
                html = self.driver.page_source
                resp = Selector(text=html)
                all_text = resp.xpath('//div[@id="th-unit-content"]//text()').getall()
                file.write(f"Sub Heading URL: {sub_heading_url}\n")
                file.write("\n".join(all_text))

            df.at[index, "Scraped Text"] = "\n".join(all_text)

        df.to_excel(excel_file_path, index=False)
        print("Folders, files, and scraping text saved successfully.")


if __name__ == "__main__":
    scraper = TrailheadUnitScraper()
    scraper.start()
    base_url = "https://trailhead.salesforce.com/"
    scraper.target_url(base_url)
    scraper.saving_creating()
