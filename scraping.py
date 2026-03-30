import requests
import pandas as pd
import pdb
import time
from datetime import datetime, timezone, timedelta

def format_time_ago(published_at):
    if not published_at:
        return ""
    utc_time = datetime.strptime(published_at, "%Y-%m-%dT%H:%M:%SZ")
    utc_time = utc_time.replace(tzinfo=timezone.utc)
    ist = timezone(timedelta(hours=5, minutes=30))
    ist_time = utc_time.astimezone(ist)
    now = datetime.now(ist)
    diff = now - ist_time
    seconds = int(diff.total_seconds())

    if seconds < 60:
        return f"{seconds} mins ago"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes} mins ago"
    elif seconds < 86400:
        hours = seconds // 3600
        return f"{hours} hours ago"
    elif seconds < 2592000:
        days = seconds // 86400
        return "1 day ago" if days == 1 else f"{days} days ago"
    else:
        months = seconds // 2592000
        return "1 month ago" if months == 1 else f"{months} months ago"
def get_response(page=0, query="Business", country_code="US"):
    headers = {
        'Accept': '*/*',
        'Accept-Language': 'en-IN,en-GB;q=0.9,en-US;q=0.8,en;q=0.7',
        'Connection': 'keep-alive',
        'Origin': 'https://www.welcometothejungle.com',
        'Referer': 'https://www.welcometothejungle.com/',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'cross-site',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36',
        'content-type': 'application/x-www-form-urlencoded',
        'sec-ch-ua': '"Chromium";v="146", "Not-A.Brand";v="24", "Google Chrome";v="146"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'x-algolia-api-key': '4bd8f6215d0cc52b26430765769e65a0',
        'x-algolia-application-id': 'CSEKHVMS53',
    }

    payload = {
        "requests": [
            {
                "indexName": "wttj_jobs_production_en",
                "params": (
                    f"hitsPerPage=30&"
                    f"page={page}&"
                    f"query={query}&"
                    f"filters=(offices.country_code:{country_code})"
                ),
            }
        ]
    }

    url = "https://csekhvms53-dsn.algolia.net/1/indexes/*/queries"

    for _ in range(5):
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=10)
            if response.status_code == 200:
                return response.json()["results"][0]
        except:
            pass

    return {"hits": [], "nbHits": 0}


first_page = get_response(page=0)
# pdb.set_trace()
total_jobs = first_page["nbHits"]
hits_per_page = 30

all_jobs = []

for page in range(0, total_jobs // hits_per_page + 1):
    data = get_response(page=page)

    for job in data.get("hits", []):
        office = job.get("offices", [{}])[0]
        org = job.get("organization", {})
        profession = job.get("new_profession", {})
        published_at = job.get("published_at", "")
            

        job_data = {
            "Job_Title": job.get("name"),
            "Company_Title": org.get("name"),
            "Company_Slogan": org.get("summary"),
            "Job_Type": job.get("contract_type"),
            "Location": f"{office.get('city')}, {office.get('country')}",
            "Work_Location": job.get("remote"),
            "Industry": profession.get("category_name"),
            "Employes_Count": org.get("nb_employees"),
            "Published_at_date": job.get("published_at_date"),
            "Posted_Ago": format_time_ago(published_at),

            "Job_Link": f"https://www.welcometothejungle.com/en/companies/{org.get('slug')}/jobs/{job.get('slug')}"
        }

        all_jobs.append(job_data)


print(f"Total jobs collected: {len(all_jobs)}")

df = pd.DataFrame(all_jobs)
df = df[["Job_Title","Company_Title","Company_Slogan","Job_Type","Location","Work_Location","Industry","Employes_Count","Published_at_date","Posted_Ago","Job_Link"]]
df.to_csv("wttj_jobs_final_test.csv", index=False)


total_jobs = len(df)
jobs_ny = df["Location"].str.contains("New York", case=False, na=False).sum()
companies_gt_200 = (df["Employes_Count"] > 200).sum()
companies_lt_200 = (df["Employes_Count"] < 200).sum()
permanent_jobs = df["Job_Type"].str.contains("permanent", case=False, na=False).sum()
internship_jobs = df["Job_Type"].str.contains("intern", case=False, na=False).sum()
print("Total jobs:", total_jobs)
print("Jobs in New York:", jobs_ny)
print("Companies above 200 employees:", companies_gt_200)
print("Companies below 200 employees:", companies_lt_200)
print("Permanent ontract jobs:", permanent_jobs)
print("Internship jobs:", internship_jobs)