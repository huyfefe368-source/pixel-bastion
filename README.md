# Pixel Bastion

Game 2D top-down bắn zombie theo wave, làm bằng **Godot 4.7.2** (renderer Compatibility, GDScript), xuất Android APK + iOS IPA chưa ký qua GitHub Actions. Đặc tả đầy đủ: [`docs/SPEC.md`](docs/SPEC.md). Quyết định triển khai khi spec im lặng: [`docs/DECISIONS.md`](docs/DECISIONS.md). Nguồn/giấy phép asset: [`ASSETS.md`](ASSETS.md).

## Mở project

1. Cài Godot **4.7.2** stable (đúng phiên bản ghim, kèm export templates cùng phiên bản).
2. Mở Godot → Import → chọn `game/project.godot`.
3. Chạy scene chính `game/scenes/boot/Boot.tscn` (hiện "PIXEL BASTION" + phiên bản, rồi vào trận M1). Điều khiển: joystick nổi nửa trái / WASD di chuyển, tự ngắm + tự bắn mặc định (F hoặc nút AUTO để tắt), kéo nửa phải hoặc giữ chuột phải để ngắm tay, Shift/Space hoặc nút DASH để lướt, Esc/P tạm dừng, R chơi lại khi chết.

Viewport logic 640×360, stretch `viewport`, landscape.

## Build bằng GitHub Actions (cách chính)

Mỗi push lên `main`/PR chạy 3 workflow:

| Workflow | Việc | Artifact |
|---|---|---|
| `.github/workflows/ci.yml` | import project, chạy GDScript tests, kiểm tra art (palette/alpha), kiểm tra khung dữ liệu | — |
| `.github/workflows/android.yml` | xuất APK debug arm64 (APK release nếu có secret keystore, xem mục 19.2 của spec) | `PixelBastion-debug.apk` |
| `.github/workflows/ios.yml` | xuất Xcode project rồi build `.app` không ký, đóng gói IPA | `PixelBastion-unsigned.ipa` |

Tag `v*` (vd `v0.0.1`) tạo GitHub Release đính kèm APK + IPA.

## Build thủ công

Cài export templates 4.7.2, rồi:

```bash
# Android debug APK (cần JDK 17 + debug keystore qua biến môi trường
# GODOT_ANDROID_KEYSTORE_DEBUG_PATH/USER/PASSWORD)
godot --headless --path game --export-debug "Android" ../build/PixelBastion-debug.apk

# iOS: xuất Xcode project (chỉ trên macOS có Xcode), build không ký
godot --headless --path game --export-release "iOS" ../build/ios/PixelBastion.ipa
# rồi xcodebuild với CODE_SIGNING_ALLOWED=NO như trong ios.yml
```

## Cài đặt

- **Android:** tải `PixelBastion-debug.apk`, cho phép cài từ nguồn không rõ, mở file để cài.
- **iOS (IPA chưa ký):** tự ký bằng Sideloadly/AltStore (cần Apple ID) hoặc TrollStore nếu máy hỗ trợ, hoặc ký bằng tài khoản Apple Developer. IPA chưa ký không cài trực tiếp được.

## Server (từ M8)

Server online Node.js 20 + TypeScript nằm ở `server/` (chưa triển khai ở M0). Kế hoạch triển khai trên hosting Node dùng chung: spec mục 20.7. Chưa có lệnh deploy ở milestone này.

## Tiến độ milestone

- [x] M0 (phần local): repo, cấu trúc thư mục, Boot scene, font, tools khung, 3 workflow CI. Nghiệm thu đầy đủ cần repo GitHub + 3 workflow xanh + artifact APK/IPA + tag `v0.0.1` tạo Release.
- [x] M1: lõi chiến đấu — sim tất định 30 Hz (fixed-point Q16.16, xorshift32, hash FNV-1a, flow field), Xạ Thủ + pistol g101 (32 góc), zombie z01, joystick/WASD, auto-aim/auto-fire + ngắm tay, dash, HUD; art sinh bằng code; test unit + test vector + bot chơi 3 phút. Ảnh: `docs/screens/m1-combat.png`, `docs/screens/m1-assets.png`, GIF animation `docs/screens/m1-anim.gif`. Art overhaul: sprite 48px chi tiết, đi 8 khung/hướng, props + particles + HUD phân đoạn.
- [ ] M2: wave, zombie, elite, boss đầu
- [ ] M3: súng, nguyên tố, vật phẩm, BUY
- [ ] M4: 14 class
- [ ] M5: meta offline
- [ ] M6–M7: đầy nội dung
- [ ] M8–M10: online/co-op
- [ ] M11: hoàn thiện

## Test / bot / ảnh chụp (M1)

```bash
GODOT=~/workspace/tools/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
$GODOT --headless --path game --import
$GODOT --headless --path game --script res://tests/test_runner.gd
$GODOT --headless --path game --script $PWD/tools/sim_bot/bot.gd
python3 tools/art/build_m1_assets.py && python3 tools/art/validate.py game/assets
xvfb-run -a $GODOT --path game res://scenes/match/Match.tscn -- \
  --screenshot=$PWD/docs/screens/m1-combat.png --ticks=4800
# GIF preview: chụp 90 frame bot rồi ghép bằng Pillow
mkdir -p /tmp/pb_seq
xvfb-run -a $GODOT --path game res://scenes/match/Match.tscn -- \
  --sequence=/tmp/pb_seq --ticks=2100 --frames=90 --step=2
```
