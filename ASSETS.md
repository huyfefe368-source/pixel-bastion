# ASSETS — nguồn & giấy phép

Không dùng ảnh AI, không dùng asset của Roblox/game gốc (spec mục 15). Mọi sprite sinh bằng code trong `tools/art/` theo palette Bastion-40.

| Asset | Nguồn | Giấy phép | Ghi chú |
|---|---|---|---|
| `game/assets/fonts/VT323-Regular.ttf` | Google Fonts (github.com/google/fonts, `ofl/vt323/`) | SIL OFL 1.1 (`game/assets/fonts/VT323-OFL.txt`) | Font mặc định |
| `game/assets/fonts/Fairfax.ttf` | Kreative Software, trang chính thức kreativekorp.com/software/fonts/fairfax/ (gói `fairfax.zip`) | SIL OFL 1.1 (`game/assets/fonts/Fairfax-OFL.txt`) | Font dự phòng HUD chữ nhỏ. File ~4,4 MB, cân nhắc subset khi tối ưu dung lượng |
| `game/icon.svg` | Vẽ bằng code (hình chữ nhật SVG viết tay) | Của dự án | Icon tạm M0, màu lấy từ palette Bastion-40 |

- Sprite/tile/FX M1 (`game/assets/sprites/hero_c03.png`, `zombie_z01.png`, `gun_g101.png`, `fx.png`, `game/assets/tiles/tiles_m01.png`): sinh bằng code bởi `tools/art/build_m1_assets.py` (Pillow, palette Bastion-40), không dùng ảnh AI, không asset ngoài.
