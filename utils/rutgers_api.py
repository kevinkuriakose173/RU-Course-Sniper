import requests
import random
from config import RUTGERS_API

def fetch_all_sections():
    resp = requests.get(RUTGERS_API)
    data = resp.json()
    sections = []
    for course in data:
        for section in course.get("sections", []):
            index = section["index"]
            
            open_status = section.get("openStatus", False)

            sections.append({
                "course": course["courseNumber"],
                "title": course["title"],
                "index": index,
                "openStatus": open_status
            })
    return sections
