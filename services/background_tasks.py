import asyncio
import logging
from pathlib import Path
from services.document_processor import document_processor

logger = logging.getLogger(__name__)


class BackgroundTaskManager:
    """Manages background processing tasks"""
    
    def __init__(self):
        self.tasks = set()
    
    def create_task(self, coro):
        """Create and track a background task"""
        task = asyncio.create_task(coro)
        self.tasks.add(task)
        task.add_done_callback(self.tasks.discard)
        return task
    
    async def shutdown(self):
        """Wait for all tasks to complete"""
        if self.tasks:
            logger.info(f"Waiting for {len(self.tasks)} background tasks to complete")
            await asyncio.gather(*self.tasks, return_exceptions=True)
    
    def schedule_document_processing(
        self, 
        file_path: Path, 
        doc_id: str, 
        metadata: dict,
        update_callback
    ):
        """Schedule document processing in the background"""
        logger.info(f"Scheduling background processing for {doc_id}")
        self.create_task(
            document_processor.process_document(
                file_path, 
                doc_id, 
                metadata,
                update_callback
            )
        )


task_manager = BackgroundTaskManager()