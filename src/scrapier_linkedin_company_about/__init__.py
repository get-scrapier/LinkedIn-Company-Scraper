"""Official Python client for the Scrapier ``linkedin-company-about`` endpoint.

Scrape a LinkedIn company page: size, industry, website and headcount.

Reads a company's LinkedIn page -- the description, the industry, the
headcount band, the real employee count on LinkedIn, the website and the
specialties.

The firmographic record behind a company, which is most of what B2B
enrichment actually needs.

::

    from scrapier_linkedin_company_about import LinkedinCompanyAbout

    client = LinkedinCompanyAbout(api_key="sk_live_...")   # or $SCRAPIER_API_KEY

    company = client.company_about(
        "https://www.linkedin.com/company/google")
    print(company["company_size"])            # the band
    print(company["employees_on_linkedin"])   # the observed count
    print(company["specialties"])

For many inputs at once there is ``client.bulk(...)``, which submits a
background job instead of paging.

:class:`AsyncLinkedinCompanyAbout` is the same surface, awaited.

One package per endpoint: this one wraps ``linkedin-company-about`` and
nothing else. See the README for the other Scrapier endpoint packages.

Create a key at https://app.scrapier.io/dashboard/api-keys.
"""
from ._endpoints import ENDPOINT, ITEMS_KEY, SLUG, BULK_INPUT_KEY
from ._http import DEFAULT_BASE_URL, ENV_API_KEY, ENV_BASE_URL
from ._version import __version__
from .async_client import AsyncLinkedinCompanyAbout
from .client import LinkedinCompanyAbout
from .errors import (
    APIError,
    AuthenticationError,
    BadRequestError,
    ConfigurationError,
    InsufficientCreditsError,
    JobFailedError,
    NotFoundError,
    RateLimitError,
    ScrapeTimeoutError,
    ScrapierError,
    ServerError,
    ServiceUnavailableError,
    TransportError,
)
from .jobs import AsyncJob, Job
from .models import Page

__all__ = [
    "__version__",
    "LinkedinCompanyAbout",
    "AsyncLinkedinCompanyAbout",
    "Page",
    "Job",
    "AsyncJob",
    "ScrapierError",
    "ConfigurationError",
    "TransportError",
    "APIError",
    "BadRequestError",
    "AuthenticationError",
    "InsufficientCreditsError",
    "NotFoundError",
    "RateLimitError",
    "ServiceUnavailableError",
    "ScrapeTimeoutError",
    "ServerError",
    "JobFailedError",
    "DEFAULT_BASE_URL",
    "ENV_API_KEY",
    "ENV_BASE_URL",
    "ENDPOINT",
    "SLUG",
    "ITEMS_KEY",
    "BULK_INPUT_KEY",
]
