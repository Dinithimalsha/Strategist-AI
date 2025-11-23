import { motion } from 'framer-motion';

interface FuelGaugeProps {
    remaining: number;
    avgConsumption: number;
    lapsRemaining: number;
}

const FuelGauge = ({ remaining, avgConsumption, lapsRemaining }: FuelGaugeProps) => {
    const fuelPercentage = Math.min(Math.max((remaining / 110) * 100, 0), 100);

    return (
        <div className="glass-cyan rounded-2xl p-6">
            <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-mono text-pit-cyan">FUEL STATUS</h3>
                <div className="text-xs text-gray-400 font-mono">
                    {avgConsumption > 0 ? `~${avgConsumption.toFixed(2)} kg/lap` : 'Calculating...'}
                </div>
            </div>

            <div className="flex items-center gap-8">
                {/* Circular Gauge */}
                <div className="relative w-32 h-32">
                    <svg className="transform -rotate-90 w-32 h-32">
                        <circle
                            cx="64"
                            cy="64"
                            r="56"
                            stroke="rgba(0, 217, 255, 0.1)"
                            strokeWidth="12"
                            fill="none"
                        />
                        <motion.circle
                            cx="64"
                            cy="64"
                            r="56"
                            stroke="url(#gradientFuel)"
                            strokeWidth="12"
                            fill="none"
                            strokeLinecap="round"
                            strokeDasharray={`${2 * Math.PI * 56}`}
                            initial={{ strokeDashoffset: 2 * Math.PI * 56 }}
                            animate={{ strokeDashoffset: 2 * Math.PI * 56 * (1 - fuelPercentage / 100) }}
                            transition={{ duration: 0.5, ease: 'easeOut' }}
                        />
                        <defs>
                            <linearGradient id="gradientFuel" x1="0%" y1="0%" x2="100%" y2="100%">
                                <stop offset="0%" stopColor="#00D9FF" />
                                <stop offset="100%" stopColor="#00FF88" />
                            </linearGradient>
                        </defs>
                    </svg>
                    <div className="absolute inset-0 flex items-center justify-center">
                        <div className="text-center">
                            <div className="text-2xl font-bold text-pit-cyan">
                                {Math.round(fuelPercentage)}%
                            </div>
                            <div className="text-xs text-gray-500">FUEL</div>
                        </div>
                    </div>
                </div>

                {/* Stats */}
                <div className="flex-1 space-y-3">
                    <div className="flex justify-between">
                        <span className="text-gray-400 text-sm">Remaining</span>
                        <span className="text-pit-cyan font-mono text-lg font-bold">{remaining.toFixed(1)} kg</span>
                    </div>
                    <div className="flex justify-between">
                        <span className="text-gray-400 text-sm">Laps Left</span>
                        <span className="text-pit-green font-mono text-lg font-bold">
                            {lapsRemaining > 0 ? `~${Math.round(lapsRemaining)}` : '---'}
                        </span>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default FuelGauge;
