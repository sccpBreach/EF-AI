import time
import logging
from typing import Dict, Any, Optional

from fc_mobile_pro.tasks.in_game_controller import InGameController, PlayerProfile, MatchContext
from fc_mobile_pro.core.state import GameState
from fc_mobile_pro.vision.capture import BaseScreenCapture
from fc_mobile_pro.vision.engine import TemplateMatcher
from fc_mobile_pro.controllers.input import BaseInputController

logger = logging.getLogger(__name__)

class MatchTask:
    """
    Task untuk menjalankan pertandingan otomatis dari awal sampai akhir.
    Mendeteksi UI pertandingan, kick-off, goal celebration, dan full-time.
    """
    
    def __init__(
        self,
        input_controller: BaseInputController,
        vision_engine: Dict[str, Any],
        player_profile: PlayerProfile = None,
        match_config: Dict[str, Any] = None
    ):
        self.input = input_controller
        self.vision = vision_engine
        self.profile = player_profile or PlayerProfile()
        self.config = match_config or {}
        
        self.game_controller = InGameController(
            input_controller=input_controller,
            vision_engine=vision_engine,
            player_profile=self.profile,
            config=self.config.get("gameplay", {})
        )
        
        self.match_state = "not_started"  # not_started, kickoff, playing, halftime, fulltime
        self.matches_completed = 0
        self.current_match_duration = 0
    
    def run_match(self) -> Dict[str, Any]:
        """Jalankan satu pertandingan lengkap."""
        logger.info("Starting automated match...")
        match_start = time.time()
        
        try:
            # 1. Tunggu hingga masuk ke layar pertandingan
            self._wait_for_match_screen()
            
            # 2. Handle kick-off
            self._handle_kickoff()
            
            # 3. Mainkan pertandingan
            self._play_match()
            
            # 4. Handle full-time
            self._handle_fulltime()
            
            self.matches_completed += 1
            self.current_match_duration = time.time() - match_start
            
            result = {
                "status": "completed",
                "duration": self.current_match_duration,
                "statistics": self.game_controller.get_statistics()
            }
            
            logger.info(f"Match completed in {self.current_match_duration:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Match failed: {str(e)}")
            return {
                "status": "failed",
                "error": str(e),
                "duration": time.time() - match_start
            }
    
    def _wait_for_match_screen(self, timeout: int = 60) -> None:
        """Tunggu hingga layar pertandingan muncul."""
        logger.debug("Waiting for match screen...")
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            screen = self.vision["screen_capture"].capture()
            
            # Deteksi elemen UI pertandingan (misal: stamina bar, score display)
            if self._is_in_match(screen):
                self.match_state = "playing"
                logger.info("Match screen detected")
                return
            
            time.sleep(1)
        
        raise TimeoutError("Match screen not found within timeout")
    
    def _is_in_match(self, screen: Any) -> bool:
        """Cek apakah sedang dalam pertandingan."""
        # Deteksi UI elements khas pertandingan
        # Return True jika ditemukan
        return True  # Placeholder
    
    def _handle_kickoff(self) -> None:
        """Handle situasi kick-off."""
        logger.debug("Handling kick-off")
        
        # Tap untuk mulai kick-off
        self.input.tap_center()
        time.sleep(0.5)
        
        self.match_state = "kickoff"
    
    def _play_match(self) -> None:
        """Loop utama gameplay pertandingan."""
        logger.info("Playing match...")
        
        frame_count = 0
        last_fps_check = time.time()
        
        while self.match_state == "kickoff" or self.match_state == "playing":
            # Capture screen
            screen = self.vision["screen_capture"].capture()
            
            # Update controller
            self.game_controller.update(screen)
            
            # Cek event khusus (goal, foul, dll)
            event = self._detect_match_event(screen)
            if event:
                self._handle_event(event)
            
            # Monitoring FPS
            frame_count += 1
            if time.time() - last_fps_check >= 5:
                fps = frame_count / 5
                logger.debug(f"Processing at {fps:.1f} FPS")
                frame_count = 0
                last_fps_check = time.time()
            
            # Small delay untuk stabilitas
            time.sleep(0.016)  # ~60 FPS cap
    
    def _detect_match_event(self, screen: Any) -> Optional[str]:
        """Deteksi event khusus dalam pertandingan."""
        # Deteksi goal celebration, foul, offside, dll
        # Return event type atau None
        return None  # Placeholder
    
    def _handle_event(self, event: str) -> None:
        """Handle event pertandingan."""
        logger.info(f"Handling event: {event}")
        
        if event == "goal":
            # Tap untuk skip celebration
            time.sleep(2)
            self.input.tap_center()
        elif event == "halftime":
            self.match_state = "halftime"
            # Handle halftime menu
            self._handle_halftime()
        elif event == "fulltime":
            self.match_state = "fulltime"
    
    def _handle_halftime(self) -> None:
        """Handle menu halftime."""
        logger.debug("Halftime - continuing to second half")
        time.sleep(1)
        self.input.tap_center()
        self.match_state = "playing"
    
    def _handle_fulltime(self) -> None:
        """Handle layar akhir pertandingan."""
        logger.debug("Handling full-time screen")
        
        # Tunggu hasil pertandingan
        time.sleep(3)
        
        # Tap untuk lanjut
        self.input.tap_center()
        time.sleep(1)
        
        # Tap untuk close summary
        self.input.tap_center()
        
        logger.info("Match session completed")
