"""
Contoh penggunaan bot untuk Android dengan fitur humanisasi.
Khusus untuk grinding turnamen vs AI dengan risiko minimal.
"""

import time
import logging
from fc_mobile_pro.controllers.input import InputController
from fc_mobile_pro.vision.capture import ScreenCapture
from fc_mobile_pro.vision.engine import VisionEngine
from fc_mobile_pro.tasks.match_task import MatchTask
from fc_mobile_pro.tasks.in_game_controller import PlayerProfile

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def setup_android_bot(device_id: str = None):
    """Setup bot untuk perangkat Android."""
    
    # Input controller mode Android (ADB)
    input_controller = InputController(mode="android", device_id=device_id)
    
    # Screen capture via ADB screencap
    screen_capture = ScreenCapture(method="adb")
    
    # Vision engine
    vision_engine = VisionEngine(
        screen_capture=screen_capture,
        template_threshold=0.75
    )
    
    return input_controller, vision_engine

def create_human_profile() -> PlayerProfile:
    """
    Buat profil pemain yang tampak seperti manusia sungguhan.
    Penting untuk menghindari deteksi bot!
    """
    return PlayerProfile(
        aggression=0.65,          # Tidak terlalu agresif
        reaction_speed=0.75,      # Reaksi normal (bukan super cepat)
        error_rate=0.08,          # 8% kemungkinan salah (manusiawi)
        fatigue_factor=0.0,       # Akan bertambah seiring waktu
        play_style="balanced"     # Gaya bermain seimbang
    )

def run_tournament_grind(num_matches: int = 10, device_id: str = None):
    """
    Jalankan grinding turnamen vs AI.
    Dirancang untuk tampak seperti pemain manusia.
    """
    
    logger.info("=" * 60)
    logger.info("FC Mobile Pro - Tournament Grinder (Android)")
    logger.info("Mode: Human-like behavior for safety")
    logger.info("=" * 60)
    
    # Setup
    input_ctrl, vision = setup_android_bot(device_id)
    profile = create_human_profile()
    
    # Konfigurasi gameplay
    config = {
        "gameplay": {
            "use_auto_sprint": True,
            "auto_switch_player": True,
            "defensive_style": "balanced",
            "offensive_style": "possession"
        }
    }
    
    # Create match task
    match_task = MatchTask(
        input_controller=input_ctrl,
        vision_engine=vision,
        player_profile=profile,
        match_config=config
    )
    
    # Run matches
    results = []
    
    for i in range(num_matches):
        logger.info(f"\n{'='*60}")
        logger.info(f"Starting Match {i+1}/{num_matches}")
        logger.info(f"{'='*60}")
        
        result = match_task.run_match()
        results.append(result)
        
        if result["status"] == "completed":
            stats = result["statistics"]
            logger.info(f"✓ Match {i+1} completed!")
            logger.info(f"  Duration: {result['duration']:.1f}s")
            logger.info(f"  Actions: {stats['actions_performed']}")
            logger.info(f"  Mistakes (human-like): {stats['mistakes_made']}")
            logger.info(f"  APM: {stats['actions_per_minute']:.1f}")
            logger.info(f"  Fatigue Level: {stats['fatigue_level']*100:.1f}%")
        else:
            logger.error(f"✗ Match {i+1} failed: {result.get('error', 'Unknown')}")
        
        # Delay antar match (penting untuk tampak manusia!)
        delay = 5 + (time.time() % 5)  # Random 5-10 detik
        logger.info(f"Waiting {delay:.1f}s before next match...")
        time.sleep(delay)
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("TOURNAMENT GRIND SUMMARY")
    logger.info("=" * 60)
    
    completed = sum(1 for r in results if r["status"] == "completed")
    failed = len(results) - completed
    
    logger.info(f"Total Matches: {len(results)}")
    logger.info(f"Completed: {completed}")
    logger.info(f"Failed: {failed}")
    logger.info(f"Success Rate: {(completed/len(results)*100):.1f}%")
    
    if completed > 0:
        avg_duration = sum(r["duration"] for r in results if r["status"] == "completed") / completed
        logger.info(f"Avg Match Duration: {avg_duration:.1f}s")
    
    logger.info("=" * 60)
    logger.info("Bot stopped. Stay safe!")
    logger.info("=" * 60)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="FC Mobile Tournament Grinder")
    parser.add_argument("--device", type=str, help="Android device ID (ADB)")
    parser.add_argument("--matches", type=int, default=10, help="Number of matches to play")
    
    args = parser.parse_args()
    
    try:
        run_tournament_grind(num_matches=args.matches, device_id=args.device)
    except KeyboardInterrupt:
        logger.info("\nBot stopped by user.")
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        raise
