import csv
import requests


class TrailheadTrailFetcher:
    """Fetches public Salesforce Trailhead trails via the Trailhead GraphQL API."""

    API_URL = "https://mobile.api.trailhead.com/graphql"

    def __init__(self, output_csv="learning_data.csv"):
        self.output_csv = output_csv
        self.headers = {
            "Connection": "keep-alive",
            "Origin": "https://trailhead.salesforce.com",
            "Referer": "https://trailhead.salesforce.com/",
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "cross-site",
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/119.0.0.0 Safari/537.36"
            ),
            "accept": "*/*",
            "accept-language": "en",
            "content-type": "application/json",
            "sec-ch-ua": '"Google Chrome";v="119", "Chromium";v="119", "Not?A_Brand";v="24"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
        }

        self.json_data = {
            "operationName": "LxIndexPage",
            "variables": {
                "query": "",
                "sort": {
                    "type": "NEWEST",
                    "direction": "DESC",
                },
                "filter": {
                    "dynamic": [],
                    "type": {
                        "eq": ["TRAIL"],
                    },
                },
                "after": None,  # Pagination cursor
            },
            "query": (
                "query LxIndexPage($query: String!, $first: Int = 10, $before: String, "
                "$after: String, $sort: SearchSort, $filter: SearchFilterInput, "
                "$searchAnalyticsPayload: String) {\n"
                "  indexPageSearch(\n"
                "    criteria: {text: $query, sort: $sort}\n"
                "    filter: $filter\n"
                "    first: $first\n"
                "    before: $before\n"
                "    after: $after\n"
                "    searchAnalyticsPayload: $searchAnalyticsPayload\n"
                "  ) {\n"
                "    searchAnalyticsPayload\n"
                "    totalCount\n"
                "    __typename\n"
                "    edges {\n"
                "      __typename\n"
                "      cursor\n"
                "      node {\n"
                "        clickAnalyticsPayload\n"
                "        learning {\n"
                "          ...Learning\n"
                "          __typename\n"
                "        }\n"
                "        __typename\n"
                "      }\n"
                "    }\n"
                "    pageInfo {\n"
                "      hasPreviousPage\n"
                "      hasNextPage\n"
                "      startCursor\n"
                "      endCursor\n"
                "      __typename\n"
                "    }\n"
                "  }\n"
                "}\n\n"
                "fragment Learning on LearningSummary {\n"
                "  id\n"
                "  type\n"
                "  name\n"
                "  label\n"
                "  creatorName\n"
                "  favorite\n"
                "  description\n"
                "  url\n"
                "  color\n"
                "  iconUrl\n"
                "  pointTotal\n"
                "  minuteTotal\n"
                "  progress {\n"
                "    ...Progress\n"
                "    __typename\n"
                "  }\n"
                "  __typename\n"
                "}\n\n"
                "fragment Progress on UserProgress {\n"
                "  __typename\n"
                "  completedPercent\n"
                "  completedDate\n"
                "  earnedPoints\n"
                "  state\n"
                "}"
            ),
        }

    def extract_and_save_to_csv(self, data):
        extracted_data = [
            (item["node"]["learning"]["name"], item["node"]["learning"]["url"])
            for item in data["data"]["indexPageSearch"]["edges"]
        ]

        with open(self.output_csv, "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            for row in extracted_data:
                writer.writerow(row)

    def target(self, end_cursor=None):
        if end_cursor:
            self.json_data["variables"]["after"] = end_cursor

        try:
            response = requests.post(
                self.API_URL, headers=self.headers, json=self.json_data
            )
            response.raise_for_status()
            content = response.json()

            print(content)
            self.extract_and_save_to_csv(content)

            page_info = content["data"]["indexPageSearch"]["pageInfo"]
            if page_info["hasNextPage"]:
                next_end_cursor = page_info["endCursor"]
                self.target(next_end_cursor)
        except requests.RequestException as e:
            print(f"Request failed: {e}")


if __name__ == "__main__":
    scraper = TrailheadTrailFetcher()
    with open(scraper.output_csv, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Title", "URL"])
    scraper.target()
