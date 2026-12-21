import asyncio
from typing import cast

from karton.core.asyncio import Karton, RemoteResource, Task

from .__version__ import __version__
from .triage_api import get_overview, get_status, http_url, submit_to_triage


class KartonTriage(Karton):
    """
    Submits samples to Recorded Future Sandbox (Triage)
    """

    identity = "karton.triage"
    filters = [{"type": "triage"}, {"type": "triage-submission"}]
    egress_filters = [
        {"type": "triage-submission"},
        {"type": "sample", "stage": "analyzed"},
    ]
    concurrency_limit = 4
    version = __version__

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.api_key = self.config.get("triage", "api_key")
        if not self.api_key:
            raise RuntimeError("Triage config section is missing the api_key parameter")
        self.base_url = http_url(
            self.config.get("triage", "base_url", "https://tria.ge/api/v0")
        )

    async def process(self, task: Task) -> None:
        sample = cast(RemoteResource, task.get_resource("sample"))
        if task.headers["type"] == "triage":
            # Download the resource to a temporary file and schedule analysis.
            async with sample.download_temporary_file() as sample_file:
                submission_id = await submit_to_triage(
                    api_key=self.api_key,
                    base_url=self.base_url,
                    file_name=sample.name,
                    file_fd=sample_file,
                )
            self.log.info(
                f"Successfully submitted sample for analysis. "
                f"Submission id: {submission_id}"
            )
            task = Task(
                headers={
                    "type": "triage-submission",
                },
                payload={
                    "sample": sample,
                    "submission_id": submission_id,
                },
            )
            await self.send_task(task)
            return
        elif task.headers["type"] == "triage-submission":
            submission_id = task.payload["submission_id"]
            self.log.info(f"Got submission id: {submission_id} for tracking.")
            submission_status = None

            # Wait for submission to finished.
            for try_no in range(240):
                submission_status = await get_status(
                    self.api_key, self.base_url, submission_id
                )
                self.log.info(
                    f"Checking {submission_id} submission status: {submission_status}"
                )
                if submission_status == "reported":
                    break
                await asyncio.sleep(15)
            else:
                raise RuntimeError(
                    f"Timeout: submission status is still '{submission_status}'"
                )

            overview = await get_overview(self.api_key, self.base_url, submission_id)
            results = {
                "karton_id": task.root_uid,
                "submission_id": submission_id,
                **overview,
            }
            self.log.info("Analysis done, reporting results")
            task = Task(
                headers={
                    "type": "sample",
                    "stage": "analyzed",
                },
                payload={
                    "sample": sample,
                    "attributes": {
                        "triage": [results],
                    },
                },
            )
            await self.send_task(task)
            return
        else:
            raise RuntimeError(f"Unexpected task type: {task.headers['type']}")
