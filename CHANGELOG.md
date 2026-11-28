# Changelog

All notable changes to `scrapier-linkedin-company-about` are recorded
here. This project follows [Semantic
Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-10-28

First release. Wraps the `linkedin-company-about` endpoint.

### Added

- `LinkedinCompanyAbout` and `AsyncLinkedinCompanyAbout`, with identical surfaces.
- `company_about` and `company_about_page`.
- `bulk()` and `job()` for the v1 background job form, with `Job`/`AsyncJob` handles that poll, wait and reattach by id.
- A typed error hierarchy under `ScrapierError`, including `InsufficientCreditsError` carrying `.balance` and `.required`, and `RateLimitError` carrying `.retry_after`. 429/503/5xx and transport failures retry with jittered backoff; 400/401/404 and a 402 about the balance do not.
- `scrapier-linkedin-company-about` command-line tool, JSON-only on stdout.
- `fetch()` as an escape hatch for parameters not yet wrapped.
- `py.typed`, so type checkers see the annotations.

### Renamed parameters

The wire name is kept in `_params.py` and nowhere else:

- `url` for the wire's `urls`.

### Notes on the API

Measured against the live endpoint and documented in the README rather
than smoothed over:

- **There are three headcount fields and they mean different things.**
``company_size`` is LinkedIn's band ("10,001+ employees"),
``number_employees`` is the figure the company states, and
``employees_on_linkedin`` is how many accounts actually list it as their
employer. The last is the only one that is observed rather than claimed,
and for a large company the three differ substantially.

- ``specialties`` is the company's own keyword list and is often the
most useful field for classifying what a business actually does -- more
so than ``category``, which is a fixed taxonomy.

- ``domain`` and ``website`` can disagree: one is parsed from the other,
and a company with a redirect or a regional site will show it.

[0.1.0]: https://github.com/devscraper-007/scrapier-linkedin-company-about/releases/tag/v0.1.0
