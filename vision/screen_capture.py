"""
Screen Capture Module for Strategist.AI v3.0
Uses DXcam for high-performance Windows screen capture (>240Hz capable)
"""
import dxcam
import cv2
import numpy as np
import time
import logging
import threading
import queue

class ScreenCapture:
    """
    High-performance screen capture using DXcam (Windows Desktop Duplication API).
    Captures at configurable FPS (default 10fps for CV processing).
    """
    
    def __init__(self, target_fps=10, region=None):
        """
        Args:
            target_fps: Target frames per second (10 recommended for CV)
            region: Tuple (left, top, right, bottom) for capture region, None = full screen
        """
        self.target_fps = target_fps
        self.region = region
        self.running = False
        self.frame_queue = queue.Queue(maxsize=5)  # Limit queue to avoid memory issues
        self.thread = None
        
        # Initialize DXcam
        try:
            self.camera = dxcam.create()
            logging.info(f"DXcam initialized successfully (target: {target_fps}fps)")
        except Exception as e:
            logging.error(f"Failed to initialize DXcam: {e}")
            raise
    
    def start(self):
        """Start continuous screen capture in background thread"""
        if self.running:
            logging.warning("Screen capture already running")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.thread.start()
        logging.info(f"Screen capture started at {self.target_fps}fps")
    
    def stop(self):
        """Stop screen capture"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        logging.info("Screen capture stopped")
    
    def get_frame(self):
        """
        Get latest captured frame (non-blocking).
        Returns:
            numpy.ndarray: BGR frame, or None if no frame available
        """
        try:
            return self.frame_queue.get_nowait()
        except queue.Empty:
            return None
    
    def _capture_loop(self):
        """Main capture loop (runs in separate thread)"""
        frame_time = 1.0 / self.target_fps
        
        try:
            while self.running:
                start_time = time.time()
                
                # Capture frame using DXcam
                frame = self.camera.grab(region=self.region)
                
                if frame is not None:
                    # Convert from RGB to BGR (OpenCV format)
                    frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                    
                    # Add to queue (drop old frames if queue full)
                    try:
                        self.frame_queue.put_nowait(frame_bgr)
                    except queue.Full:
                        # Discard oldest frame and add new one
                        try:
                            self.frame_queue.get_nowait()
                            self.frame_queue.put_nowait(frame_bgr)
                        except:
                            pass
                
                # Sleep to maintain target FPS
                elapsed = time.time() - start_time
                sleep_time = max(0, frame_time - elapsed)
                if sleep_time > 0:
                    time.sleep(sleep_time)
        
        except Exception as e:
            logging.error(f"Screen capture error: {e}", exc_info=True)
            self.running = False
    
    def set_region(self, left, top, right, bottom):
        """Update capture region (for HUD-only capture)"""
        self.region = (left, top, right, bottom)
        logging.info(f"Capture region set to: {self.region}")
    
    def get_fps_stats(self):
        """Get actual FPS performance stats"""
        # Simple FPS counter (can be enhanced)
        return {
            "target_fps": self.target_fps,
            "queue_size": self.frame_queue.qsize(),
            "running": self.running
        }
