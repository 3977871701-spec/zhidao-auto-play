"""
ZhiDao Auto Player - Simulator Mode
Simulates the player operations without opening a browser
"""

import asyncio
import logging
import sys
from datetime import datetime
from typing import Dict, List

import config


# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(config.LOG_FILE, encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


class ZhidaoSimulator:
    """ZhiDao Player Simulator - no browser, logs operations only"""

    def __init__(self):
        self.is_logged_in = False
        self.videos: List[Dict] = []

    def log_action(self, action: str, details: str = ""):
        """Log simulated operation"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        msg = f"[{timestamp}] [SIM] {action}"
        if details:
            msg += f" - {details}"
        logger.info(msg)
        print(f"  [SIM] {action}")

    def log_video(self, title: str, index: int):
        """Log video info"""
        print(f"      [{index}] {title}")

    async def simulate_login(self) -> bool:
        """Simulate login flow"""
        self.log_action("Open browser", "Chromium headless=False")
        await asyncio.sleep(0.5)

        self.log_action("Navigate to login page", "https://onlineweb.zhihuishu.com/")
        await asyncio.sleep(1)

        self.log_action("Wait for page load", "input[type='text']")
        await asyncio.sleep(0.5)

        self.log_action("Input username", f"username={config.USERNAME or 'NOT SET'}")
        await asyncio.sleep(0.3)

        self.log_action("Input password", "password=******")
        await asyncio.sleep(0.3)

        self.log_action("Click login button", "button[type='submit']")
        await asyncio.sleep(2)

        self.log_action("Check login status", "Verify page redirect")
        await asyncio.sleep(0.5)

        self.is_logged_in = True
        self.log_action("LOGIN SUCCESS")
        return True

    async def simulate_navigate_to_course(self) -> bool:
        """Simulate navigate to course page"""
        if not config.COURSE_ID:
            self.log_action("ERROR", "COURSE_ID not set")
            return False

        course_url = f"https://onlineweb.zhihuishu.com/onlinestuh5?courseId={config.COURSE_ID}"
        self.log_action("Navigate to course page", course_url)
        await asyncio.sleep(1)

        self.log_action("Wait for course page load", ".video-list or .chapter-list")
        await asyncio.sleep(1)

        self.log_action("Course page loaded successfully")
        return True

    async def simulate_get_video_list(self) -> List[Dict]:
        """Simulate get video list"""
        self.log_action("Scan page for video elements", "Waiting for .video-item or li")
        await asyncio.sleep(0.5)

        # Simulated video list (should be scraped from page)
        self.videos = [
            {'index': 1, 'title': 'Chapter 1: Course Overview', 'duration': 600},
            {'index': 2, 'title': 'Chapter 2: Basic Knowledge (Part 1)', 'duration': 1200},
            {'index': 3, 'title': 'Chapter 2: Basic Knowledge (Part 2)', 'duration': 900},
            {'index': 4, 'title': 'Chapter 3: Practical Demo', 'duration': 1500},
            {'index': 5, 'title': 'Chapter 4: Case Analysis', 'duration': 800},
        ]

        self.log_action(f"Found {len(self.videos)} videos")
        print("")
        print("  Video List:")
        for v in self.videos:
            mins = v['duration'] // 60
            secs = v['duration'] % 60
            self.log_video(f"{v['title']} [{mins:02d}:{secs:02d}]", v['index'])

        return self.videos

    async def simulate_play_video(self, video: Dict) -> bool:
        """Simulate play video flow"""
        print("")
        self.log_action(f"Starting video: {video['title']}")
        await asyncio.sleep(0.5)

        self.log_action("Click video element", f"Selected: {video['title']}")
        await asyncio.sleep(0.3)

        self.log_action("Wait for video to load", "Locate <video> tag")
        await asyncio.sleep(0.5)

        self.log_action("Set playback speed", f"playbackRate = {config.PLAYBACK_SPEED}")
        await asyncio.sleep(0.3)

        self.log_action("Start playback", f"Duration: {video['duration']} seconds")
        await asyncio.sleep(0.5)

        return True

    async def simulate_watch_video(self, video: Dict) -> bool:
        """Simulate watch video process"""
        duration = video['duration']

        self.log_action("Monitor playback progress", f"Threshold: {config.MIN_WATCH_PERCENT*100}%")
        await asyncio.sleep(0.5)

        # Simulate progress
        for percent in [10, 25, 50, 75, 85, 100]:
            current = int(duration * percent / 100)
            mins = current // 60
            secs = current % 60
            self.log_action(f"Progress: {percent}% -- {mins:02d}:{secs:02d} / {duration//60:02d}:{duration%60:02d}")
            await asyncio.sleep(0.3)

        self.log_action("Video complete", f"Reached {config.MIN_WATCH_PERCENT*100}%+")
        return True

    async def run(self):
        """Run simulation"""
        print("")
        print("=" * 60)
        print("  ZhiDao Auto Player - Simulator Mode")
        print("=" * 60)
        print(f"  Target: https://onlineweb.zhihuishu.com/onlinestuh5")
        print(f"  Username: {config.USERNAME or 'NOT SET'}")
        print(f"  Course ID: {config.COURSE_ID or 'NOT SET'}")
        print(f"  Playback Speed: {config.PLAYBACK_SPEED}x")
        print(f"  Completion Threshold: {config.MIN_WATCH_PERCENT*100}%")
        print("=" * 60)
        print("")

        try:
            # Simulate login
            if not await self.simulate_login():
                logger.error("Login simulation failed")
                return

            # Simulate navigate
            if not await self.simulate_navigate_to_course():
                logger.error("Course navigation simulation failed")
                return

            # Simulate get video list
            videos = await self.simulate_get_video_list()
            if not videos:
                logger.error("No videos found")
                return

            # Simulate process each video
            print("")
            print("-" * 60)
            print("  Starting video processing...")
            print("-" * 60)

            completed = 0
            for video in videos:
                # Play video
                play_ok = await self.simulate_play_video(video)
                if play_ok:
                    # Watch video
                    watch_ok = await self.simulate_watch_video(video)
                    if watch_ok:
                        completed += 1

                # Chapter interval
                await asyncio.sleep(0.5)

            print("")
            print("=" * 60)
            print(f"  SIMULATION COMPLETE! Processed {completed}/{len(videos)} videos")
            print("=" * 60)
            print("")
            self.log_action("Close browser", "Simulation finished")

        except Exception as e:
            logger.error(f"Simulator error: {e}")


async def main():
    """Main entry"""
    simulator = ZhidaoSimulator()
    await simulator.run()


if __name__ == "__main__":
    asyncio.run(main())