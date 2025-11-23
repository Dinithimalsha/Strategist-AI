import { useWebSocket } from './hooks/useWebSocket'
import TelemetryCard from './components/TelemetryCard.tsx'
import FuelGauge from './components/FuelGauge.tsx'
import TireIndicator from './components/TireIndicator.tsx'
import { motion } from 'framer-motion'

const WS_URL = 'ws://localhost:8000/ws';

function App() {
    const { data, isConnected } = useWebSocket(WS_URL);

    return (
        <div className="min-h-screen bg-pit-dark p-6">
            {/* Header */}
            <motion.header
                initial={{ opacity: 0, y: -20 }}
                animate={{ opacity: 1, y: 0 }}
                className="glass rounded-2xl p-6 mb-6"
            >
                <div className="flex items-center justify-between">
                    <div>
                        <h1 className="text-4xl font-bold bg-gradient-to-r from-pit-cyan to-pit-magenta bg-clip-text text-transparent">
                            STRATEG IST.AI
                        </h1>
                        <p className="text-gray-400 text-sm mt-1 font-mono">PIT WALL // REAL-TIME TELEMETRY</p>
                    </div>
                    <div className="flex items-center gap-4">
                        <div className="flex items-center gap-2">
                            <div className={`w-3 h-3 rounded-full ${isConnected ? 'bg-pit-green animate-pulse' : 'bg-pit-red'}`}></div>
                            <span className="text-sm font-mono">{isConnected ? 'LIVE' : 'DISCONNECTED'}</span>
                        </div>
                    </div>
                </div>
            </motion.header>

            {!isConnected && (
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="glass rounded-2xl p-12 text-center"
                >
                    <div className="text-pit-cyan text-6xl mb-4">⚡</div>
                    <h2 className="text-2xl font-bold mb-2">Waiting for Telemetry...</h2>
                    <p className="text-gray-400">Make sure the race is running and telemetry is enabled.</p>
                </motion.div>
            )}

            {isConnected && data && (
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="grid grid-cols-1 lg:grid-cols-3 gap-6"
                >
                    {/* Session Info */}
                    <TelemetryCard
                        title="SESSION"
                        value={`LAP ${data.session.currentLap}/${data.session.totalLaps}`}
                        accent="cyan"
                    />

                    <TelemetryCard
                        title="POSITION"
                        value={`P${data.car.position}`}
                        accent="gold"
                    />

                    <TelemetryCard
                        title="SPEED"
                        value={`${Math.round(data.car.speed)}`}
                        unit="KM/H"
                        accent="magenta"
                    />

                    {/* Fuel Gauge - Full Width */}
                    <div className="lg:col-span-2">
                        <FuelGauge
                            remaining={data.car.fuel.remaining}
                            avgConsumption={data.car.fuel.avgConsumption}
                            lapsRemaining={data.car.fuel.lapsRemaining}
                        />
                    </div>

                    {/* Race Context */}
                    <div className="glass rounded-2xl p-6">
                        <h3 className="text-sm font-mono text-gray-400 mb-4">RACE CONTEXT</h3>
                        <div className="space-y-4">
                            <div>
                                <div className="text-xs text-gray-500 mb-1">GAP AHEAD</div>
                                <div className="text-2xl font-mono text-pit-green">
                                    {data.raceContext.gapAhead < 999 ? `+${data.raceContext.gapAhead.toFixed(1)}s` : '---'}
                                </div>
                            </div>
                            <div>
                                <div className="text-xs text-gray-500 mb-1">GAP BEHIND</div>
                                <div className="text-2xl font-mono text-pit-red">
                                    {data.raceContext.gapBehind < 999 ? `-${data.raceContext.gapBehind.toFixed(1)}s` : '---'}
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Tire Indicator - Full Width */}
                    <div className="lg:col-span-3">
                        <TireIndicator tires={data.car.tires.wear} />
                    </div>
                </motion.div>
            )}
        </div>
    )
}

export default App
