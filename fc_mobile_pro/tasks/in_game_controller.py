import time
import random
import logging
from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass, field

# Use absolute imports for package modules
from fc_mobile_pro.vision.capture import BaseScreenCapture
from fc_mobile_pro.vision.engine import TemplateMatcher
from fc_mobile_pro.controllers.input import BaseInputController

logger = logging.getLogger(__name__)

@dataclass
class PlayerProfile:
    """Profil perilaku pemain untuk meniru gaya manusia."""
    aggression: float = 0.7  # Seberapa sering menyerang
    reaction_speed: float = 0.8  # Kecepatan reaksi (0-1)
    error_rate: float = 0.05  # Kemungkinan salah pencet (5%)
    fatigue_factor: float = 0.0  # Semakin lama main, semakin lambat/sering salah
    play_style: str = "balanced"  # balanced, offensive, defensive
    
    def get_reaction_delay(self) -> float:
        """Hitung delay reaksi berdasarkan profil + kelelahan."""
        base_delay = 0.1 + (random.random() * 0.3)  # 100ms - 400ms
        if self.reaction_speed < 0.5:
            base_delay += 0.2
        return base_delay * (1 + self.fatigue_factor)

    def should_make_mistake(self) -> bool:
        """Keputusan apakah akan melakukan kesalahan."""
        current_error_rate = self.error_rate + (self.fatigue_factor * 0.1)
        return random.random() < current_error_rate

@dataclass
class MatchContext:
    """Konteks pertandingan saat ini."""
    possession: bool = False
    ball_position: Optional[Tuple[int, int]] = None
    game_state: str = "playing"  # playing, goal, halftime, fulltime
    score_me: int = 0
    score_opponent: int = 0
    minute: int = 0
    stamina_low: bool = False

