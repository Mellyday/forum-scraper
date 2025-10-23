from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field, HttpUrl, PositiveInt, validator


def _default_pages() -> List[int]:
    return [1]


class ScrapeRequest(BaseModel):
    thread_url: HttpUrl = Field(
        ..., description="Base URL of the thread (page 1 or canonical thread URL)"
    )
    pages: List[PositiveInt] = Field(
        default_factory=_default_pages,
        description="One-based page numbers to scrape",
    )
    op_username: Optional[str] = Field(
        default=None,
        description=(
            "Optional explicit username for the original poster. If omitted and "
            "only_op_posts is true, the first post on the first requested page "
            "determines the OP."
        ),
    )
    only_op_posts: bool = Field(
        default=False,
        description="Restrict results to posts authored by the OP",
    )
    download_images: bool = Field(
        default=True,
        description="Download resolved images instead of just linking to them",
    )
    max_title_length: int = Field(
        default=80,
        ge=16,
        le=160,
        description="Maximum characters for the sanitized thread title",
    )

    @validator("pages")
    def _dedupe_and_sort_pages(cls, value: List[int]) -> List[int]:
        if not value:
            raise ValueError("At least one page must be provided")
        unique = sorted(set(value))
        return unique


class ImageResult(BaseModel):
    id: str
    source_url: str
    final_url: Optional[str]
    filename: Optional[str]
    status: str
    error: Optional[str] = None


class PostResult(BaseModel):
    author: str
    posted_at: Optional[str]
    permalink: Optional[str]
    markdown: str
    images: List[ImageResult]


class PageResult(BaseModel):
    page_number: int
    markdown: str
    posts: List[PostResult]


class AssetBundle(BaseModel):
    filename: str
    content_type: str
    base64_data: str


class ScrapeResponse(BaseModel):
    title: str
    combined_markdown: str
    pages: List[PageResult]
    asset_bundle: Optional[AssetBundle]
    detected_op: Optional[str]
    warnings: List[str] = Field(default_factory=list)
