"""
Small binding for Recorded Future Sandbox (Triage) API

See also tria.ge documentation: https://tria.ge/docs/
"""

from typing import IO

import httpx2


def http_url(value: str) -> str:
    """Ensure that provided value looks like a HTTP URL (https://sth),
    and strip a trailing slash. The goal is to avoid confusion between
    "url.com", "http://url.com", "http://url.com/", etc.
    """
    if not value.startswith("http"):
        raise ValueError("URL should start with http[s]://")
    return value.rstrip("/")


async def submit_to_triage(
    api_key: str, base_url: str, file_name: str, file_fd: IO[bytes]
) -> str:
    async with httpx2.AsyncClient() as client:
        response = await client.post(
            f"{base_url}/samples",
            headers={"Authorization": "Bearer " + api_key},
            files={
                "file": (file_name, file_fd, "application/octet-stream"),
            },
        )
        response.raise_for_status()
        return response.json()["id"]


async def get_status(api_key: str, base_url: str, sample_id: str) -> str:
    async with httpx2.AsyncClient() as client:
        response = await client.get(
            f"{base_url}/samples/{sample_id}/summary",
            headers={"Authorization": "Bearer " + api_key},
        )
        response.raise_for_status()
        return response.json()["status"]


async def get_overview(api_key: str, base_url: str, sample_id: str):
    async with httpx2.AsyncClient() as client:
        response = await client.get(
            f"{base_url}/samples/{sample_id}/overview.json",
            headers={"Authorization": "Bearer " + api_key},
        )
        response.raise_for_status()
        data = response.json()
        return {
            "analysis": data["analysis"],
            "extracted": data.get("extracted", []),
            "targets": data.get("targets", []),
            "task_ids": [v["name"] for v in data["tasks"].values()],
        }
