import socket
import time
import ctypes
from f1_23_telemetry.packets import PacketHeader, PacketCarTelemetryData, PacketCarStatusData, PacketCarDamageData

def main():
    UDP_IP = "127.0.0.1"
    UDP_PORT = 20777
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    print(f"Sending mock packets to {UDP_IP}:{UDP_PORT}...")
    
    try:
        for i in range(10): # Simulate 10 steps
            # 1. Telemetry (Speed)
            packet_tel = PacketCarTelemetryData()
            packet_tel.header.packet_format = 2023
            packet_tel.header.packet_version = 1
            packet_tel.header.packet_id = 6
            packet_tel.header.player_car_index = 0
            packet_tel.car_telemetry_data[0].speed = 250
            sock.sendto(bytes(packet_tel), (UDP_IP, UDP_PORT))
            
            # 2. Status (Fuel) - Decreasing fuel
            packet_status = PacketCarStatusData()
            packet_status.header.packet_format = 2023
            packet_status.header.packet_version = 1
            packet_status.header.packet_id = 7
            packet_status.header.player_car_index = 0
            packet_status.car_status_data[0].fuel_in_tank = 10.0 - (i * 0.5) # Uses 0.5kg per step
            sock.sendto(bytes(packet_status), (UDP_IP, UDP_PORT))
            
            # 3. Damage (Tires) - Increasing wear
            packet_damage = PacketCarDamageData()
            packet_damage.header.packet_format = 2023
            packet_damage.header.packet_version = 1
            packet_damage.header.packet_id = 10
            packet_damage.header.player_car_index = 0
            # Wear increases by 5% per step
            wear = float(i * 5.0)
            packet_damage.car_damage_data[0].tyres_wear[0] = wear
            packet_damage.car_damage_data[0].tyres_wear[1] = wear
            packet_damage.car_damage_data[0].tyres_wear[2] = wear
            packet_damage.car_damage_data[0].tyres_wear[3] = wear
            sock.sendto(bytes(packet_damage), (UDP_IP, UDP_PORT))
            
            print(f"Sent Step {i}: Fuel={10.0 - i*0.5}, Wear={wear}")
            time.sleep(0.5)
            
    except KeyboardInterrupt:
        print("Stopping sender...")

if __name__ == "__main__":
    main()
