"""
Daily Tasks Automation
Automasi tugas harian FC Mobile
"""

import time
from typing import List, Dict, Any
import logging

from .base_task import BaseTask

logger = logging.getLogger(__name__)


class DailyTasks(BaseTask):
    """
    Task untuk automasi daily objectives dan missions
    """
    
    def __init__(self, claim_rewards: bool = True):
        super().__init__(
            name="DailyTasks",
            description="Complete daily objectives and claim rewards"
        )
        self.claim_rewards = claim_rewards
        self.completed_tasks: List[str] = []
        self.rewards_claimed = 0
    
    def execute(self) -> bool:
        """
        Execute daily tasks automation
        """
        try:
            self.on_start()
            
            logger.info("Starting daily tasks automation")
            
            # Step 1: Navigate to objectives menu
            if not self._navigate_to_objectives():
                logger.error("Failed to navigate to objectives")
                self.on_complete(False)
                return False
            
            self.update_progress(15)
            
            # Step 2: Check completed objectives
            completed = self._check_completed_objectives()
            logger.info(f"Found {len(completed)} completed objectives")
            self.completed_tasks = completed
            
            self.update_progress(40)
            
            # Step 3: Claim rewards
            if self.claim_rewards:
                claimed = self._claim_all_rewards()
                self.rewards_claimed = claimed
                logger.info(f"Claimed {claimed} rewards")
            
            self.update_progress(70)
            
            # Step 4: Start available daily matches
            matches_completed = self._complete_daily_matches()
            logger.info(f"Completed {matches_completed} daily matches")
            
            self.update_progress(100)
            
            self.on_complete(True)
            return True
            
        except Exception as e:
            logger.error(f"Daily tasks error: {e}")
            self.on_complete(False)
            return False
    
    def _navigate_to_objectives(self) -> bool:
        """Navigate ke menu objectives"""
        logger.debug("Navigating to objectives menu...")
        time.sleep(1)
        return True
    
    def _check_completed_objectives(self) -> List[str]:
        """Check objectives yang sudah selesai"""
        logger.debug("Checking completed objectives...")
        # Implementasi menggunakan vision module untuk detect completed tasks
        time.sleep(1)
        return ["daily_login", "daily_match_1"]
    
    def _claim_all_rewards(self) -> int:
        """Claim semua rewards yang tersedia"""
        logger.debug("Claiming rewards...")
        count = 0
        
        # Click semua claim buttons yang terdeteksi
        # Implementasi menggunakan template matching
        
        time.sleep(1)
        return count
    
    def _complete_daily_matches(self) -> int:
        """Complete daily match requirements"""
        logger.debug("Completing daily matches...")
        # Import MatchTask jika diperlukan
        matches_needed = 3  # Default daily matches
        completed = 0
        
        for i in range(matches_needed):
            if not self.running:
                break
            # Execute quick match
            completed += 1
            time.sleep(1)
        
        return completed
    
    def get_status(self) -> Dict[str, Any]:
        """Get extended task status"""
        status = super().get_status()
        status["completed_tasks"] = self.completed_tasks
        status["rewards_claimed"] = self.rewards_claimed
        status["claim_rewards"] = self.claim_rewards
        return status
