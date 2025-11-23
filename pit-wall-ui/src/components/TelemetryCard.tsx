import { motion } from 'framer-motion';

interface TelemetryCardProps {
    title: string;
    value: string;
    unit?: string;
    accent: 'cyan' | 'magenta' | 'gold';
}

const TelemetryCard = ({ title, value, unit, accent }: TelemetryCardProps) => {
    const accentColors = {
        cyan: 'from-pit-cyan/20 to-pit-cyan/5 border-pit-cyan/30',
        magenta: 'from-pit-magenta/20 to-pit-magenta/5 border-pit-magenta/30',
        gold: 'from-pit-gold/20 to-pit-gold/5 border-pit-gold/30',
    };

    const textColors = {
        cyan: 'text-pit-cyan',
        magenta: 'text-pit-magenta',
        gold: 'text-pit-gold',
    };

    return (
        <motion.div
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ type: 'spring', stiffness: 200, damping: 20 }}
            className={`glass rounded-2xl p-6 bg-gradient-to-br ${accentColors[accent]} border`}
        >
            <div className="text-xs font-mono text-gray-400 mb-2">{title}</div>
            <div className="flex items-baseline gap-2">
                <motion.div
                    key={value}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className={`text-5xl font-bold font-mono ${textColors[accent]}`}
                >
                    {value}
                </motion.div>
                {unit && (
                    <div className="text-lg text-gray-500 font-mono">{unit}</div>
                )}
            </div>
        </motion.div>
    );
};

export default TelemetryCard;
