#!/usr/bin/env python3
"""
FC Mobile Pro - Professional Game Automation Bot
Main entry point
"""
import asyncio
import argparse
import signal
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from fc_mobile_pro.core import FCMobileBot
from fc_mobile_pro.config import ConfigManager, BotConfig
from fc_mobile_pro.utils import get_logger, LoggerSetup


def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="FC Mobile Pro - Professional Game Automation Bot"
    )
    
    parser.add_argument(
        "-c", "--config",
        type=str,
        default="config/bot_config.yaml",
        help="Path to configuration file"
    )
    
    parser.add_argument(
        "-t", "--task",
        type=str,
        default="match",
        choices=["match", "daily_quests", "menu_navigation"],
        help="Task to execute"
    )
    
    parser.add_argument(
        "-n", "--iterations",
        type=int,
        default=1,
        help="Number of iterations to run"
    )
    
    parser.add_argument(
        "--mode",
        type=str,
        choices=["pc", "android"],
        default="pc",
        help="Input mode (pc or android)"
    )
    
    parser.add_argument(
        "--device",
        type=str,
        help="ADB device ID (for Android mode)"
    )
    
    parser.add_argument(
        "--window",
        type=str,
        help="Window title (for PC mode)"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    return parser.parse_args()


async def main():
    """Main async entry point"""
    args = parse_args()
    
    # Setup logging
    log_level = "DEBUG" if args.verbose else "INFO"
    logger_setup = LoggerSetup(level=log_level)
    logger_setup.setup()
    
    logger = get_logger("main")
    logger.info("FC Mobile Pro starting...")
    
    # Load or create configuration
    config_manager = ConfigManager(args.config)
    
    try:
        config = config_manager.load()
    except FileNotFoundError:
        logger.warning(f"Config file not found, creating default at {args.config}")
        config = config_manager.create_default()
    
    # Override config with CLI arguments
    if args.mode:
        from fc_mobile_pro.config import InputMode
        config.input_mode = InputMode(args.mode)
    
    if args.device:
        config.adb_device = args.device
    
    if args.window:
        config.window_title = args.window
    
    # Create bot instance
    bot = FCMobileBot(config)
    
    # Setup signal handlers for graceful shutdown
    loop = asyncio.get_event_loop()
    
    def signal_handler(sig, frame):
        logger.info(f"Received signal {sig}, stopping bot...")
        bot.stop()
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Initialize bot
    logger.info("Initializing bot components...")
    if not await bot.initialize():
        logger.error("Failed to initialize bot")
        sys.exit(1)
    
    logger.info(f"Starting task '{args.task}' ({args.iterations} iterations)")
    
    # Start bot
    try:
        stats = await bot.start(
            task_name=args.task,
            iterations=args.iterations
        )
        
        # Print final statistics
        print("\n" + "="*50)
        print("BOT STATISTICS")
        print("="*50)
        for key, value in stats.to_dict().items():
            print(f"{key}: {value}")
        print("="*50)
        
        logger.info("Bot execution completed")
        
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Bot error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
