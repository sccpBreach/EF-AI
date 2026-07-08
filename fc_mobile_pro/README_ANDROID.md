# 🤖 FC Mobile Pro - Professional Android Bot

Bot automasi profesional untuk FC Mobile 2026 dengan fitur **human-like behavior** untuk meminimalkan risiko deteksi.

## ⚠️ Disclaimer Penting

> **PERINGATAN**: Penggunaan bot melanggar Terms of Service EA Sports. Gunakan dengan risiko sendiri. 
> - Hanya gunakan untuk grinding turnamen vs AI (bukan VS Player)
> - Gunakan akun sekunder, bukan akun utama
> - Batasi waktu penggunaan (max 2-3 jam/hari)
> - Selalu monitor bot saat berjalan

## ✨ Fitur Utama

### 🎮 Human-Like Behavior System
- **PlayerProfile**: Simulasi perilaku manusia dengan parameter:
  - `reaction_speed`: Kecepatan reaksi normal (bukan super cepat)
  - `error_rate`: Kemungkinan salah pencet (5-10% seperti manusia)
  - `fatigue_factor`: Semakin lama main, semakin lambat/sering salah
  - `aggression`: Gaya bermain yang bisa disesuaikan
  
### 🏃‍♂️ In-Game Automation
- Attacking: Shoot, pass, through ball, skill moves, sprint
- Defending: Tackle, press, jockey, switch player
- Situational awareness: Possession detection, ball tracking
- Event handling: Goal celebration skip, halftime/fulltime navigation

### 📱 Android Support (ADB)
- Screen capture via `adb screencap`
- Touch input via `adb shell input tap/swipe`
- Auto-detect device resolution
- Multi-device support

### 🛡️ Safety Features
- Randomized timing antara aksi (100-400ms delay)
- Intentional mistakes untuk tampak manusia
- Fatigue system (bot jadi "lelah" setelah beberapa jam)
- Variable APM (Actions Per Minute)

## 📦 Instalasi

### Prerequisites
1. **Python 3.8+**
2. **ADB (Android Debug Bridge)**
3. **Android device** dengan USB Debugging enabled

### Setup Android Device
```bash
# 1. Enable Developer Options
# Settings > About Phone > Tap "Build Number" 7x

# 2. Enable USB Debugging
# Settings > System > Developer Options > USB Debugging > ON

# 3. Connect device dan verify
adb devices

# Output harus menampilkan device ID Anda
# Example: emulator-5554    device
#          or
#          ABC123XYZ        device
```

### Install Dependencies
```bash
cd fc_mobile_pro
pip install -r requirements.txt
```

## 🚀 Cara Menggunakan

### Mode 1: Tournament Grinder (Recommended)
```bash
python examples/android_tournament_grind.py --matches 10 --device YOUR_DEVICE_ID
```

### Mode 2: Custom Script
```python
from fc_mobile_pro.controllers.input import InputController
from fc_mobile_pro.vision.capture import ScreenCapture
from fc_mobile_pro.vision.engine import VisionEngine
from fc_mobile_pro.tasks.match_task import MatchTask
from fc_mobile_pro.tasks.in_game_controller import PlayerProfile

# Setup
input_ctrl = InputController(mode="android", device_id="YOUR_DEVICE_ID")
screen_capture = ScreenCapture(method="adb")
vision = VisionEngine(screen_capture=screen_capture)

# Create human-like profile
profile = PlayerProfile(
    aggression=0.65,      # Tidak terlalu agresif
    reaction_speed=0.75,  # Reaksi normal
    error_rate=0.08,      # 8% kesalahan (manusiawi)
    play_style="balanced"
)

# Run match
match_task = MatchTask(
    input_controller=input_ctrl,
    vision_engine=vision,
    player_profile=profile
)

result = match_task.run_match()
print(f"Match completed: {result['status']}")
```

## ⚙️ Konfigurasi Player Profile

| Parameter | Range | Default | Deskripsi |
|-----------|-------|---------|-----------|
| `aggression` | 0.0-1.0 | 0.65 | Seberapa sering menyerang |
| `reaction_speed` | 0.0-1.0 | 0.75 | Kecepatan reaksi (rendah = lambat) |
| `error_rate` | 0.0-0.2 | 0.08 | Kemungkinan salah pencet |
| `fatigue_factor` | 0.0-0.5 | Auto | Otomatis bertambah seiring waktu |
| `play_style` | balanced/offensive/defensive | balanced | Gaya bermain |

### Contoh Profile Konservatif (Lebih Aman)
```python
safe_profile = PlayerProfile(
    aggression=0.55,      # Lebih pasif
    reaction_speed=0.65,  # Reaksi lebih lambat
    error_rate=0.10,      # Lebih sering salah (10%)
    play_style="defensive"
)
```

### Contoh Profile Agresif (Lebih Berisiko)
```python
aggro_profile = PlayerProfile(
    aggression=0.80,      # Sering attack
    reaction_speed=0.85,  # Reaksi cepat
    error_rate=0.03,      # Jarang salah (curiga!)
    play_style="offensive"
)
```

## 📊 Monitoring

Bot akan menampilkan statistik real-time:
```
✓ Match 1 completed!
  Duration: 185.3s
  Actions: 127
  Mistakes (human-like): 9
  APM: 41.2
  Fatigue Level: 2.5%
```

## 🔒 Tips Keamanan

1. **Jangan gunakan 24/7** - Manusia butuh istirahat
2. **Variasi jadwal** - Jangan main di jam yang sama setiap hari
3. **Gunakan error rate tinggi** - Minimal 8-10%
4. **Monitor log** - Cek jika ada pola yang terlalu sempurna
5. **Take breaks** - Hentikan bot setiap 1-2 jam
6. **Jangan rank up terlalu cepat** - Batasi max 10-15 matches/hari

## 🐛 Troubleshooting

### Device tidak terdeteksi
```bash
# Check USB connection
adb kill-server
adb start-server
adb devices

# Jika masih tidak muncul, coba:
# - Ganti kabel USB
# - Enable MTP mode
# - Revoke USB debugging authorizations
```

### Screen capture lambat
```bash
# Pastikan device tidak overheating
# Kurangi resolusi jika perlu
adb shell wm size 1280x720  # Lower resolution
```

### Bot melakukan aksi aneh
- Normal! Ini adalah intentional mistakes untuk tampak manusia
- Jika terlalu sering, turunkan `error_rate` di PlayerProfile

## 📁 Struktur Proyek

```
fc_mobile_pro/
├── controllers/      # Input control (ADB/Keyboard)
├── vision/           # Computer vision & screen capture
├── tasks/            # Automation tasks
│   ├── in_game_controller.py  # Core gameplay AI
│   ├── match_task.py          # Match automation
│   └── daily_tasks.py         # Daily quests
├── core/             # State management
├── utils/            # Helper functions
├── config/           # Configuration files
├── examples/         # Usage examples
│   └── android_tournament_grind.py
└── main.py           # Entry point
```

## 📝 License

Educational purposes only. Use at your own risk.

## 🙏 Credits

Developed for research and educational purposes in game automation and computer vision.
