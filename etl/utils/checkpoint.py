"""
Checkpoint manager for incremental ETL
Tracks the last successful extraction point
"""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Optional
from loguru import logger


class CheckpointManager:
    """Manages ETL checkpoints for incremental processing"""
    
    def __init__(self, checkpoint_dir: Optional[str] = None):
        self.checkpoint_dir = Path(
            checkpoint_dir or os.getenv("ETL_CHECKPOINT_DIR", "./checkpoints")
        )
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
    
    def get_last_checkpoint(self, table_name: str) -> Optional[datetime]:
        """
        Get the last successful checkpoint for a table
        
        Args:
            table_name: Name of the source table
            
        Returns:
            Datetime of last checkpoint, or None if no checkpoint exists
        """
        checkpoint_file = self.checkpoint_dir / f"{table_name}.json"
        
        if not checkpoint_file.exists():
            logger.info(f"No checkpoint found for {table_name}")
            return None
        
        try:
            with open(checkpoint_file, 'r') as f:
                data = json.load(f)
            
            timestamp_str = data.get("last_checkpoint")
            if timestamp_str:
                return datetime.fromisoformat(timestamp_str)
            
        except Exception as e:
            logger.error(f"Failed to read checkpoint for {table_name}: {e}")
            return None
        
        return None
    
    def save_checkpoint(self, table_name: str, checkpoint_time: datetime):
        """
        Save a checkpoint for a table
        
        Args:
            table_name: Name of the source table
            checkpoint_time: Timestamp to save as checkpoint
        """
        checkpoint_file = self.checkpoint_dir / f"{table_name}.json"
        
        data = {
            "table_name": table_name,
            "last_checkpoint": checkpoint_time.isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        try:
            with open(checkpoint_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"Saved checkpoint for {table_name}: {checkpoint_time}")
            
        except Exception as e:
            logger.error(f"Failed to save checkpoint for {table_name}: {e}")
            raise
    
    def clear_checkpoint(self, table_name: str):
        """Clear checkpoint for a table"""
        checkpoint_file = self.checkpoint_dir / f"{table_name}.json"
        
        if checkpoint_file.exists():
            checkpoint_file.unlink()
            logger.info(f"Cleared checkpoint for {table_name}")
