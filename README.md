# Strategist.AI v2.0 🏎️💨

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![React](https://img.shields.io/badge/React-18.3-61DAFB.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.121-009688.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**A real-time, intelligent Race Engineer system for Formula 1 and Sim Racing.**

Strategist.AI is not just a dashboard - it's a **cognitive teammate** that listens to your voice, analyzes telemetry in real-time, and provides strategic advice to help you win races.

---

## 🚀 Features

### ✅ Real-Time Telemetry Analysis
- **UDP Data Ingestion:** Receives and decodes F1 23/24 telemetry at 20Hz
- **Fuel Strategy:** Tracks consumption, calculates race fuel range
- **Tire Strategy:** Wear prediction, degradation analysis, optimal pit windows
- **Race Context:** Tracks position, gaps, opponent pace

### ✅ The Pit Wall - Modern Web Dashboard
- **Dark Glassmorphism UI:** Stunning, futuristic interface with blur effects
- **Live Telemetry Cards:** Session info, position, speed
- **Circular Fuel Gauge:** Dynamic colors (Green→Gold→Red) based on fuel state
- **4-Tire Wear Visualization:** SVG tire representation with color-coded wear
- **Real-Time WebSocket:** <50ms latency from car to UI

### ✅ Voice Interface (Two-Way Communication)
**Output (TTS):**
- Priority-based audio (Critical overrides cooldown)
- Automatic strategy advice ("Gap closing, prepare to defend")
- Incident alerts ("Safety car deployed!")

**Input (Speech Recognition):**
- **Offline Vosk Model:** <100ms latency, privacy-friendly
- **Wake Word Detection:** "Engineer" or "Strategist" (fuzzy matching)
- **7+ Voice Commands:**
  - "How are my tires?" → Tire wear status
  - "Fuel status?" → Remaining fuel + laps left
  - "Gap to car ahead?" → Real-time gap
  - "Should I pit?" → Strategic recommendation
  - "Box this lap" → Acknowledgment

### ✅ Advanced Strategic Intelligence
- **Opponent Profiling:** Tracks lap times & sector performance of rivals
- **Weather Strategy:** Rain detection, optimal tire strategy
- **Undercut/Overcut Detection:** Alerts for strategic opportunities
- **Incident Awareness:** Safety car, yellow flags with CRITICAL priority

---

## 📦 Installation

### Prerequisites
- Python 3.11+
- Node.js 18+
- F1 23 or F1 24 (with UDP telemetry enabled)
- Microphone (for voice input)

### 1. Clone Repository
```bash
git clone <repo-url>
cd StrategistAI
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Download Vosk Model (for voice input)
The model is automatically downloaded during first run, or manually:
```bash
cd voice
# Model: vosk-model-small-en-us-0.15 (40MB)
```

### 4. Install Frontend Dependencies
```bash
cd pit-wall-ui
npm install
```

---

## 🎮 Quick Start

### Run the Complete System
```bash
# Terminal 1: Telemetry Listener
python telemetry_listener.py

# Terminal 2: FastAPI WebSocket Server
uvicorn api.main:app --host 127.0.0.1 --port 8000

# Terminal 3: Pit Wall UI
cd pit-wall-ui
npm run dev
```

**Access Dashboard:** Open `http://localhost:5174` in your browser.

### Test with Mock Data (No Game Required)
```bash
python mock_sender.py
```
This simulates race data for testing the UI and system.

### Enable F1 Game Telemetry
1. Launch F1 23/24
2. **Settings → Telemetry Settings**
3. **UDP Telemetry:** ON
4. **Port:** 20777
5. Start a race - Strategist.AI will automatically connect!

---

## 🗣️ Voice Commands

**Wake Word:** Say "Engineer" or "Strategist" before any command.

| Command | Response |
|---------|----------|
| "Engineer, how are my tires?" | "Fronts at 60%, Rears at 55%" |
| "Engineer, fuel status?" | "18 kilograms remaining for 12 laps" |
| "Engineer, gap to car ahead?" | "Gap ahead is 2.1 seconds" |
| "Engineer, gap to car behind?" | "Verstappen is 1.5 seconds behind" |
| "Engineer, what's my position?" | "You are in position 3" |
| "Engineer, should I pit?" | "No, tires at 65%, stay out" |
| "Engineer, box this lap" | "Copy, box this lap" |

**Latency:** <500ms from voice to response 🚀

---

## 🏗️ Architecture

```
┌──────────────────┐
│  F1 23/24 GAME   │
│  UDP Port 20777  │
└────────┬─────────┘
         │ Telemetry Packets (20Hz)
         ▼
┌──────────────────┐      ┌─────────────────┐
│ Telemetry        │◄─────│  Mock Sender    │ (Testing)
│ Listener         │      └─────────────────┘
└────────┬─────────┘
         │
         ▼
┌──────────────────────────────────────────┐
│           RACE ENGINEER                   │
│  ┌────────────┐  ┌────────────────────┐  │
│  │ Fuel       │  │ Tire Strategy      │  │
│  │ Strategy   │  │ (Wear Prediction)  │  │
│  └────────────┘  └────────────────────┘  │
│  ┌────────────┐  ┌────────────────────┐  │
│  │ Pit        │  │ Opponent Profiler  │  │
│  │ Strategy   │  │ (Lap Times)        │  │
│  └────────────┘  └────────────────────┘  │
│  ┌────────────┐  ┌────────────────────┐  │
│  │ Weather    │  │ Race Context       │  │
│  │ Strategy   │  │ (Gaps, Position)   │  │
│  └────────────┘  └────────────────────┘  │
└──────┬────────────────────────┬──────────┘
       │                        │
       │ (Voice Output)         │ (WebSocket)
       ▼                        ▼
┌──────────────┐        ┌──────────────────┐
│ Audio        │        │  FastAPI Server  │
│ Manager      │        │  (Port 8000)     │
│ (pyttsx3)    │        └────────┬─────────┘
└──────────────┘                 │
                                 │ WebSocket
       ┌─────────────────────────┘
       │
       ▼
┌──────────────────────────────────┐
│     PIT WALL UI (React)          │
│  ┌────────────────────────────┐  │
│  │ Telemetry Cards            │  │
│  │ (Lap, Position, Speed)     │  │
│  ├────────────────────────────┤  │
│  │ Circular Fuel Gauge        │  │
│  │ (Dynamic Colors)           │  │
│  ├────────────────────────────┤  │
│  │ 4-Tire Wear Indicators     │  │
│  │ (SVG Visualization)        │  │
│  ├────────────────────────────┤  │
│  │ Race Context               │  │
│  │ (Gaps, Incidents)          │  │
│  └────────────────────────────┘  │
│  http://localhost:5174           │
└──────────────────────────────────┘

       ┌─────────────────────────┐
       │   VOICE INPUT SYSTEM    │
       │  ┌──────────────────┐   │
       │  │ Microphone       │   │
       │  │ (PyAudio)        │   │
       │  └────────┬─────────┘   │
       │           │              │
       │           ▼              │
       │  ┌──────────────────┐   │
       │  │ Speech           │   │
       │  │ Recognizer       │   │
       │  │ (Vosk Offline)   │   │
       │  └────────┬─────────┘   │
       │           │              │
       │           ▼              │
       │  ┌──────────────────┐   │
       │  │ Wake Word        │   │
       │  │ Detector         │   │
       │  │ ("Engineer")     │   │
       │  └────────┬─────────┘   │
       │           │              │
       │           ▼              │
       │  ┌──────────────────┐   │
       │  │ Intent Parser    │   │
       │  │ (Regex Matching) │   │
       │  └────────┬─────────┘   │
       │           │              │
       │           ▼              │
       │  ┌──────────────────┐   │
       │  │ Command Handler  │   │
       │  │ (Race Engineer)  │   │
       │  └──────────────────┘   │
       └─────────────────────────┘
```

---

## 📁 Project Structure

```
StrategistAI/
├── telemetry_listener.py      # UDP telemetry receiver
├── race_engineer.py            # Core analysis engine
├── state_manager.py            # Race state tracking
├── audio_manager.py            # Voice output (TTS)
├── voice_engine.py             # pyttsx3 integration
├── mock_sender.py              # Test data generator
│
├── strategies/
│   ├── fuel.py                 # Fuel strategy
│   ├── tires.py                # Tire strategy
│   ├── pit_strategy.py         # Undercut/overcut logic
│   ├── race_context.py         # Position, gaps
│   ├── opponent_profiler.py    # Lap time tracking
│   └── weather_strategy.py     # Rain detection
│
├── voice/
│   ├── speech_recognizer.py   # Vosk integration
│   ├── wake_word_detector.py  # "Engineer" detection
│   └── intent_parser.py        # Command parsing
│
├── api/
│   ├── main.py                 # FastAPI server
│   ├── stream_manager.py       # WebSocket manager
│   └── telemetry_stream.py     # Data serialization
│
├── pit-wall-ui/                # React Frontend
│   ├── src/
│   │   ├── App.tsx             # Main app
│   │   ├── components/
│   │   │   ├── TelemetryCard.tsx
│   │   │   ├── FuelGauge.tsx
│   │   │   └── TireIndicator.tsx
│   │   └── hooks/
│   │       └── useWebSocket.ts
│   ├── tailwind.config.js      # Custom colors
│   └── package.json
│
└── tests/                      # Unit tests
    ├── test_fuel_strategy.py
    ├── test_tire_strategy.py
    ├── test_audio_manager.py
    └── test_pit_strategy.py
```

---

## 🧪 Testing

### Run Unit Tests
```bash
python -m pytest tests/
```

**Test Coverage:**
- ✅ Fuel strategy (consumption tracking)
- ✅ Tire strategy (wear prediction)
- ✅ Audio manager (priority system, cooldown)
- ✅ Pit strategy (undercut detection)

**Total Tests:** 11 ✅ All Passing

### End-to-End Testing
```bash
# Run mock sender
python mock_sender.py

# Observe:
# 1. Console logs (fuel warnings, tire alerts)
# 2. Audio announcements (TTS)
# 3. UI updates (http://localhost:5174)
```

---

## 🎨 UI Design

**Color Palette:**
- **Background:** `#0A0A0A` (Deep Charcoal)
- **Fuel Accent:** `#00D9FF` (Cyan)
- **Tire Accent:** `#FF00FF` (Magenta)
- **Strategy Accent:** `#FFD700` (Gold)

**Typography:**
- **Data:** JetBrains Mono (monospace)
- **Headers:** Inter (sans-serif)

**Effects:**
- Glassmorphism (backdrop-blur)
- Smooth Framer Motion animations
- Gradient text for headers

---

## 🔧 Configuration

### Audio
Edit `audio_manager.py`:
```python
cooldown_seconds=5.0  # Time between announcements
```

### Voice Recognition
Edit `voice/wake_word_detector.py`:
```python
wake_words = ["engineer", "strategist"]  # Add custom wake words
threshold = 0.7  # Similarity threshold (0.0 - 1.0)
```

### Strategy Parameters
Edit `strategies/pit_strategy.py`:
```python
pit_stop_time_loss = 20  # Pit stop time (seconds)
undercut_gap_threshold = 2.5  # Gap for undercut opportunity
```

---

## 📊 Performance

| Metric | Value |
|--------|-------|
| **Telemetry Latency** | <50ms (UDP to Processing) |
| **UI Update Rate** | 20Hz (WebSocket streaming) |
| **Voice Recognition Latency** | <100ms (Vosk offline) |
| **Voice Response Time** | <500ms (Speech → TTS) |
| **Memory Usage** | ~150MB (Python + React) |
| **CPU Usage** | <5% (idle), <15% (active race) |

---

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Submit a pull request

---

## 📄 License

MIT License - See LICENSE file

---

## 🙏 Acknowledgments

- **F1 Telemetry Library:** `f1-23-telemetry` by GitHub contributors
- **Speech Recognition:** Vosk by Alpha Cephei
- **UI Inspiration:** Modern F1 broadcast graphics

---

## 📞 Support

- **Issues:** GitHub Issues
- **Discussions:** GitHub Discussions
- **Email:** [your-email]

---

**Built with ❤️ for F1 and Sim Racing enthusiasts.**

*"From raw data to intelligent strategy in <100ms."* 🏎️💨
