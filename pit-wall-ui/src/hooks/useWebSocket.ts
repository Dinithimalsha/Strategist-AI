import { useState, useEffect, useRef, useCallback } from 'react';

interface TelemetryData {
    timestamp: number;
    session: {
        currentLap: number;
        totalLaps: number;
        sessionTime: number;
    };
    car: {
        speed: number;
        position: number;
        fuel: {
            remaining: number;
            avgConsumption: number;
            lapsRemaining: number;
        };
        tires: {
            wear: {
                FL: number;
                FR: number;
                RL: number;
                RR: number;
            };
            avgWear: number;
            predictedLife: number;
        };
    };
    raceContext: {
        gapAhead: number;
        gapBehind: number;
        carAheadIndex: number;
        carBehindIndex: number;
    };
    incidents: {
        safetyCarStatus: number;
        yellowFlag: boolean;
    };
}

export const useWebSocket = (url: string) => {
    const [data, setData] = useState<TelemetryData | null>(null);
    const [isConnected, setIsConnected] = useState(false);
    const wsRef = useRef<WebSocket | null>(null);
    const reconnectTimeout = useRef<NodeJS.Timeout>();

    const connect = useCallback(() => {
        try {
            const ws = new WebSocket(url);

            ws.onopen = () => {
                console.log('[WebSocket] Connected');
                setIsConnected(true);
            };

            ws.onmessage = (event) => {
                try {
                    const telemetry = JSON.parse(event.data) as TelemetryData;
                    setData(telemetry);
                } catch (error) {
                    console.error('[WebSocket] Parse error:', error);
                }
            };

            ws.onerror = (error) => {
                console.error('[WebSocket] Error:', error);
            };

            ws.onclose = () => {
                console.log('[WebSocket] Disconnected');
                setIsConnected(false);

                // Auto-reconnect after 3 seconds
                reconnectTimeout.current = setTimeout(() => {
                    console.log('[WebSocket] Reconnecting...');
                    connect();
                }, 3000);
            };

            wsRef.current = ws;
        } catch (error) {
            console.error('[WebSocket] Connection error:', error);
            setIsConnected(false);
        }
    }, [url]);

    useEffect(() => {
        connect();

        return () => {
            if (reconnectTimeout.current) {
                clearTimeout(reconnectTimeout.current);
            }
            if (wsRef.current) {
                wsRef.current.close();
            }
        };
    }, [connect]);

    return { data, isConnected };
};
