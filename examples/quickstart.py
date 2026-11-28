"""LinkedIn Company Scraper: quickstart.

    export SCRAPIER_API_KEY=sk_live_...
    python examples/quickstart.py
"""
from scrapier_linkedin_company_about import LinkedinCompanyAbout

client = LinkedinCompanyAbout()  # reads SCRAPIER_API_KEY

company = client.company_about(
    "https://www.linkedin.com/company/google")
print(company["company_size"])            # the band
print(company["employees_on_linkedin"])   # the observed count
print(company["specialties"])
