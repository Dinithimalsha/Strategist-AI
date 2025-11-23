import { motion } from 'framer-motion';

interface TireIndicatorProps {
    tires: {
        FL: number;
        FR: number;
        RL: number;
        RR: number;
    };
}

const TireIndicator = ({ tires }: TireIndicatorProps) => {
    const getTireColor = (wear: number) => {
        if (wear < 30) return 'from-pit-green to-pit-green/50';
        if (wear < 60) return 'from-pit-gold to-pit-gold/50';
        return 'from-pit-red to-pit-red/50';
    };

    const getTireTextColor = (wear: number) => {
        if (wear < 30) return 'text-pit-green';
        if (wear < 60) return 'text-pit-gold';
        return 'text-pit-red';
    };

    const TireCard = ({ wear, position }: { wear: number; position: string }) => (
        <motion.div
            initial={{ scale: 0.8, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ type: 'spring', stiffness: 300, damping: 25 }}
            className={`glass rounded-xl p-6 bg-gradient-to-br ${getTireColor(wear)}`}
        >
            <div className="text-xs text-gray-400 mb-2 font-mono">{position}</div>
            <div className="relative">
                <svg className="w-full h-24" viewBox="0 0 100 100">
                    {/* Tire Shape */}
                    <rect x="20" y="10" width="60" height="80" rx="8" fill="rgba(0,0,0,0.3)" />
                    <rect x="25" y="15" width="50" height="70" rx="6" fill="rgba(0,0,0,0.5)" />

                    {/* Wear Indicator */}
                    <motion.rect
                        x="30"
                        y="20"
                        width="40"
                        height={60 * (wear / 100)}
                        rx="4"
                        fill="url(#tirewear)"
                        initial={{ height: 0 }}
                        animate={{ height: 60 * (wear / 100) }}
                        transition={{ duration: 0.5 }}
                    />

                    <defs>
                        <linearGradient id="tirewear" x1="0%" y1="0%" x2="0%" y2="100%">
                            <stop offset="0%" stopColor={wear < 30 ? '#00FF88' : wear < 60 ? '#FFD700' : '#FF0055'} />
                            <stop offset="100%" stopColor={wear < 30 ? '#00D9FF' : wear < 60 ? '#FF8800' : '#FF0000'} />
                        </linearGradient>
                    </defs>
                </svg>
            </div>
            <div className={`text-3xl font-bold font-mono text-center ${getTireTextColor(wear)}`}>
                {Math.round(wear)}%
            </div>
        </motion.div>
    );

    return (
        <div className="glass-magenta rounded-2xl p-6">
            <h3 className="text-sm font-mono text-pit-magenta mb-6">TIRE WEAR</h3>
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
                <TireCard wear={tires.FL} position="FRONT LEFT" />
                <TireCard wear={tires.FR} position="FRONT RIGHT" />
                <TireCard wear={tires.RL} position="REAR LEFT" />
                <TireCard wear={tires.RR} position="REAR RIGHT" />
            </div>
        </div>
    );
};

export default TireIndicator;
