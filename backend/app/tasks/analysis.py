"""
CodeLens - Background Analysis Task
ARQ worker task for asynchronous repository analysis.
"""

import shutil
from pathlib import Path
from uuid import UUID

from app.core.database import AsyncSessionLocal
from app.core.exceptions import RepositoryAnalysisError
from app.models.repository import RepositoryStatus
from app.repositories.repository import RepositoryRepository
from app.repo_engine.indexer import RepositoryIndexer


async def analyze_repository(ctx: dict, repo_id: str) -> dict:
    """ARQ background task: analyze a repository and persist results.

    This function is designed to be enqueued by ARQ:
        await redis.enqueue_job("analyze_repository", str(repo_id))

    Args:
        ctx: ARQ context dict (contains redis, etc.).
        repo_id: String UUID of the repository to analyze.

    Returns:
        Dict with analysis results or error info.
    """
    repo_uuid = UUID(repo_id)
    result = {"repo_id": repo_id, "success": False, "error": None}

    async with AsyncSessionLocal() as session:
        repo_repo = RepositoryRepository(session)

        try:
            # Fetch repository
            repo = await repo_repo.get_by_id_admin(repo_uuid)
            if repo is None:
                result["error"] = f"Repository {repo_id} not found"
                return result

            if not repo.local_path:
                result["error"] = "Repository has no local path"
                await repo_repo.update_status(
                    repo_uuid,
                    RepositoryStatus.FAILED,
                    "No local files to analyze.",
                )
                await session.commit()
                return result

            # Update status to analyzing
            await repo_repo.update_status(
                repo_uuid,
                RepositoryStatus.ANALYZING,
                "Running Repository Intelligence Pipeline...",
            )
            await session.commit()

            # Run the pipeline
            indexer = RepositoryIndexer(repo.local_path)
            analysis_result = indexer.index()

            # Persist results
            await repo_repo.update_analysis_results(
                repo_uuid,
                language_stats=analysis_result.get("language_stats"),
                architecture_map=analysis_result.get("architecture_map"),
                symbol_index=analysis_result.get("symbol_index"),
            )

            # Mark as completed
            summary = analysis_result.get("summary", {})
            primary_lang = summary.get("primary_language", "Unknown")
            await repo_repo.update_status(
                repo_uuid,
                RepositoryStatus.COMPLETED,
                f"Analysis complete. Primary language: {primary_lang}.",
            )
            await session.commit()

            result["success"] = True
            result["summary"] = summary

        except Exception as exc:
            # Mark as failed
            error_msg = f"Analysis failed: {str(exc)}"
            await repo_repo.update_status(
                repo_uuid,
                RepositoryStatus.FAILED,
                error_msg,
            )
            await session.commit()
            result["error"] = error_msg

            # Optional: clean up local files on catastrophic failure
            # repo = await repo_repo.get_by_id_admin(repo_uuid)
            # if repo and repo.local_path:
            #     shutil.rmtree(repo.local_path, ignore_errors=True)

    return result


# ---------------------------------------------------------------------------
# ARQ Worker Configuration
# ---------------------------------------------------------------------------
# This class is used by the ARQ worker process to register tasks.
# Run worker with: arq app.tasks.analysis.WorkerSettings
# ---------------------------------------------------------------------------
class WorkerSettings:
    """ARQ worker settings for background job processing."""

    functions = [analyze_repository]
    redis_settings = None  # Set at runtime from config
    max_jobs = 10
    job_timeout = 300  # 5 minutes per analysis job
    max_tries = 2
    retry_delay = 10  # seconds between retries
