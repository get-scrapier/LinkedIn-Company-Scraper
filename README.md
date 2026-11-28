[![LinkedIn Company Scraper API by Scrapier](assets/banner.svg)](https://scrapier.io?utm_source=github&utm_medium=referral&utm_content=linkedin-company-scraper)

# LinkedIn Company Scraper for Python

Scrape a LinkedIn company page to JSON: description, industry, headcount, website and specialties. Built on the [Scrapier API](https://scrapier.io?utm_source=github&utm_medium=referral&utm_content=linkedin-company-scraper):
one HTTPS request, no headless browser to run, no parser to maintain.

[![tests](https://github.com/get-scrapier/LinkedIn-Company-Scraper/actions/workflows/test.yml/badge.svg)](https://github.com/get-scrapier/LinkedIn-Company-Scraper/actions/workflows/test.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](pyproject.toml)
[![Get a free API key](https://img.shields.io/badge/Get_a_free_API_key-F4511E)](https://app.scrapier.io/dashboard/api-keys?utm_source=github&utm_medium=referral&utm_content=linkedin-company-scraper)

[Quickstart](#quickstart) · [Fields](#what-it-does) · [CLI](#command-line) · [FAQ](#faq)

## Quickstart

1. Get an API key from the [Scrapier dashboard](https://app.scrapier.io/dashboard/api-keys?utm_source=github&utm_medium=referral&utm_content=linkedin-company-scraper). No credit card needed to start.
2. Install:

   ```bash
   pip install git+https://github.com/get-scrapier/LinkedIn-Company-Scraper
   ```

3. Run:

```python
from scrapier_linkedin_company_about import LinkedinCompanyAbout

client = LinkedinCompanyAbout(api_key="sk_live_...")   # or set SCRAPIER_API_KEY

company = client.company_about(
    "https://www.linkedin.com/company/google")
print(company["company_size"])            # the band
print(company["employees_on_linkedin"])   # the observed count
print(company["specialties"])
```

The same code is in [`examples/quickstart.py`](examples/quickstart.py).

## Use cases

- **B2B lead enrichment**
- **Account scoring**
- **Market mapping**
- **CRM data refresh**

## What it does

Reads a company's LinkedIn page -- the description, the industry, the
headcount band, the real employee count on LinkedIn, the website and the
specialties.

The firmographic record behind a company, which is most of what B2B
enrichment actually needs.

Wraps the Scrapier `linkedin-company-about` endpoint.

## Calling it

```python
record = client.company_about(url)   # a plain dict
page = client.company_about_page(url)
page.item           # the same record
page.data           # the whole envelope
```

One request, one record. An input the API has no record for comes back
as an empty dict rather than raising.

## Fields you actually get back

Observed on live responses, not copied from a schema.

| Field | Notes |
|---|---|
| `company_name`, `tagline`, `description` | who they say they are |
| `domain`, `website` | where they live |
| `company_size`, `number_employees`, `employees_on_linkedin` | **three different headcount figures** -- see the quirks |
| `followers` | the page's audience |
| `category`, `company_type`, `entity_type` | how LinkedIn classifies them |
| `specialties` | their own keyword list |
| `founded`, `location` | when and where |
| `logo`, `linkedin_url` | branding and the page |
| `input_url` | echoes your input |

## Quirks worth knowing

**There are three headcount fields and they mean different things.**
``company_size`` is LinkedIn's band ("10,001+ employees"),
``number_employees`` is the figure the company states, and
``employees_on_linkedin`` is how many accounts actually list it as their
employer. The last is the only one that is observed rather than claimed,
and for a large company the three differ substantially.

``specialties`` is the company's own keyword list and is often the most
useful field for classifying what a business actually does -- more so
than ``category``, which is a fixed taxonomy.

``domain`` and ``website`` can disagree: one is parsed from the other,
and a company with a redirect or a regional site will show it.

## Async

`AsyncLinkedinCompanyAbout` exposes every method `LinkedinCompanyAbout`
does, with identical arguments.

```python
import asyncio
from scrapier_linkedin_company_about import AsyncLinkedinCompanyAbout

async def main():
    async with AsyncLinkedinCompanyAbout() as client:
        rows = await client.company_about(url)

asyncio.run(main())
```

## Bulk jobs

For hundreds of inputs, submit one background job instead of paging:

```python
job = client.bulk([...], max_items=1000)   # up to 10,000 per input
print(job.job_id, job.status)

rows = job.wait(timeout=1800, poll_interval=5)
```

Reattach from another process with `client.job(job_id)`, then read
`job.data`.

Submits are deduplicated server-side on the request parameters, so an
identical submit returns the job the first one created — including when
that job **failed**. Vary a parameter to force a fresh attempt.

## Errors

Everything derives from `ScrapierError`, so one `except` can catch the
lot while you still get to be specific when it matters.

```python
from scrapier_linkedin_company_about import InsufficientCreditsError, RateLimitError, ScrapierError

try:
    rows = client.company_about(url)
except InsufficientCreditsError as exc:
    print(f"out of credits: {exc.balance} left, {exc.required} needed")
except RateLimitError as exc:
    print(f"slow down for {exc.retry_after}s")
except ScrapierError as exc:
    print(f"something else: {exc}")
```

| Exception | When |
|---|---|
| `ConfigurationError` | no API key, or a reserved parameter was passed |
| `TransportError` | the request never got a response |
| `BadRequestError` | 400 — bad input |
| `AuthenticationError` | 401 — bad or missing key |
| `InsufficientCreditsError` | 402 with a balance — carries `.balance` and `.required` |
| `NotFoundError` | 404 |
| `RateLimitError` | 429 — carries `.retry_after` |
| `ScrapeTimeoutError` | 504 — the scrape itself ran out of time |
| `ServiceUnavailableError` | 503 |
| `ServerError` | 5xx |
| `JobFailedError` | a bulk job finished in `failed` — carries `.errors` |
| `APIError` | the base for anything with a status code |

429, 503, 5xx and transport failures are retried automatically with
jittered backoff that honours `Retry-After`. 400, 401, 404 and a 402
about your balance are not — retrying those only wastes time.

## Command line

```bash
export SCRAPIER_API_KEY=sk_live_...

scrapier-linkedin-company-about <url>
```

JSON on stdout and nothing else, so it pipes. Global flags (`--api-key`,
`--base-url`, `--timeout`, `--jsonl`, `--indent`) work anywhere on the
line. Exit codes: `0` success, `2` usage or configuration, `3` API
error.

## Client reference

```python
LinkedinCompanyAbout(
    api_key=None,        # falls back to $SCRAPIER_API_KEY
    base_url=None,       # falls back to $SCRAPIER_BASE_URL, then the default
    timeout=120.0,
    max_retries=3,       # for 429/503/5xx and transport failures
    http_client=None,    # bring your own httpx.Client
)
```

The key is sent in the `X-API-Key` header only — never in a URL or a
request body, so it will not end up in a proxy log.

Every call also accepts `method="GET"` if you would rather the
parameters went in the query string, `use_proxy=True` to route the
scrape through Scrapier's proxy pool, and `raw_data=True` to get the
upstream payloads instead of parsed rows.

Python 3.9+. The only dependency is `httpx`. Ships `py.typed`.

## FAQ

### Is this LinkedIn Company Scraper free?
The client code is MIT-licensed. It needs a Scrapier API key, and requests are
billed in credits; failed requests are not billed. See
[pricing](https://scrapier.io/pricing?utm_source=github&utm_medium=referral&utm_content=linkedin-company-scraper). You can start without a credit card.

### Do I need proxies or a headless browser?
No. The scrape runs on Scrapier's servers and returns JSON.

### How do I scrape in bulk?
Use [bulk jobs](#bulk-jobs): submit many inputs as one background job, then `job.wait()`.

### Can an AI agent use this?
Yes. See [`AGENTS.md`](AGENTS.md), or connect the
[Scrapier MCP server](https://docs.scrapier.io/ai/mcp/?utm_source=github&utm_medium=referral&utm_content=linkedin-company-scraper).

## More from Scrapier

180+ endpoints across 35+ platforms: [browse them all](https://github.com/get-scrapier).

## Support

[Open an issue](https://github.com/get-scrapier/LinkedIn-Company-Scraper/issues) or read the [docs](https://docs.scrapier.io/?utm_source=github&utm_medium=referral&utm_content=linkedin-company-scraper).

## License

MIT. See [LICENSE](LICENSE).