class InGameController:
    """
    Controller otomatisasi gameplay dalam pertandingan dengan simulasi perilaku manusia.
    Dirancang khusus untuk grinding turnamen vs AI dengan risiko minimal.
    """
    
    def __init__(
        self,
        input_controller: BaseInputController,
        vision_engine: Dict[str, Any],
        player_profile: PlayerProfile = None,
        config: Dict[str, Any] = None
    ):
        self.input = input_controller
        self.screen_capture = vision_engine.get("screen_capture")
        self.template_matcher = vision_engine.get("template_matcher")
        self.profile = player_profile or PlayerProfile()
        self.config = config or {}
        
        self.context = MatchContext()
        self.action_history = []
        self.match_start_time = time.time()
        
        # Statistik
        self.stats = {
            "actions_performed": 0,
            "mistakes_made": 0,
            "goals_scored": 0,
            "possession_time": 0,
            "average_reaction_time": 0.0
        }
        
        logger.info(f"InGameController initialized with profile: {self.profile.play_style}")
    
    def update(self, screen: Any) -> None:
        """Update state berdasarkan screen capture terbaru."""
        # Deteksi possession
        self._detect_possession(screen)
        
        # Deteksi posisi bola
        self.context.ball_position = self._detect_ball_position(screen)
        
        # Update waktu pertandingan
        self.context.minute = int((time.time() - self.match_start_time) / 60) % 90
        
        # Deteksi kelelahan (semakin lama main, semakin tinggi fatigue)
        hours_played = (time.time() - self.match_start_time) / 3600
        self.profile.fatigue_factor = min(hours_played * 0.1, 0.5)  # Max 50% fatigue
        
        # Ambil keputusan aksi
        self._decide_and_act()
    
    def _detect_possession(self, screen: Any) -> None:
        """Deteksi apakah kita sedang menguasai bola."""
        # Cari panah hijau di atas pemain (indikator possession)
        # Implementasi computer vision akan ditambahkan
        self.context.possession = random.random() > 0.4  # Placeholder
    
    def _detect_ball_position(self, screen: Any) -> Optional[Tuple[int, int]]:
        """Deteksi posisi bola di layar."""
        # Gunakan Hough Circle detection atau template matching
        # Return koordinat (x, y) bola
        return None  # Placeholder
    
    def _decide_and_act(self) -> None:
        """Putuskan dan lakukan aksi berdasarkan situasi."""
        if self.context.game_state != "playing":
            return
        
        # Simulasi delay reaksi manusia
        delay = self.profile.get_reaction_delay()
        time.sleep(delay)
        
        # Cek apakah harus membuat kesalahan (untuk tampak seperti manusia)
        if self.profile.should_make_mistake():
            self._perform_random_action()
            self.stats["mistakes_made"] += 1
            logger.debug("Made an intentional mistake to appear human")
            return
        
        # Logika utama berdasarkan situasi
        if self.context.possession:
            self._attacking_logic()
        else:
            self._defending_logic()
    
    def _attacking_logic(self) -> None:
        """Logika saat menyerang (memiliki bola)."""
        action_roll = random.random()
        
        if action_roll < self.profile.aggression * 0.3:
            # Shooting opportunity
            self.shoot()
        elif action_roll < self.profile.aggression * 0.6:
            # Through ball
            self.through_ball()
        elif action_roll < self.profile.aggression * 0.8:
            # Skill move
            self.skill_move()
        else:
            # Dribble/sprint
            self.sprint()
    
    def _defending_logic(self) -> None:
        """Logika saat bertahan (tidak memiliki bola)."""
        action_roll = random.random()
        
        if action_roll < 0.4:
            # Switch player
            self.switch_player()
        elif action_roll < 0.7:
            # Press/tackle
            if random.random() < 0.6:
                self.press()
            else:
                self.tackle()
        else:
            # Jockey/contain
            self.jockey()
    
    # === Actions ===
    
    def shoot(self, power: float = None) -> None:
        """Lakukan tembakan."""
        if power is None:
            power = random.uniform(0.6, 0.9)  # Power acak tapi terkontrol
        
        # Tap area shooting button
        self.input.tap_region("shoot", power=power)
        self._record_action("shoot", {"power": power})
        logger.debug(f"Shot with power {power:.2f}")
    
    def pass_ball(self, type: str = "short") -> None:
        """Lakukan passing."""
        if type == "short":
            self.input.tap_region("pass")
        elif type == "through":
            self.input.tap_region("through_ball")
        elif type == "cross":
            self.input.tap_region("cross")
        
        self._record_action(f"pass_{type}", {})
        logger.debug(f"Performed {type} pass")
    
    def through_ball(self) -> None:
        """Umpan terobosan."""
        self.pass_ball("through")
    
    def cross(self) -> None:
        """Umpan silang."""
        self.pass_ball("cross")
    
    def skill_move(self) -> None:
        """Lakukan skill move."""
        moves = ["step_over", "cruyff_turn", "ball_roll", "heel_to_heel"]
        move = random.choice(moves)
        
        # Swipe pattern untuk skill move
        if move == "step_over":
            self.input.swipe_pattern([(0.5, 0.5), (0.6, 0.4), (0.5, 0.5)])
        elif move == "cruyff_turn":
            self.input.swipe_pattern([(0.5, 0.5), (0.3, 0.6), (0.5, 0.5)])
        elif move == "ball_roll":
            self.input.swipe_pattern([(0.5, 0.5), (0.7, 0.5), (0.3, 0.5)])
        elif move == "heel_to_heel":
            self.input.double_tap_region("skill")
        
        self._record_action(f"skill_{move}", {})
        logger.debug(f"Performed {move}")
    
    def sprint(self) -> None:
        """Aktifkan sprint."""
        self.input.hold_button("sprint", duration=random.uniform(0.5, 2.0))
        self._record_action("sprint", {})
    
    def tackle(self) -> None:
        """Lakukan tackle."""
        self.input.tap_region("tackle")
        self._record_action("tackle", {})
        logger.debug("Performed tackle")
    
    def press(self) -> None:
        """Tekan opponent."""
        self.input.tap_region("press")
        self._record_action("press", {})
    
    def jockey(self) -> None:
        """Mode jockey/contain defensIF."""
        self.input.hold_button("jockey", duration=random.uniform(0.3, 1.0))
        self._record_action("jockey", {})
    
    def switch_player(self) -> None:
        """Ganti pemain yang dikontrol."""
        self.input.tap_region("switch_player")
        self._record_action("switch_player", {})
    
    def _perform_random_action(self) -> None:
        """Lakukan aksi acak untuk mensimulasikan kesalahan manusia."""
        actions = [
            ("pass_ball", {"type": "short"}),
            ("shoot", {"power": 0.3}),  # Shot lemah
            ("tackle", {}),
        ]
        action_func, kwargs = random.choice(actions)
        getattr(self, action_func)(**kwargs)
    
    def _record_action(self, action_type: str, params: Dict) -> None:
        """Catat aksi ke history."""
        self.action_history.append({
            "timestamp": time.time(),
            "action": action_type,
            "params": params
        })
        self.stats["actions_performed"] += 1
        
        # Batasi history size
        if len(self.action_history) > 1000:
            self.action_history = self.action_history[-500:]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Dapatkan statistik performa."""
        uptime = time.time() - self.match_start_time
        apm = self.stats["actions_performed"] / (uptime / 60) if uptime > 0 else 0
        
        return {
            **self.stats,
            "uptime_seconds": uptime,
            "actions_per_minute": apm,
            "current_minute": self.context.minute,
            "fatigue_level": self.profile.fatigue_factor
        }
