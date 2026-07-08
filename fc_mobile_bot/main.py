#!/usr/bin/env python3
"""
FC Mobile 2026 Bot - Main Entry Point
Automasi bot untuk game FC Mobile 2026
"""

import sys
import signal
import argparse
from typing import Optional

# Add project root to path
sys.path.insert(0, '.')

from fc_mobile_bot.core.engine import CoreEngine
from fc_mobile_bot.config.config_handler import ConfigHandler
from fc_mobile_bot.utils.logger import setup_logging, get_logger
from fc_mobile_bot.vision.screen_capture import ScreenCapture
from fc_mobile_bot.vision.template_matcher import TemplateMatcher
from fc_mobile_bot.controllers.input_controller import InputController


logger = get_logger(__name__)


class FCMobileBot:
    """
    Main bot class yang mengintegrasikan semua modules
    """
    
    def __init__(self, config_path: Optional[str] = None):
        # Load configuration
        self.config_handler = ConfigHandler(config_path)
        config = self.config_handler.get_all()
        
        # Setup logging
        log_level = config.get('logging', {}).get('level', 'INFO')
        log_file = config.get('logging', {}).get('file')
        setup_logging(level=log_level, log_file=log_file)
        
        # Initialize core engine
        self.engine = CoreEngine(config)
        
        # Initialize vision components
        self.screen_capture = ScreenCapture()
        self.template_matcher = TemplateMatcher(
            threshold=config.get('vision', {}).get('template_threshold', 0.8)
        )
        
        # Initialize controller
        controller_mode = config.get('controller', {}).get('mode', 'pc')
        adb_device = config.get('controller', {}).get('adb_device')
        self.input_controller = InputController(
            mode=controller_mode,
            adb_device=adb_device
        )
        
        logger.info("FC Mobile Bot initialized")
    
    def start(self):
        """Start the bot"""
        if self.engine.start():
            logger.info("Bot started successfully")
            self._run_main_loop()
        else:
            logger.error("Failed to start bot")
    
    def stop(self):
        """Stop the bot"""
        self.engine.stop()
        logger.info("Bot stopped")
    
    def _run_main_loop(self):
        """Main bot loop"""
        logger.info("Running main loop...")
        
        try:
            while self.engine.state == "running":
                # Capture screen
                screen = self.screen_capture.capture()
                
                if screen is not None:
                    # Process screen dengan vision module
                    # Detect UI elements, text, dll
                    pass
                
                # Execute tasks dari queue
                # Task execution logic here
                
        except KeyboardInterrupt:
            logger.info("Interrupted by user")
        finally:
            self.stop()
    
    def get_status(self):
        """Get bot status"""
        return self.engine.get_status()


def signal_handler(sig, frame):
    """Handle Ctrl+C dan signals lainnya"""
    logger.info(f"Received signal {sig}")
    sys.exit(0)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='FC Mobile 2026 Bot Automation'
    )
    parser.add_argument(
        '-c', '--config',
        type=str,
        default='fc_mobile_bot/config/default_config.yaml',
        help='Path to configuration file'
    )
    parser.add_argument(
        '-v', '--version',
        action='version',
        version='FC Mobile Bot 1.0.0'
    )
    
    args = parser.parse_args()
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Create and start bot
    bot = FCMobileBot(config_path=args.config)
    bot.start()


if __name__ == '__main__':
    main()
