"""
Example: Menggunakan In-Game Match Automation
Contoh lengkap automasi gameplay FC Mobile saat pertandingan
"""

import time
import logging
from fc_mobile_bot.vision import ScreenCapture, TemplateMatcher, OCRHandler
from fc_mobile_bot.controllers import InputController
from fc_mobile_bot.tasks import InGameController, GameSituation

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def setup_vision_engine():
    """Setup vision engine components"""
    screen_capture = ScreenCapture()
    template_matcher = TemplateMatcher(threshold=0.75)
    ocr_handler = OCRHandler(lang='eng')
    
    # Load templates untuk button detection
    # Catatan: Anda perlu menyiapkan template images terlebih dahulu
    # template_matcher.load_template("shoot_button", "templates/shoot_btn.png")
    # template_matcher.load_template("pass_button", "templates/pass_btn.png")
    # template_matcher.load_template("corner_kick_icon", "templates/corner_icon.png")
    
    return {
        'screen_capture': screen_capture,
        'template_matcher': template_matcher,
        'ocr_handler': ocr_handler
    }


def create_gameplay_controller(input_ctrl, vision_components):
    """Create in-game controller dengan konfigurasi"""
    
    # Konfigurasi gameplay
    config = {
        "aggression": 0.75,          # Agresivitas: 0.0 - 1.0
        "pass_frequency": 0.65,      # Frekuensi passing
        "shoot_when_chance": 0.75,   # Threshold shooting
        "use_skill_moves": True,     # Gunakan skill moves
        "auto_sprint": True,         # Auto sprint
        "defensive_pressure": 0.6,   # Tekanan defensif
        "reaction_delay_min": 0.15,  # Delay reaksi minimal (human-like)
        "reaction_delay_max": 0.35,  # Delay reaksi maksimal
    }
    
    # Buat vision engine wrapper
    class VisionEngine:
        def __init__(self, components):
            self.screen_capture = components['screen_capture']
            self.template_matcher = components['template_matcher']
            self.ocr_handler = components['ocr_handler']
    
    vision_engine = VisionEngine(vision_components)
    
    # Create controller
    controller = InGameController(
        input_controller=input_ctrl,
        vision_engine=vision_engine,
        config=config
    )
    
    return controller


def run_automated_match(controller, duration_seconds=300):
    """
    Jalankan automasi match
    Args:
        controller: InGameController instance
        duration_seconds: Durasi match dalam detik
    """
    logger.info("Starting automated match...")
    logger.info(f"Match duration: {duration_seconds} seconds")
    
    # Start match monitoring
    controller.start_match()
    
    start_time = time.time()
    frame_count = 0
    action_count = 0
    
    try:
        while time.time() - start_time < duration_seconds:
            # Capture current screen
            screen = controller.vision.screen_capture.capture()
            
            if screen is None:
                logger.error("Failed to capture screen!")
                time.sleep(0.5)
                continue
            
            # Update controller (akan detect situation dan perform action)
            action_performed = controller.update(screen)
            
            if action_performed:
                action_count += 1
            
            frame_count += 1
            
            # Status update setiap 30 detik
            elapsed = time.time() - start_time
            if int(elapsed) % 30 == 0 and int(elapsed) > 0:
                stats = controller.get_statistics()
                logger.info(f"--- Match Status ({int(elapsed)}s) ---")
                logger.info(f"Situation: {stats['current_situation']}")
                logger.info(f"Position: {stats['player_position']}")
                logger.info(f"Total actions: {stats['total_actions']}")
                logger.info(f"Actions breakdown: {stats['actions']}")
            
            # Small delay untuk stabilisasi (target ~30 FPS)
            time.sleep(0.033)
    
    except KeyboardInterrupt:
        logger.info("Match interrupted by user")
    
    finally:
        # Stop match monitoring
        controller.stop_match()
        
        # Print final statistics
        print_final_stats(controller, frame_count, time.time() - start_time)


def print_final_stats(controller, frame_count, total_time):
    """Print statistik akhir match"""
    stats = controller.get_statistics()
    
    print("\n" + "="*60)
    print("MATCH COMPLETED - FINAL STATISTICS")
    print("="*60)
    print(f"Total Duration: {total_time:.2f} seconds")
    print(f"Total Frames Processed: {frame_count}")
    print(f"FPS: {frame_count/total_time:.2f}")
    print(f"Total Actions Performed: {stats['total_actions']}")
    print(f"Actions per Minute: {stats['total_actions']/(total_time/60):.2f}")
    print("\nAction Breakdown:")
    for action, count in stats['actions'].items():
        percentage = (count / stats['total_actions'] * 100) if stats['total_actions'] > 0 else 0
        print(f"  - {action.capitalize()}: {count} ({percentage:.1f}%)")
    print("="*60)


def main():
    """Main function"""
    print("="*60)
    print("FC MOBILE - AUTOMATED MATCH GAMEPLAY")
    print("="*60)
    
    # 1. Setup input controller
    print("\n[1] Setting up input controller...")
    input_controller = InputController(mode="pc")  # atau "android" untuk ADB
    print("✓ Input controller ready")
    
    # 2. Setup vision engine
    print("\n[2] Setting up vision engine...")
    vision_components = setup_vision_engine()
    print("✓ Vision engine ready")
    
    # 3. Create gameplay controller
    print("\n[3] Creating gameplay controller...")
    controller = create_gameplay_controller(input_controller, vision_components)
    print("✓ Gameplay controller ready")
    
    # 4. Configure match settings
    print("\n[4] Match Configuration:")
    print("  - Game Mode: VS Attack")
    print("  - Duration: 5 minutes (300 seconds)")
    print("  - Aggression: High (0.75)")
    print("  - Skill Moves: Enabled")
    print("  - Auto Sprint: Enabled")
    
    # 5. Start automated match
    print("\n[5] Starting automated match in 3 seconds...")
    time.sleep(3)
    
    run_automated_match(controller, duration_seconds=300)
    
    print("\n✓ Match automation completed!")
    print("="*60)


if __name__ == "__main__":
    main()
