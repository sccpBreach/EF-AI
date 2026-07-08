# FC Mobile 2026 Bot Automation Engine

Engine automisasi bot untuk game FC Mobile 2026 menggunakan computer vision dan kontrol otomatis.

## Fitur Utama

- **Computer Vision**: Deteksi elemen game menggunakan OCR dan template matching
- **Automasi Tugas**: Automasi match, training, dan manajemen tim
- **Smart Decision Making**: AI untuk pengambilan keputusan dalam game
- **Multi-Platform Support**: Android emulator dan device fisik
- **Real-time Monitoring**: Dashboard monitoring status bot

## Struktur Proyek

```
fc_mobile_bot/
├── core/           # Engine inti
├── vision/         # Computer vision modules
├── controllers/    # Input controllers
├── tasks/          # Automated tasks
├── utils/          # Utility functions
├── config/         # Configuration files
└── main.py         # Entry point
```

## Requirements

- Python 3.8+
- OpenCV
- NumPy
- PyAutoGUI
- ADB (untuk Android control)

## Quick Start

```bash
cd fc_mobile_bot
pip install -r requirements.txt
python main.py
```

## Dokumentasi Lengkap

Lihat [USAGE.md](fc_mobile_bot/USAGE.md) untuk panduan lengkap.

## License

MIT License