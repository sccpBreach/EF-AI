# Panduan Penggunaan FC Mobile Bot

## Instalasi

### 1. Install Dependencies

```bash
cd fc_mobile_bot
pip install -r requirements.txt
```

### 2. Install Tesseract OCR (Optional, untuk fitur OCR)

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download dari: https://github.com/UB-Mannheim/tesseract/wiki

**macOS:**
```bash
brew install tesseract
```

### 3. Setup ADB (Untuk Android Device)

Download Android SDK Platform Tools dari:
https://developer.android.com/studio/releases/platform-tools

## Cara Menggunakan

### Mode Dasar

```bash
python main.py
```

### Dengan Config File Custom

```bash
python main.py -c path/to/config.yaml
```

### Lihat Version

```bash
python main.py --version
```

## Struktur Project

```
fc_mobile_bot/
├── core/              # Engine inti
│   ├── engine.py      # Core engine & state management
│   └── __init__.py
├── vision/            # Computer vision
│   ├── screen_capture.py    # Screenshot handler
│   ├── template_matcher.py  # UI element detection
│   ├── ocr_handler.py       # Text recognition
│   └── __init__.py
├── controllers/       # Input control
│   ├── input_controller.py  # Touch/keyboard control
│   └── __init__.py
├── tasks/             # Automated tasks
│   ├── base_task.py         # Base task class
│   ├── match_task.py        # Match automation
│   ├── daily_tasks.py       # Daily objectives
│   └── __init__.py
├── config/            # Configuration
│   ├── config_handler.py    # Config loader
│   ├── default_config.yaml  # Default settings
│   └── __init__.py
├── utils/             # Utilities
│   ├── logger.py            # Logging setup
│   └── __init__.py
├── main.py            # Entry point
├── requirements.txt   # Python dependencies
└── README.md          # Dokumentasi
```

## Fitur Utama

### 1. Computer Vision
- **Template Matching**: Deteksi UI elements menggunakan image templates
- **OCR**: Baca text dari game (score, coins, gems, dll)
- **Screen Capture**: Ambil screenshot dengan region spesifik

### 2. Input Control
- **PC Mode**: Kontrol via keyboard/mouse untuk emulator
- **Android Mode**: Kontrol via ADB untuk device fisik
- **Actions**: Click, swipe, scroll, keyboard input

### 3. Automated Tasks
- **Match Automation**: Auto play VS Attack, Head to Head, Event matches
- **In-Game Controller**: Automasi gameplay saat pertandingan berlangsung
  - Deteksi situasi: possession, defending, corner kick, free kick
  - Aksi otomatis: pass, shoot, tackle, skill moves, sprint
  - Set pieces: corner kicks, free kicks
  - Human-like reaction delays
- **Daily Tasks**: Complete daily objectives dan claim rewards
- **Custom Tasks**: Buat task custom sendiri

### 4. Configuration
- YAML-based configuration
- Easy customization untuk semua aspek bot
- Runtime config updates

## Contoh Penggunaan Programmatic

### Basic Bot Usage

```python
from fc_mobile_bot import CoreEngine, ConfigHandler, ScreenCapture, InputController

# Load config
config = ConfigHandler('config.yaml')

# Initialize components
engine = CoreEngine(config.get_all())
screen = ScreenCapture()
controller = InputController(mode='pc')

# Start bot
engine.start()

# Capture screen
screenshot = screen.capture()

# Execute tasks
# ... custom logic here

# Stop bot
engine.stop()
```

### In-Game Match Automation

```python
from fc_mobile_bot.vision import ScreenCapture, TemplateMatcher
from fc_mobile_bot.controllers import InputController
from fc_mobile_bot.tasks import InGameController
import time

# Setup components
screen_capture = ScreenCapture()
template_matcher = TemplateMatcher(threshold=0.75)
input_controller = InputController(mode='pc')

# Create vision engine wrapper
class VisionEngine:
    def __init__(self):
        self.screen_capture = screen_capture
        self.template_matcher = template_matcher

vision_engine = VisionEngine()

# Create in-game controller dengan konfigurasi
config = {
    "aggression": 0.75,
    "pass_frequency": 0.65,
    "shoot_when_chance": 0.75,
    "use_skill_moves": True,
    "auto_sprint": True,
}

controller = InGameController(
    input_controller=input_controller,
    vision_engine=vision_engine,
    config=config
)

# Start match automation
controller.start_match()

try:
    while True:
        # Capture screen
        screen = screen_capture.capture()
        
        # Update controller (detect & act)
        controller.update(screen)
        
        time.sleep(0.033)  # ~30 FPS
except KeyboardInterrupt:
    controller.stop_match()

# Get statistics
stats = controller.get_statistics()
print(f"Total actions: {stats['total_actions']}")
print(f"Shots: {stats['actions']['shoot']}")
print(f"Passes: {stats['actions']['pass']}")
```

## Konfigurasi

Edit `config/default_config.yaml` untuk customize:

```yaml
vision:
  template_threshold: 0.85  # Confidence threshold untuk matching
  
controller:
  mode: "pc"  # pc atau android
  
tasks:
  match_type: "vs_attack"  # Jenis match
  use_boosters: false     # Gunakan boosters
```

## Troubleshooting

### Bot tidak start
- Pastikan semua dependencies terinstall
- Check log file untuk error details
- Verify config file syntax

### Template matching tidak akurat
- Adjust `template_threshold` di config
- Update template images dengan screenshot terbaru
- Pastikan resolusi screen sesuai

### OCR tidak berfungsi
- Install Tesseract OCR
- Set correct language code di config
- Check image quality/preprocessing

## Development

### Menambah Task Baru

1. Extend `BaseTask` class:
```python
from fc_mobile_bot.tasks.base_task import BaseTask

class MyCustomTask(BaseTask):
    def execute(self) -> bool:
        # Your task logic here
        return True
    
    def get_name(self) -> str:
        return "MyCustomTask"
```

2. Register task di engine

### Menambah Template Baru

```python
from fc_mobile_bot.vision.template_matcher import TemplateMatcher

matcher = TemplateMatcher()
matcher.load_template("button_start", "templates/start_button.png")

# Use in matching
result = matcher.match(screen, "button_start")
if result:
    print(f"Found at: {result['location']}")
```

## License

MIT License - See LICENSE file for details

## Disclaimer

Bot ini dibuat untuk tujuan edukasi dan testing. 
Gunakan dengan risiko sendiri. Patuhi Terms of Service game.
