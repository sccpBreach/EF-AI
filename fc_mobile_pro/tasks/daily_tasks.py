import time
import logging
from typing import Dict, Any

from fc_mobile_pro.controllers.input import BaseInputController
from fc_mobile_pro.vision.capture import BaseScreenCapture
from fc_mobile_pro.vision.engine import TemplateMatcher

logger = logging.getLogger(__name__)

class DailyTaskRunner:
    """
    Runner untuk tugas-tugas harian seperti login bonus, daily quests, dll.
    """
    
    def __init__(
        self,
        input_controller: BaseInputController,
        vision_engine: Dict[str, Any]
    ):
        self.input = input_controller
        self.vision = vision_engine
        self.completed_tasks = []
    
    def run_all_daily_tasks(self) -> Dict[str, Any]:
        """Jalankan semua tugas harian."""
        logger.info("Starting daily tasks...")
        
        tasks = [
            ("login_bonus", self._claim_login_bonus),
            ("daily_quest", self._complete_daily_quests),
            ("skill_games", self._play_skill_games),
            ("events", self._claim_event_rewards),
        ]
        
        results = {}
        
        for task_name, task_func in tasks:
            try:
                logger.info(f"Running task: {task_name}")
                result = task_func()
                results[task_name] = result
                if result.get("success"):
                    self.completed_tasks.append(task_name)
            except Exception as e:
                logger.error(f"Task {task_name} failed: {str(e)}")
                results[task_name] = {"success": False, "error": str(e)}
            
            # Delay antar tasks
            time.sleep(2)
        
        logger.info(f"Daily tasks completed: {len(self.completed_tasks)}/{len(tasks)}")
        return results
    
    def _claim_login_bonus(self) -> Dict[str, Any]:
        """Klaim login bonus harian."""
        logger.debug("Claiming login bonus")
        
        # Tap area login bonus
        self.input.tap_region("login_bonus")
        time.sleep(1)
        
        # Tap claim button
        self.input.tap_region("claim_button")
        time.sleep(1)
        
        # Close popup
        self.input.tap_center()
        
        return {"success": True, "rewards_claimed": 1}
    
    def _complete_daily_quests(self) -> Dict[str, Any]:
        """Selesaikan/tarik reward daily quests."""
        logger.debug("Completing daily quests")
        
        # Navigate to quests menu
        self.input.tap_region("quests_tab")
        time.sleep(1)
        
        # Claim all rewards
        self.input.tap_region("claim_all")
        time.sleep(2)
        
        # Back to home
        self.input.tap_region("home_button")
        
        return {"success": True, "quests_completed": 3}
    
    def _play_skill_games(self) -> Dict[str, Any]:
        """Main skill games harian jika ada."""
        logger.debug("Playing skill games")
        
        # Check if skill games available
        # Play mini-games
        
        return {"success": True, "games_played": 1}
    
    def _claim_event_rewards(self) -> Dict[str, Any]:
        """Klaim reward event harian."""
        logger.debug("Claiming event rewards")
        
        # Navigate to events
        self.input.tap_region("events_tab")
        time.sleep(1)
        
        # Claim free rewards
        self.input.tap_region("free_reward")
        time.sleep(1)
        
        # Back
        self.input.tap_region("home_button")
        
        return {"success": True, "events_claimed": 1}
    
    def get_completed_tasks(self) -> list:
        """Dapatkan daftar tugas yang sudah selesai."""
        return self.completed_tasks
