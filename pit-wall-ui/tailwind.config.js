/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                'pit-dark': '#0A0A0A',
                'pit-dark-lighter': '#141414',
                'pit-cyan': '#00D9FF',
                'pit-magenta': '#FF00FF',
                'pit-gold': '#FFD700',
                'pit-red': '#FF0055',
                'pit-green': '#00FF88',
            },
            fontFamily: {
                'mono': ['"JetBrains Mono"', 'Consolas', 'monospace'],
                'sans': ['Inter', 'system-ui', 'sans-serif'],
            },
            backdropBlur: {
                'glass': '20px',
            },
            animation: {
                'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
                'glow': 'glow 2s ease-in-out infinite',
            },
            keyframes: {
                glow: {
                    '0%, 100%': { opacity: '1' },
                    '50%': { opacity: '0.5' },
                },
            },
        },
    },
    plugins: [],
}
