"""
Simple test script for screen capture functionality.
Displays captured frames in an OpenCV window to verify DXcam is working.
"""
import cv2
import time
import logging
from vision.screen_capture import ScreenCapture

logging.basicConfig(level=logging.INFO)

def run_screen_capture_demo():
    """Test screen capture at 10fps"""
    print("=== Screen Capture Test ===")
    print("Starting screen capture...")
    print("Press 'Q' to quit")
    
    # Create screen capture instance
    capture = ScreenCapture(target_fps=10)
    capture.start()
    
    # Give it a moment to initialize
    time.sleep(0.5)
    
    frame_count = 0
    start_time = time.time()
    
    try:
        while True:
            # Get latest frame
            frame = capture.get_frame()
            
            if frame is not None:
                frame_count += 1
                
                # Resize for display if too large
                display_frame = frame
                if frame.shape[1] > 1920:
                    scale = 1920 / frame.shape[1]
                    width = int(frame.shape[1] * scale)
                    height = int(frame.shape[0] * scale)
                    display_frame = cv2.resize(frame, (width, height))
                
                # Add FPS counter
                elapsed = time.time() - start_time
                fps = frame_count / elapsed if elapsed > 0 else 0
                cv2.putText(display_frame, f"FPS: {fps:.1f}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                # Display
                cv2.imshow("Screen Capture Test", display_frame)
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            
            time.sleep(0.01)  # Small sleep to prevent busy loop
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    
    finally:
        # Cleanup
        capture.stop()
        cv2.destroyAllWindows()
        
        # Print stats
        elapsed = time.time() - start_time
        actual_fps = frame_count / elapsed if elapsed > 0 else 0
        print(f"\n=== Stats ===")
        print(f"Frames captured: {frame_count}")
        print(f"Time: {elapsed:.2f}s")
        print(f"Average FPS: {actual_fps:.2f}")

if __name__ == "__main__":
    run_screen_capture_demo()
