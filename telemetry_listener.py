from f1_23_telemetry.listener import TelemetryListener
import time
import logging
from race_engineer import RaceEngineer

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    # Standard F1 UDP port is 20777
    UDP_PORT = 20777
    
    logging.info(f"Starting Telemetry Listener on port {UDP_PORT}...")
    
    race_engineer = RaceEngineer()
    
    try:
        listener = TelemetryListener(port=UDP_PORT, host='localhost')
        
        while True:
            packet = listener.get()
            if packet:
                # Pass packet to Race Engineer
                advice_list = race_engineer.process_packet(packet)
                
                # Print any advice generated
                for advice in advice_list:
                    logging.info(advice)
                    
                # Keep logging speed for liveness
                if packet.header.packet_id == 6:
                    speed = packet.car_telemetry_data[packet.header.player_car_index].speed
                    # logging.info(f"Speed: {speed} km/h") # Commented out to reduce noise
            
    except KeyboardInterrupt:
        logging.info("Stopping listener...")
    except Exception as e:
        logging.error(f"Error: {e}", exc_info=True)

if __name__ == "__main__":
    main()
