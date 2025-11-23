# Strategist.AI - Pit Wall UI Setup Guide

## Quick Start

The Pit Wall UI is a modern, dark glassmorphism dashboard for real-time race telemetry visualization.

### Prerequisites
- Node.js 18+ installed
- FastAPI backend running on `http://localhost:8000`
- Telemetry listener actively receiving data

### Installation & Running

```bash
# Navigate to the UI directory
cd pit-wall-ui

# Install dependencies (only needed once)
npm install

# Start the development server
npm run dev
```

The UI will be available at: **http://localhost:5173**

## Features

### 🎨 Modern Design
- **Dark Glassmorphism**: Translucent panels with blur effects
- **Neon Accents**: Cyan (Fuel), Magenta (Tires), Gold (Strategy)
- **Smooth Animations**: Framer Motion powered transitions

### 📊 Live Telemetry Cards
- **Session Info**: Current lap / Total laps
- **Position**: Your current position in the race
- **Speed**: Real-time speed in KM/H
- **Race Context**: Gap to car ahead/behind

### ⛽ Fuel Gauge
- Circular progress indicator with dynamic colors:
  - Green: >50% fuel
  - Gold: 25-50% fuel
  - Red: <25% fuel (CRITICAL)
- Real-time fuel remaining (kg)
- Estimated laps remaining
- Average consumption per lap

### 🛞 Tire Indicator
- Visual SVG tire representation for all 4 tires (FL, FR, RL, RR)
- Color-coded wear levels:
  - Green: <30% wear (Fresh)
  - Gold: 30-60% wear (Degrading)
  - Red: >60% wear (Critical)
- Animated wear progression

### 🔌 WebSocket Integration
- Auto-connects to `ws://localhost:8000/ws`
- Auto-reconnect on connection loss (3-second delay)
- Live connection status indicator
- Real-time data streaming at 20Hz

## Tech Stack

- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **Animations**: Framer Motion
- **Charts**: Recharts (for future timeline)

## Customization

### Colors
Edit `tailwind.config.js` to change accent colors:
```js
colors: {
  'pit-cyan': '#00D9FF',    // Fuel accent
  'pit-magenta': '#FF00FF', // Tire accent
  'pit-gold': '#FFD700',    // Strategy accent
}
```

### Fonts
Fonts are loaded from Google Fonts in `index.html`:
- **Inter**: UI text (headings, labels)
- **JetBrains Mono**: Data displays (numbers, telemetry)

## Troubleshooting

### "Waiting for Telemetry..."
- Ensure FastAPI server is running: `uvicorn api.main:app --host 127.0.0.1 --port 8000`
- Ensure telemetry listener is running: `python telemetry_listener.py`
- Check browser console for WebSocket errors

### WebSocket Connection Failed
- Verify backend is running on port 8000
- Check CORS settings in `api/main.py`
- Ensure firewall isn't blocking localhost connections

### Build for Production
```bash
npm run build
npm run preview
```

Production build will be in `dist/` directory.

## Screenshots

The UI features:
- Animated gradient header with "STRATEGIST.AI" branding
- Live connection status (green pulse = connected)
- Grid layout responsive to screen size
- Smooth number transitions using Framer Motion
- Glassmorphic panels with backdrop blur

---

**Enjoy the most stunning F1 telemetry dashboard! 🏎️💨**
