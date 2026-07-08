# FC Mobile Pro - Professional Game Automation Engine

Bot automasi profesional untuk game FC Mobile 2026 dengan fitur computer vision canggih, multi-platform support, dan sistem task yang dapat diperluas.

## 🚀 Fitur Utama

### Computer Vision
- **Template Matching** - Deteksi UI elements dengan akurasi tinggi
- **YOLO Object Detection** - Deteksi objek real-time menggunakan deep learning
- **OCR (Optical Character Recognition)** - Membaca teks dari layar game
- **Multi-engine Support** - Kombinasi beberapa engine vision untuk hasil optimal

### Input Control
- **PC Mode** - Kontrol keyboard/mouse untuk emulator (LDPlayer, BlueStacks, dll)
- **Android Mode** - Kontrol via ADB untuk device fisik
- **Macro Recording** - Rekam dan putar ulang aksi
- **Human-like Behavior** - Randomisasi untuk menghindari deteksi bot

### Core Engine
- **Async Architecture** - Performa tinggi dengan asyncio
- **State Management** - Manajemen state bot yang robust
- **Performance Monitoring** - Tracking FPS, reaction time, resource usage
- **Error Handling** - Recovery otomatis dari error
- **Event System** - Sistem event untuk ekstensibilitas

### Task System
- **Match Automation** - Otomatisasi pertandingan penuh
- **Daily Quests** - Penyelesaian tugas harian otomatis
- **Menu Navigation** - Navigasi menu berbasis vision
- **Custom Tasks** - Mudah membuat task custom

## 📁 Struktur Proyek

```
fc_mobile_pro/
├── core/               # Engine utama bot
│   ├── __init__.py
│   └── engine.py       # FCMobileBot class
├── strategy/           # AI strategies (TODO)
├── vision/             # Computer vision modules
│   ├── __init__.py
│   ├── engine.py       # Vision engines (template, YOLO, OCR)
│   └── capture.py      # Screen capture (PC & Android)
├── controllers/        # Input controllers
│   ├── __init__.py
│   └── input.py        # PC & Android input handling
├── utils/              # Utility functions
│   ├── __init__.py
│   ├── logger.py       # Professional logging
│   └── performance.py  # Performance monitoring
├── config/             # Configuration management
│   ├── __init__.py
│   ├── models.py       # Pydantic config models
│   └── manager.py      # Config loader/saver
├── data/
│   └── templates/      # Template images untuk matching
├── logs/               # Log files (auto-generated)
├── config/
│   └── bot_config.yaml # Configuration file (auto-generated)
├── main.py             # Entry point
└── requirements.txt    # Dependencies
```

## 🛠️ Instalasi

### Prerequisites
- Python 3.8+
- pip package manager

### Langkah Instalasi

1. **Clone atau download project**
```bash
cd fc_mobile_pro
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Untuk Android mode (opsional)**
```bash
# Pastikan ADB sudah terinstall dan device terhubung
adb devices
```

4. **Untuk YOLO detection (opsional)**
```bash
# Install ultralytics untuk YOLOv8
pip install ultralytics
```

5. **Untuk OCR (opsional)**
```bash
# Install easyocr
pip install easyocr
```

## 🚀 Cara Menggunakan

### Basic Usage

```bash
# Run dengan konfigurasi default (PC mode)
python main.py

# Run dengan task spesifik
python main.py -t match -n 10

# Run untuk Android device
python main.py --mode android --device <DEVICE_ID>

# Run dengan window title spesifik (emulator)
python main.py --window "LDPlayer"

# Verbose logging
python main.py -v
```

### Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `-c, --config` | Config file path | `config/bot_config.yaml` |
| `-t, --task` | Task to run | `match` |
| `-n, --iterations` | Number of iterations | `1` |
| `--mode` | Input mode (pc/android) | `pc` |
| `--device` | ADB device ID | - |
| `--window` | Window title | - |
| `-v, --verbose` | Verbose logging | False |

### Programmatic Usage

```python
import asyncio
from fc_mobile_pro.core import FCMobileBot
from fc_mobile_pro.config import BotConfig

async def main():
    # Create configuration
    config = BotConfig(
        input_mode="pc",
        gameplay={
            "aggression": 0.75,
            "use_skill_moves": True
        }
    )
    
    # Create and initialize bot
    bot = FCMobileBot(config)
    await bot.initialize()
    
    # Start automation
    stats = await bot.start(task_name="match", iterations=5)
    
    # Print statistics
    print(stats.to_dict())

asyncio.run(main())
```

## ⚙️ Konfigurasi

File konfigurasi YAML akan dibuat otomatis di `config/bot_config.yaml`:

```yaml
input_mode: pc
vision:
  template_match_threshold: 0.75
  ocr_lang: en
  use_gpu: true
  screen_capture_fps: 30
  custom_templates_dir: data/templates
gameplay:
  aggression: 0.75
  pass_frequency: 0.65
  shoot_threshold: 0.75
  use_skill_moves: true
  auto_sprint: true
  defensive_pressure: 0.5
tasks:
  enabled_tasks:
    - match
    - daily_quests
  match_count: 10
  auto_repair: true
  stop_on_error: false
logging:
  level: INFO
  file_output: true
  log_dir: logs
```

## 📊 Monitoring

Bot menyediakan monitoring real-time:

- **FPS** - Frame rate screen capture
- **Reaction Time** - Waktu respons rata-rata
- **Actions/Minute** - Aksi per menit
- **Memory Usage** - Penggunaan RAM
- **CPU Usage** - Penggunaan CPU
- **Win Rate** - Persentase kemenangan
- **Error Count** - Jumlah error

Log disimpan di folder `logs/` dengan rotation otomatis.

## 🔧 Menambah Template Custom

1. Screenshot elemen UI yang ingin dideteksi
2. Crop menjadi image kecil (PNG)
3. Simpan di `data/templates/` dengan nama deskriptif
4. Bot akan otomatis load template saat startup

Contoh template names:
- `match_button.png`
- `home_icon.png`
- `stamina_bar.png`
- `goal_celebration.png`

## 🛡️ Best Practices

1. **Gunakan threshold yang tepat** - Jangan terlalu rendah (false positive) atau terlalu tinggi (miss detection)
2. **Monitor resource usage** - Bot menggunakan CPU/GPU untuk vision processing
3. **Test dulu dengan iterations kecil** - Pastikan konfigurasi benar sebelum run panjang
4. **Backup config** - Simpan konfigurasi yang sudah ditune
5. **Perhatikan ToS game** - Gunakan dengan risiko sendiri

## 📝 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create feature branch
3. Make changes
4. Submit pull request

## ⚠️ Disclaimer

Bot ini dibuat untuk tujuan edukasi dan penelitian. Penggunaan untuk cheating dalam game online mungkin melanggar Terms of Service game. Gunakan dengan risiko sendiri dan bertanggung jawab.
