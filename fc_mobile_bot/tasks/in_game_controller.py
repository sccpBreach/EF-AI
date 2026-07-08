"""
In-Game Match Controller
Kontrol automasi gameplay saat pertandingan berlangsung
Mendeteksi situasi game dan melakukan aksi otomatis
"""

import cv2
import numpy as np
import time
import random
import logging
from typing import Dict, Optional, Tuple, List
from enum import Enum

logger = logging.getLogger(__name__)


class GameSituation(Enum):
    """Situasi-situasi dalam pertandingan"""
    POSSESSION = "possession"  # Menguasai bola
    DEFENDING = "defending"  # Bertahan
    CORNER_KICK = "corner_kick"
    FREE_KICK = "free_kick"
    THROW_IN = "throw_in"
    GOAL_KICK = "goal_kick"
    PENALTY = "penalty"
    KICKOFF = "kickoff"
    CUTSCENE = "cutscene"  # Cutscene/replay
    MENU = "menu"  # Menu pause/timeout


class PlayerPosition(Enum):
    """Posisi pemain yang sedang dikontrol"""
    ATTACKER = "attacker"
    MIDFIELDER = "midfielder"
    DEFENDER = "defender"
    GOALKEEPER = "goalkeeper"


class InGameController:
    """
    Controller untuk automasi gameplay saat match berlangsung
    Mendeteksi situasi dan melakukan aksi yang sesuai
    """
    
    def __init__(self, input_controller, vision_engine, config: Dict = None):
        """
        Args:
            input_controller: Instance dari InputController
            vision_engine: Instance dari VisionEngine
            config: Konfigurasi gameplay
        """
        self.input = input_controller
        self.vision = vision_engine
        self.config = config or self._default_config()
        
        self.current_situation = GameSituation.POSSESSION
        self.player_position = PlayerPosition.MIDFIELDER
        self.last_action_time = 0
        self.action_cooldown = 0.3  # detik
        self.match_active = False
        
        # Statistik
        self.actions_performed = {
            "pass": 0,
            "shoot": 0,
            "tackle": 0,
            "sprint": 0,
            "skill_move": 0,
            "through_ball": 0,
            "cross": 0,
            "clearance": 0
        }
        
        logger.info("InGameController initialized")
    
    def _default_config(self) -> Dict:
        """Konfigurasi default gameplay"""
        return {
            "aggression": 0.7,  # 0.0 - 1.0, seberapa agresif
            "pass_frequency": 0.6,  # Kemungkinan passing
            "shoot_when_chance": 0.8,  # Threshold untuk shoot
            "use_skill_moves": True,
            "auto_sprint": True,
            "defensive_pressure": 0.5,
            "reaction_delay_min": 0.1,
            "reaction_delay_max": 0.4,
        }
    
    def start_match(self):
        """Mulai monitoring match"""
        self.match_active = True
        self.actions_performed = {k: 0 for k in self.actions_performed}
        logger.info("Match monitoring started")
    
    def stop_match(self):
        """Berhenti monitoring match"""
        self.match_active = False
        logger.info("Match monitoring stopped")
    
    def update(self, screen: np.ndarray) -> bool:
        """
        Update loop utama - dipanggil setiap frame
        Args:
            screen: Screenshot current frame
        Returns:
            True jika aksi dilakukan, False jika tidak
        """
        if not self.match_active:
            return False
        
        # Deteksi situasi current
        situation = self._detect_situation(screen)
        
        if situation == GameSituation.CUTSCENE or situation == GameSituation.MENU:
            # Jangan lakukan apa-apa saat cutscene/menu
            return False
        
        self.current_situation = situation
        
        # Cek cooldown
        current_time = time.time()
        if current_time - self.last_action_time < self.action_cooldown:
            return False
        
        # Lakukan aksi berdasarkan situasi
        action_performed = False
        
        if situation == GameSituation.POSSESSION:
            action_performed = self._handle_possession(screen)
        elif situation == GameSituation.DEFENDING:
            action_performed = self._handle_defending(screen)
        elif situation in [GameSituation.CORNER_KICK, GameSituation.FREE_KICK]:
            action_performed = self._handle_set_piece(screen, situation)
        
        if action_performed:
            self.last_action_time = current_time
        
        return action_performed
    
    def _detect_situation(self, screen: np.ndarray) -> GameSituation:
        """
        Deteksi situasi pertandingan dari screen
        """
        # Deteksi possession indicator (panah di atas kepala pemain)
        has_possession = self._detect_possession_indicator(screen)
        
        # Deteksi bola
        ball_detected = self._detect_ball(screen)
        
        # Deteksi UI elements (corner kick icon, dll)
        ui_elements = self._detect_ui_elements(screen)
        
        # Deteksi cutscene (replay, goal celebration)
        is_cutscene = self._detect_cutscene(screen)
        
        if is_cutscene:
            return GameSituation.CUTSCENE
        
        if ui_elements.get("corner_kick"):
            return GameSituation.CORNER_KICK
        elif ui_elements.get("free_kick"):
            return GameSituation.FREE_KICK
        elif ui_elements.get("penalty"):
            return GameSituation.PENALTY
        
        if has_possession:
            return GameSituation.POSSESSION
        elif ball_detected:
            return GameSituation.DEFENDING
        
        return GameSituation.POSSESSION  # Default
    
    def _detect_possession_indicator(self, screen: np.ndarray) -> bool:
        """
        Deteksi indikator possession (panah/triangle di atas pemain)
        """
        # Cari warna spesifik dari possession indicator
        # Biasanya berwarna hijau/kuning terang
        hsv = cv2.cvtColor(screen, cv2.COLOR_BGR2HSV)
        
        # Range warna hijau-kuning untuk possession
        lower_green = np.array([40, 100, 100])
        upper_green = np.array([70, 255, 255])
        mask = cv2.inRange(hsv, lower_green, upper_green)
        
        # Deteksi bentuk triangle/arrow
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if 500 < area < 5000:  # Size filter
                # Approximate contour ke polygon
                epsilon = 0.04 * cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, epsilon, True)
                
                # Triangle punya 3 vertices
                if len(approx) == 3:
                    return True
        
        return False
    
    def _detect_ball(self, screen: np.ndarray) -> bool:
        """
        Deteksi bola di screen
        """
        # Bola biasanya putih dengan pattern hitam
        gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
        
        # Threshold untuk warna terang (bola)
        _, mask = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
        
        # Deteksi circles
        circles = cv2.HoughCircles(
            mask, 
            cv2.HOUGH_GRADIENT, 
            dp=1, 
            minDist=20,
            param1=50, 
            param2=15,
            minRadius=5, 
            maxRadius=30
        )
        
        if circles is not None:
            return True
        
        return False
    
    def _detect_ui_elements(self, screen: np.ndarray) -> Dict[str, bool]:
        """
        Deteksi UI elements khusus (corner, free kick, dll)
        """
        elements = {
            "corner_kick": False,
            "free_kick": False,
            "penalty": False,
            "throw_in": False,
            "goal_kick": False
        }
        
        # Gunakan template matching jika templates tersedia
        if hasattr(self.vision, 'template_matcher') and self.vision.template_matcher is not None:
            matcher = self.vision.template_matcher
            
            # Cek corner kick icon
            if matcher.match(screen, "corner_kick_icon"):
                elements["corner_kick"] = True
            
            # Cek free kick icon
            if matcher.match(screen, "free_kick_icon"):
                elements["free_kick"] = True
        
        # Alternatif: OCR untuk deteksi text
        if hasattr(self.vision, 'ocr_handler') and self.vision.ocr_handler is not None:
            text_regions = self.vision.ocr_handler.extract_text(screen)
            text_combined = " ".join([r[0].lower() for r in text_regions])
            
            if "corner" in text_combined:
                elements["corner_kick"] = True
            elif "free kick" in text_combined:
                elements["free_kick"] = True
            elif "penalty" in text_combined:
                elements["penalty"] = True
        
        return elements
    
    def _detect_cutscene(self, screen: np.ndarray) -> bool:
        """
        Deteksi apakah sedang cutscene/replay
        """
        # Deteksi blur effect (biasanya ada saat replay)
        gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
        variance = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Jika variance rendah, mungkin blur/cutscene
        if variance < 50:
            return True
        
        # Deteksi overlay text besar (GOAL!, dll)
        if hasattr(self.vision, 'ocr_handler') and self.vision.ocr_handler is not None:
            text_regions = self.vision.ocr_handler.extract_text(screen)
            for text, _, confidence in text_regions:
                if confidence > 0.8 and len(text) < 10:
                    if text.upper() in ["GOAL!", "WHA!", "FULL TIME", "HALF TIME"]:
                        return True
        
        return False
    
    def _handle_possession(self, screen: np.ndarray) -> bool:
        """
        Handle saat menguasai bola
        """
        # Analisa posisi: attack/midfield/defense
        position = self._analyze_field_position(screen)
        self.player_position = position
        
        # Decision making
        action = self._decide_attack_action(screen, position)
        
        if action == "shoot":
            return self._perform_shot(screen)
        elif action == "pass":
            return self._perform_pass(screen)
        elif action == "through_ball":
            return self._perform_through_ball(screen)
        elif action == "cross":
            return self._perform_cross(screen)
        elif action == "skill_move":
            return self._perform_skill_move(screen)
        elif action == "sprint":
            return self._perform_sprint()
        
        return False
    
    def _handle_defending(self, screen: np.ndarray) -> bool:
        """
        Handle saat bertahan (tidak menguasai bola)
        """
        # Deteksi ancaman
        threat_level = self._assess_defensive_threat(screen)
        
        if threat_level > 0.8:
            # Situasi berbahaya - tackle
            return self._perform_tackle(screen)
        elif threat_level > 0.5:
            # Pressing
            return self._perform_press()
        else:
            # Jockey/positioning
            return self._perform_jockey()
    
    def _analyze_field_position(self, screen: np.ndarray) -> PlayerPosition:
        """
        Analisa posisi pemain di lapangan
        """
        # Deteksi garis lapangan untuk orientasi
        # Berdasarkan posisi relatif, tentukan attacker/midfielder/defender
        
        # Simplifikasi: gunakan warna/pattern lapangan
        # Area dekat gawang lawan = attacker
        # Area tengah = midfielder
        # Area dekat gawang sendiri = defender
        
        # Untuk sekarang, random untuk simulasi
        positions = [PlayerPosition.ATTACKER, PlayerPosition.MIDFIELDER, PlayerPosition.DEFENDER]
        return random.choice(positions)
    
    def _decide_attack_action(self, screen: np.ndarray, position: PlayerPosition) -> str:
        """
        Decide aksi attack berdasarkan situasi
        """
        # Hitung peluang shoot
        shoot_chance = self._calculate_shoot_chance(screen, position)
        
        # Decision tree
        if shoot_chance > self.config["shoot_when_chance"]:
            return "shoot"
        
        # Check untuk through ball opportunity
        if self._has_through_ball_opportunity(screen):
            return "through_ball"
        
        # Check untuk cross (jika di sayap)
        if self._is_in_wing_position(screen) and position == PlayerPosition.ATTACKER:
            return "cross"
        
        # Skill move untuk melewati defender
        if self.config["use_skill_moves"] and self._has_defender_nearby(screen):
            return "skill_move"
        
        # Default: pass
        if random.random() < self.config["pass_frequency"]:
            return "pass"
        
        # Sprint jika ruang terbuka
        if self.config["auto_sprint"] and self._has_open_space(screen):
            return "sprint"
        
        return "pass"
    
    def _calculate_shoot_chance(self, screen: np.ndarray, position: PlayerPosition) -> float:
        """
        Hitung peluang shoot (0.0 - 1.0)
        """
        chance = 0.0
        
        # Faktor posisi
        if position == PlayerPosition.ATTACKER:
            chance += 0.4
        elif position == PlayerPosition.MIDFIELDER:
            chance += 0.2
        
        # Faktor jarak ke gawang (deteksi dari ukuran goal)
        goal_size = self._estimate_goal_distance(screen)
        if goal_size > 0.05:  # Goal terlihat besar = dekat
            chance += 0.3
        
        # Faktor jumlah defender
        defenders = self._count_nearby_defenders(screen)
        if defenders == 0:
            chance += 0.3
        elif defenders == 1:
            chance += 0.1
        
        return min(chance, 1.0)
    
    def _estimate_goal_distance(self, screen: np.ndarray) -> float:
        """
        Estimate jarak ke gawang dari ukuran goal di screen
        """
        # Deteksi goal post menggunakan color/shape detection
        # Semakin besar goal di screen = semakin dekat
        # Implementasi simplifikasi
        return random.uniform(0.02, 0.15)
    
    def _count_nearby_defenders(self, screen: np.ndarray) -> int:
        """
        Hitung jumlah defender di sekitar pemain
        """
        # Deteksi pemain lawan dari jersey color
        # Implementasi placeholder
        return random.randint(0, 3)
    
    def _has_through_ball_opportunity(self, screen: np.ndarray) -> bool:
        """
        Cek apakah ada peluang through ball
        """
        # Deteksi teammate yang membuat run
        return random.random() < 0.3
    
    def _is_in_wing_position(self, screen: np.ndarray) -> bool:
        """
        Cek apakah pemain di posisi sayap
        """
        # Deteksi posisi lateral di lapangan
        return random.random() < 0.4
    
    def _has_defender_nearby(self, screen: np.ndarray) -> bool:
        """
        Cek apakah ada defender di dekat pemain
        """
        return random.random() < 0.5
    
    def _has_open_space(self, screen: np.ndarray) -> bool:
        """
        Cek apakah ada ruang terbuka untuk sprint
        """
        return random.random() < 0.4
    
    def _assess_defensive_threat(self, screen: np.ndarray) -> float:
        """
        Assess tingkat ancaman defensif (0.0 - 1.0)
        """
        threat = 0.0
        
        # Faktor jarak bola ke gawang kita
        ball_to_goal_distance = self._estimate_ball_to_own_goal(screen)
        if ball_to_goal_distance < 0.3:
            threat += 0.5
        
        # Faktor jumlah attacker lawan
        attackers = self._count_opponent_attackers(screen)
        threat += min(attackers * 0.15, 0.5)
        
        return min(threat, 1.0)
    
    def _estimate_ball_to_own_goal(self, screen: np.ndarray) -> float:
        """
        Estimate jarak bola ke gawang sendiri
        """
        return random.uniform(0.2, 0.8)
    
    def _count_opponent_attackers(self, screen: np.ndarray) -> int:
        """
        Hitung jumlah attacker lawan
        """
        return random.randint(1, 4)
    
    # ==================== ACTION IMPLEMENTATIONS ====================
    
    def _perform_shot(self, screen: np.ndarray) -> bool:
        """
        Perform shot action
        """
        logger.debug("Performing SHOT!")
        
        # Tap shoot button (biasanya di kanan bawah)
        shoot_button_pos = self._get_shoot_button_position(screen)
        
        # Power adjustment berdasarkan jarak
        power = self._calculate_shot_power(screen)
        
        # Tap dengan durasi berdasarkan power
        duration = 0.1 + (power * 0.3)  # 0.1 - 0.4 detik
        
        if shoot_button_pos:
            self.input.tap(shoot_button_pos[0], shoot_button_pos[1], duration)
        else:
            # Default position
            h, w = screen.shape[:2]
            self.input.tap(int(w * 0.85), int(h * 0.75), duration)
        
        self.actions_performed["shoot"] += 1
        self._add_reaction_delay()
        return True
    
    def _perform_pass(self, screen: np.ndarray) -> bool:
        """
        Perform pass action
        """
        logger.debug("Performing PASS")
        
        # Tap pass button
        pass_button_pos = self._get_pass_button_position(screen)
        
        if pass_button_pos:
            self.input.tap(pass_button_pos[0], pass_button_pos[1], 0.1)
        else:
            h, w = screen.shape[:2]
            self.input.tap(int(w * 0.75), int(h * 0.75), 0.1)
        
        self.actions_performed["pass"] += 1
        self._add_reaction_delay()
        return True
    
    def _perform_through_ball(self, screen: np.ndarray) -> bool:
        """
        Perform through ball action
        """
        logger.debug("Performing THROUGH BALL!")
        
        # Swipe atau tap through ball button
        h, w = screen.shape[:2]
        
        # Through ball button biasanya di atas pass button
        self.input.tap(int(w * 0.75), int(h * 0.65), 0.1)
        
        self.actions_performed["through_ball"] += 1
        self._add_reaction_delay()
        return True
    
    def _perform_cross(self, screen: np.ndarray) -> bool:
        """
        Perform cross action
        """
        logger.debug("Performing CROSS!")
        
        h, w = screen.shape[:2]
        
        # Cross button (biasanya swipe up dari pass button)
        start_x, start_y = int(w * 0.75), int(h * 0.75)
        end_x, end_y = int(w * 0.75), int(h * 0.5)
        
        self.input.swipe(start_x, start_y, end_x, end_y, duration=0.2)
        
        self.actions_performed["cross"] += 1
        self._add_reaction_delay()
        return True
    
    def _perform_skill_move(self, screen: np.ndarray) -> bool:
        """
        Perform skill move / dribble
        """
        logger.debug("Performing SKILL MOVE")
        
        h, w = screen.shape[:2]
        
        # Random skill move gesture
        moves = [
            # Step over
            lambda: self.input.swipe(int(w*0.5), int(h*0.5), int(w*0.6), int(h*0.4), 0.15),
            # Cruyff turn
            lambda: self.input.swipe(int(w*0.5), int(h*0.5), int(w*0.4), int(h*0.6), 0.15),
            # Ball roll
            lambda: self.input.swipe(int(w*0.5), int(h*0.5), int(w*0.7), int(h*0.5), 0.2),
        ]
        
        random.choice(moves)()
        
        self.actions_performed["skill_move"] += 1
        self._add_reaction_delay()
        return True
    
    def _perform_sprint(self) -> bool:
        """
        Perform sprint (hold sprint button)
        """
        logger.debug("SPRINTING!")
        
        # Sprint button biasanya di kanan
        # Hold sprint button
        self.input.press_virtual_key("SHIFT")  # Untuk emulator
        
        self.actions_performed["sprint"] += 1
        return True
    
    def _perform_tackle(self, screen: np.ndarray) -> bool:
        """
        Perform tackle action
        """
        logger.debug("Performing TACKLE!")
        
        h, w = screen.shape[:2]
        
        # Tackle button (biasanya di kiri/bawah)
        self.input.tap(int(w * 0.25), int(h * 0.75), 0.1)
        
        self.actions_performed["tackle"] += 1
        self._add_reaction_delay()
        return True
    
    def _perform_press(self) -> bool:
        """
        Perform pressing (hold tackle button)
        """
        logger.debug("PRESSING!")
        
        # Hold tackle button untuk press
        self.input.hold_virtual_key("CTRL")  # Untuk emulator
        
        return True
    
    def _perform_jockey(self) -> bool:
        """
        Perform jockey positioning (L2/LT)
        """
        logger.debug("Jockey positioning")
        
        # Hold jockey button
        self.input.hold_virtual_key("SPACE")
        
        return True
    
    def _perform_clearance(self, screen: np.ndarray) -> bool:
        """
        Perform clearance (ketika bola di area pertahanan)
        """
        logger.debug("CLEARANCE!")
        
        h, w = screen.shape[:2]
        
        # Double tap shoot button untuk clearance
        shoot_pos = (int(w * 0.85), int(h * 0.75))
        
        self.input.tap(shoot_pos[0], shoot_pos[1], 0.15)
        time.sleep(0.1)
        self.input.tap(shoot_pos[0], shoot_pos[1], 0.15)
        
        self.actions_performed["clearance"] += 1
        return True
    
    def _handle_set_piece(self, screen: np.ndarray, situation: GameSituation) -> bool:
        """
        Handle set pieces (corner kick, free kick)
        """
        logger.debug(f"Handling set piece: {situation.value}")
        
        if situation == GameSituation.CORNER_KICK:
            return self._take_corner_kick(screen)
        elif situation == GameSituation.FREE_KICK:
            return self._take_free_kick(screen)
        
        return False
    
    def _take_corner_kick(self, screen: np.ndarray) -> bool:
        """
        Take corner kick
        """
        logger.debug("Taking CORNER KICK")
        
        h, w = screen.shape[:2]
        
        # Aim dan power untuk corner
        # Tap target area
        target_x, target_y = int(w * 0.5), int(h * 0.3)  # Area kotak penalti
        self.input.tap(target_x, target_y, 0.2)
        
        return True
    
    def _take_free_kick(self, screen: np.ndarray) -> bool:
        """
        Take free kick
        """
        logger.debug("Taking FREE KICK")
        
        h, w = screen.shape[:2]
        
        # Swipe untuk curl free kick
        start_x, start_y = int(w * 0.5), int(h * 0.8)
        end_x, end_y = int(w * 0.5), int(h * 0.3)
        
        # Curve swipe
        self.input.swipe(start_x, start_y, end_x, end_y, duration=0.3)
        
        return True
    
    # ==================== HELPER METHODS ====================
    
    def _get_shoot_button_position(self, screen: np.ndarray) -> Optional[Tuple[int, int]]:
        """
        Get posisi shoot button dari screen
        """
        # Gunakan template matching jika tersedia
        if hasattr(self.vision, 'template_matcher'):
            result = self.vision.template_matcher.match(screen, "shoot_button")
            if result:
                loc = result["location"]["center"]
                return loc
        
        return None
    
    def _get_pass_button_position(self, screen: np.ndarray) -> Optional[Tuple[int, int]]:
        """
        Get posisi pass button dari screen
        """
        if hasattr(self.vision, 'template_matcher'):
            result = self.vision.template_matcher.match(screen, "pass_button")
            if result:
                loc = result["location"]["center"]
                return loc
        
        return None
    
    def _calculate_shot_power(self, screen: np.ndarray) -> float:
        """
        Calculate power untuk shot berdasarkan jarak
        """
        distance = self._estimate_goal_distance(screen)
        
        # Lebih dekat = lebih sedikit power
        if distance > 0.1:  # Jauh
            return 0.8
        elif distance > 0.05:  # Sedang
            return 0.5
        else:  # Dekat
            return 0.3
    
    def _add_reaction_delay(self):
        """
        Add human-like reaction delay
        """
        delay = random.uniform(
            self.config["reaction_delay_min"],
            self.config["reaction_delay_max"]
        )
        time.sleep(delay)
    
    def get_statistics(self) -> Dict:
        """
        Get statistik actions yang telah dilakukan
        """
        stats = {
            "match_active": self.match_active,
            "current_situation": self.current_situation.value,
            "player_position": self.player_position.value,
            "actions": self.actions_performed.copy(),
            "total_actions": sum(self.actions_performed.values())
        }
        return stats
