"""Scraping service for different source types."""

import asyncio
import json
from typing import Any, AsyncIterator
from uuid import UUID

import httpx
from bs4 import BeautifulSoup
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db_models import (
    Configuration,
    JobStatus,
    ScrapedContent,
    ScrapingJob,
    SourceType,
)


class ScraperService:
    """Service for scraping content from various sources."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def scrape_documentation(
        self, job_id: UUID, config: dict[str, Any]
    ) -> AsyncIterator[dict[str, Any]]:
        """Scrape documentation website."""
        base_url = config.get("base_url", "")
        max_pages = config.get("max_pages", 100)
        rate_limit = config.get("rate_limit", 0.5)
        selectors = config.get("selectors", {})
        url_patterns = config.get("url_patterns", {})

        if not base_url:
            yield {"type": "error", "message": "base_url is required"}
            return

        visited_urls = set()
        to_visit = [base_url]
        pages_scraped = 0

        # Update job status
        job = await self.session.get(ScrapingJob, job_id)
        if job:
            job.status = JobStatus.RUNNING
            job.total_pages = max_pages
            await self.session.commit()

        async with httpx.AsyncClient(timeout=30.0) as client:
            while to_visit and pages_scraped < max_pages:
                url = to_visit.pop(0)
                if url in visited_urls:
                    continue

                visited_urls.add(url)

                try:
                    # Fetch page
                    yield {
                        "type": "progress",
                        "message": f"Scraping {url}",
                        "progress": int((pages_scraped / max_pages) * 100),
                    }

                    response = await client.get(url)
                    response.raise_for_status()

                    # Parse content
                    soup = BeautifulSoup(response.text, "html.parser")

                    # Extract main content
                    main_selector = selectors.get("main_content", "article")
                    main_content = soup.select_one(main_selector)
                    if not main_content:
                        main_content = soup.find("body")

                    # Extract title
                    title_selector = selectors.get("title", "h1")
                    title_elem = soup.select_one(title_selector)
                    title = title_elem.get_text(strip=True) if title_elem else url

                    # Extract text content
                    content = main_content.get_text(separator="\n", strip=True) if main_content else ""

                    # Extract code blocks
                    code_blocks = []
                    code_selector = selectors.get("code_blocks", "pre code")
                    for code_elem in soup.select(code_selector):
                        code_blocks.append(code_elem.get_text(strip=True))

                    # Save to database
                    scraped_content = ScrapedContent(
                        job_id=job_id,
                        url=url,
                        title=title,
                        content=content,
                        metadata={
                            "code_blocks": code_blocks,
                            "word_count": len(content.split()),
                        },
                    )
                    self.session.add(scraped_content)
                    await self.session.commit()

                    pages_scraped += 1

                    # Find new links
                    include_patterns = url_patterns.get("include", [])
                    exclude_patterns = url_patterns.get("exclude", [])

                    for link in soup.find_all("a", href=True):
                        href = link["href"]
                        # Convert relative URLs to absolute
                        if href.startswith("/"):
                            href = base_url.rstrip("/") + href
                        elif not href.startswith("http"):
                            continue

                        # Check patterns
                        if include_patterns and not any(p in href for p in include_patterns):
                            continue
                        if exclude_patterns and any(p in href for p in exclude_patterns):
                            continue

                        if href not in visited_urls and href not in to_visit:
                            to_visit.append(href)

                    # Rate limiting
                    await asyncio.sleep(rate_limit)

                except Exception as e:
                    yield {
                        "type": "error",
                        "message": f"Error scraping {url}: {str(e)}",
                    }
                    continue

        # Update job completion
        if job:
            job.status = JobStatus.COMPLETED
            job.progress = 100
            await self.session.commit()

        yield {
            "type": "done",
            "status": "completed",
            "pages_scraped": pages_scraped,
        }

    async def scrape_github(
        self, job_id: UUID, config: dict[str, Any]
    ) -> AsyncIterator[dict[str, Any]]:
        """Scrape GitHub repository."""
        repo = config.get("github_repo", "")
        include_code = config.get("include_code", True)

        if not repo:
            yield {"type": "error", "message": "github_repo is required"}
            return

        # Update job status
        job = await self.session.get(ScrapingJob, job_id)
        if job:
            job.status = JobStatus.RUNNING
            await self.session.commit()

        try:
            yield {"type": "progress", "message": f"Fetching {repo}", "progress": 10}

            # Fetch README
            readme_url = f"https://raw.githubusercontent.com/{repo}/main/README.md"
            async with httpx.AsyncClient() as client:
                try:
                    response = await client.get(readme_url)
                    readme_content = response.text
                except:
                    readme_url = f"https://raw.githubusercontent.com/{repo}/master/README.md"
                    response = await client.get(readme_url)
                    readme_content = response.text

            # Save README
            scraped_content = ScrapedContent(
                job_id=job_id,
                url=readme_url,
                title=f"{repo} - README",
                content=readme_content,
                category="documentation",
            )
            self.session.add(scraped_content)
            await self.session.commit()

            yield {"type": "progress", "message": "README fetched", "progress": 50}

            # Fetch repository info via GitHub API
            api_url = f"https://api.github.com/repos/{repo}"
            async with httpx.AsyncClient() as client:
                response = await client.get(api_url)
                repo_info = response.json()

            # Save repo info
            repo_content = ScrapedContent(
                job_id=job_id,
                url=api_url,
                title=f"{repo} - Repository Info",
                content=json.dumps(repo_info, indent=2),
                category="metadata",
                metadata=repo_info,
            )
            self.session.add(repo_content)
            await self.session.commit()

            yield {"type": "progress", "message": "Repository info fetched", "progress": 100}

            # Update job completion
            if job:
                job.status = JobStatus.COMPLETED
                job.progress = 100
                await self.session.commit()

            yield {"type": "done", "status": "completed"}

        except Exception as e:
            if job:
                job.status = JobStatus.FAILED
                job.error_message = str(e)
                await self.session.commit()
            yield {"type": "error", "message": str(e)}

    async def scrape_pdf(
        self, job_id: UUID, config: dict[str, Any]
    ) -> AsyncIterator[dict[str, Any]]:
        """Scrape PDF file."""
        pdf_path = config.get("pdf_path", "")

        if not pdf_path:
            yield {"type": "error", "message": "pdf_path is required"}
            return

        # Update job status
        job = await self.session.get(ScrapingJob, job_id)
        if job:
            job.status = JobStatus.RUNNING
            await self.session.commit()

        try:
            yield {"type": "progress", "message": f"Processing {pdf_path}", "progress": 50}

            # Placeholder for PDF processing
            # In production, use PyMuPDF or similar
            content = f"PDF content from {pdf_path}\n(PDF processing not implemented in this demo)"

            # Save content
            scraped_content = ScrapedContent(
                job_id=job_id,
                url=f"file://{pdf_path}",
                title=pdf_path.split("/")[-1],
                content=content,
                category="document",
            )
            self.session.add(scraped_content)
            await self.session.commit()

            # Update job completion
            if job:
                job.status = JobStatus.COMPLETED
                job.progress = 100
                await self.session.commit()

            yield {"type": "done", "status": "completed"}

        except Exception as e:
            if job:
                job.status = JobStatus.FAILED
                job.error_message = str(e)
                await self.session.commit()
            yield {"type": "error", "message": str(e)}

    async def scrape_unified(
        self, job_id: UUID, config: dict[str, Any]
    ) -> AsyncIterator[dict[str, Any]]:
        """Scrape from multiple sources."""
        sources = config.get("sources", [])

        if not sources:
            yield {"type": "error", "message": "sources is required"}
            return

        total_sources = len(sources)
        completed_sources = 0

        for source in sources:
            source_type = source.get("type")
            yield {
                "type": "progress",
                "message": f"Processing {source_type} source",
                "progress": int((completed_sources / total_sources) * 100),
            }

            if source_type == "documentation":
                async for event in self.scrape_documentation(job_id, source):
                    if event["type"] != "done":
                        yield event
            elif source_type == "github":
                async for event in self.scrape_github(job_id, source):
                    if event["type"] != "done":
                        yield event
            elif source_type == "pdf":
                async for event in self.scrape_pdf(job_id, source):
                    if event["type"] != "done":
                        yield event

            completed_sources += 1

        yield {"type": "done", "status": "completed"}


async def execute_scraping_job(job_id: UUID) -> AsyncIterator[dict[str, Any]]:
    """Execute a scraping job."""
    from app.core.database import AsyncSessionLocal

    async with AsyncSessionLocal() as session:
        try:
            # Get job
            job = await session.get(ScrapingJob, job_id)
            if not job:
                yield {"type": "error", "message": "Job not found"}
                return

            # Get configuration
            if job.configuration_id:
                config_obj = await session.get(Configuration, job.configuration_id)
                config = config_obj.config_json if config_obj else {}
            else:
                config = {}

            # Create scraper service
            scraper = ScraperService(session)

            # Execute based on source type
            if job.source_type == SourceType.DOCUMENTATION:
                async for event in scraper.scrape_documentation(job_id, config):
                    yield event
            elif job.source_type == SourceType.GITHUB:
                async for event in scraper.scrape_github(job_id, config):
                    yield event
            elif job.source_type == SourceType.PDF:
                async for event in scraper.scrape_pdf(job_id, config):
                    yield event
            elif job.source_type == SourceType.UNIFIED:
                async for event in scraper.scrape_unified(job_id, config):
                    yield event

        except Exception as e:
            yield {"type": "error", "message": str(e)}
