"""Asynchronous client for ``linkedin-company-about``.

A mirror of :mod:`scrapier_linkedin_company_about.client`: same method
names, same arguments, same return shapes, awaited. The two send
byte-identical payloads because both build them through
:mod:`scrapier_linkedin_company_about._params`, and a test asserts the
two surfaces stay in step.
"""
from __future__ import annotations

import asyncio
from typing import Any, Dict, Optional, Sequence, Union

import httpx

from . import _endpoints as ep
from . import _http
from . import _params as p
from .jobs import AsyncJob
from .models import Page

__all__ = ["AsyncLinkedinCompanyAbout"]


class AsyncLinkedinCompanyAbout:
    """LinkedIn Company About from the Scrapier API.

    Scrape a LinkedIn company page: size, industry, website and headcount.

    Reads a company's LinkedIn page -- the description, the industry, the
    headcount band, the real employee count on LinkedIn, the website and
    the specialties.

    The firmographic record behind a company, which is most of what B2B
    enrichment actually needs.

    Every call is authenticated with your Scrapier API key, sent in the
    ``X-API-Key`` header. The key is read from the ``api_key`` argument
    or, failing that, the ``SCRAPIER_API_KEY`` environment variable.

    ::

        async with AsyncLinkedinCompanyAbout() as client:
            company = await client.company_about(
                "https://www.linkedin.com/company/google")
            print(company["company_size"])            # the band
            print(company["employees_on_linkedin"])   # the observed count
            print(company["specialties"])

    Worth knowing before you parse the output:

    * **There are three headcount fields and they mean different things.**
      ``company_size`` is LinkedIn's band ("10,001+ employees"),
      ``number_employees`` is the figure the company states, and
      ``employees_on_linkedin`` is how many accounts actually list it as their
      employer. The last is the only one that is observed rather than claimed,
      and for a large company the three differ substantially.

    * ``specialties`` is the company's own keyword list and is often the most
      useful field for classifying what a business actually does -- more so
      than ``category``, which is a fixed taxonomy.

    * ``domain`` and ``website`` can disagree: one is parsed from the other,
      and a company with a redirect or a regional site will show it.

    Args:
        api_key: Your Scrapier key. Defaults to ``$SCRAPIER_API_KEY``.
        base_url: API root. Defaults to ``$SCRAPIER_BASE_URL`` or
            ``https://proxy.scrapier.io``.
        timeout: Per-request read timeout in seconds. The server allows
            itself 60s for this endpoint.
        max_retries: Retries for 429/503/5xx and transport failures, with
            jittered backoff that honours ``Retry-After``.
        http_client: An ``httpx.AsyncClient`` to reuse.
            When given, the caller owns closing it; otherwise this client
            manages its own.

    Raises:
        ConfigurationError: No API key was found.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: float = 120.0,
        max_retries: int = 3,
        http_client: Optional[httpx.AsyncClient] = None,
    ) -> None:
        self._config = _http.Config.build(api_key, base_url, timeout, max_retries)
        self._owns_client = http_client is None
        self._client = http_client or httpx.AsyncClient(
            timeout=self._config.http_timeout()
        )

    # ── lifecycle ─────────────────────────────────────────────────────────
    @property
    def base_url(self) -> str:
        return self._config.base_url

    async def aclose(self) -> None:
        """Close the underlying connection pool, if this client owns it."""
        if self._owns_client:
            await self._client.aclose()

    async def __aenter__(self) -> "AsyncLinkedinCompanyAbout":
        return self

    async def __aexit__(self, *exc_info: Any) -> None:
        await self.aclose()

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"<AsyncLinkedinCompanyAbout base_url={self._config.base_url!r}>"

    # ── transport ─────────────────────────────────────────────────────────
    async def _send(self, endpoint: str, request: Dict[str, Any]) -> Dict[str, Any]:
        """Send one request, retrying what is worth retrying."""
        headers = dict(self._config.headers())
        headers.update(request.pop("headers", None) or {})
        attempt = 0
        while True:
            response: Optional[httpx.Response] = None
            try:
                response = await self._client.request(
                    headers=headers, timeout=self._config.http_timeout(), **request
                )
            except httpx.HTTPError as exc:
                if not _http.should_retry(None, attempt, self._config.max_retries):
                    raise _http.wrap_transport_error(exc, endpoint) from exc
            else:
                if not _http.should_retry(response, attempt, self._config.max_retries):
                    return _http.raise_for_response(response, endpoint)
            await asyncio.sleep(_http.backoff_delay(attempt, response))
            attempt += 1

    # ── account ───────────────────────────────────────────────────────────
    async def account(self) -> Dict[str, Any]:
        """Who your Scrapier key belongs to, and what it has left. Free."""
        return await self._send("me", _http.account_request(self._config))

    async def credits(self) -> Optional[int]:
        """Credit balance on this key, or ``None`` if the API did not report one."""
        return ((await self.account()).get("credits") or {}).get("balance")

    # ── generic access ────────────────────────────────────────────────────
    async def fetch(
        self,
        params: Optional[Dict[str, Any]] = None,
        *,
        method: str = "POST",
    ) -> Page:
        """Call the endpoint with a raw payload and return one :class:`Page`."""
        body = await self._send(
            ep.SLUG, _http.v2_request(self._config, ep.SLUG, params or {}, method)
        )
        return _http.to_page(body, ep.SLUG, ep.ITEMS_KEY)

    async def _page(
        self, params: Dict[str, Any], method: str, items_key: Optional[str] = None
    ) -> Page:
        body = await self._send(
            ep.SLUG, _http.v2_request(self._config, ep.SLUG, params, method)
        )
        return _http.to_page(body, ep.SLUG, items_key or ep.ITEMS_KEY)

    # ── bulk jobs ─────────────────────────────────────────────────────────
    async def _poll(self, job_id: str) -> Dict[str, Any]:
        return await self._send(
            f"jobs/{job_id}", _http.job_request(self._config, job_id)
        )

    async def job(self, job_id: str) -> AsyncJob:
        """Re-attach to a job submitted earlier, by id, and poll it once."""
        handle = AsyncJob({"job": {"job_id": job_id}}, self._poll)
        return await handle.refresh()

    async def company_about_page(
        self,
        url: Any,
        *,
        use_proxy: Optional[bool] = None,
        raw_data: Optional[bool] = None,
        method: str = "POST",
    ) -> Page:
        """One record from ``linkedin-company-about`` - 1 row, envelope included.

        Most callers want the plain record instead - see
        :meth:`company_about`.

        Args:
            url: A LinkedIn company URL (``linkedin.com/company/...``).
        """
        p.require(url, None, "company_about_page")
        return await self._page(
            p.build(url, use_proxy, raw_data),
            method,
        )

    async def company_about(
        self,
        url: Any,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Scrape a LinkedIn company page: size, industry, website and headcount.

        One request, one record. Returns an empty dict when the API
        reports no record rather than raising.
        """
        page = await self.company_about_page(url, **kwargs)
        return page.item or {}

    async def bulk(
        self,
        urls: Union[Any, Sequence[Any]],
        *,
        max_items: Optional[int] = None,
        use_proxy: Optional[bool] = None,
        idempotency_key: Optional[str] = None,
    ) -> AsyncJob:
        """Submit many inputs as one background job.

        Where :meth:`company_about` runs one scrape inside the HTTP
        request, this queues the work and hands back a
        :class:`~scrapier_linkedin_company_about.jobs.AsyncJob` to poll
        - the right shape for hundreds of inputs.

        ::

            job = await client.bulk([...], max_items=1000)
            rows = await job.wait(timeout=1800)

        Args:
            urls: One input or a sequence of them.
            max_items: Rows per input, up to 10,000.
            idempotency_key: Sent as an ``Idempotency-Key`` header for
                first-party callers that honour it. Measured against
                ``proxy.scrapier.io`` it makes no difference, because
                dedupe there is already keyed on the parameters.

        Submits are deduplicated server-side on the request's own
        parameters, so an identical request returns the job the first
        one created - **including when that job failed**. Vary a
        parameter to force a fresh attempt.
        """
        body = await self._send(
            ep.SLUG,
            _http.v1_request(
                self._config,
                ep.SLUG,
                p.bulk_build(
                    urls,
                    max_items,
                    use_proxy,
                ),
                idempotency_key,
            ),
        )
        return AsyncJob(body, self._poll)
