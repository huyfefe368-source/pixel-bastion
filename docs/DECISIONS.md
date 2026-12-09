# DECISIONS — lựa chọn khi spec im lặng (M0)

- Phiên bản app M0: `0.0.1` (khớp tag nghiệm thu `v0.0.1` ở spec mục 23), `version/code=1`.
- Script của Boot scene đặt cạnh scene: `game/scenes/boot/boot.gd`.
- `LICENSE`/`SECURITY.md` có trong cây thư mục spec mục 16 nhưng spec không chốt nội dung: LICENSE để placeholder "all rights reserved" chờ chủ dự án chốt; SECURITY ghi quy tắc không commit secret.
- Workflow `server.yml`/`release.yml` trong cây thư mục mục 16 chưa tạo ở M0: server từ M8 (spec 19.7); Release theo tag đã do `android.yml`/`ios.yml` đính kèm file (spec 19.5/19.6) nên không cần `release.yml` riêng.
- Quyền Android `INTERNET` để tắt ở M0, bật từ M8 theo spec 19.3.
- iOS `min_ios_version=15.0` (spec không chốt).
- Fairfax lấy bản `Fairfax.ttf` trong gói chính thức của Kreative Software (~4,4 MB); subset font để dành bước tối ưu dung lượng sau.
- `tools/data/build_data.py` ở M0 chỉ là khung kiểm tra (đọc `docs/SPEC.md`, báo kế hoạch sinh JSON), chưa sinh JSON nội dung; việc parse bảng đầy đủ thuộc các milestone nội dung.
- `tools/art/validate.py`: alpha cho phép 0/255 và dải bóng ~45% (102–128); kích thước chỉ kiểm tra >0 và ≤512 px ở M0 (kiểm tra theo từng loại sprite khi có builder).
- Thư mục rỗng giữ bằng `.gitkeep` để đúng cây thư mục mục 16.

- iOS export preset uses placeholder App Store Team ID `ABCDE12345` (Godot refuses export with empty team ID); IPA is built unsigned and re-signed by the user (TrollStore/sideload), so the placeholder never reaches a signed build.

## M1

- Trig trong sim dùng CORDIC số nguyên (spec 5.1 cho phép bảng/CORDIC) thay vì bảng sin/cos 4096 phần tử: cùng thuật toán port sang TypeScript ở M8, test khóa độ chính xác (hướng chính xác tuyệt đối, round-trip aim lệch <= 8/4096).
- Đóng gói 6 byte input (spec 6.3 không chốt thứ tự byte): move u16 LE, aim 12 bit + gun_select 4 bit, buttons u16 LE.
- HP/sát thương dùng số nguyên thường (không centi): pistol g101 dmg 7 x hệ số Xạ Thủ 0.96 làm tròn xuống = 6/phát theo công thức 7.2.
- Spawner chơi thử M1 (wave director là M2): 4 zombie đầu, thêm 1 con mỗi 75 tick, tối đa 12 con sống; chỉnh để bot sống đủ 3 phút với pistol khởi đầu.
- Bot logic đặt ở `game/tests/sim_bot.gd` để CI dùng chung; `tools/sim_bot/bot.gd` là runner headless. Vector generator ở `tools/vectors/gen_vectors.gd`, scenario dùng chung ở `game/tests/vector_scenario.gd`.
- Dữ liệu M1 chỉ gồm phần tử dùng tới (g101, c03, z01, map m01) trong `game/data/*.json`; parse toàn bộ bảng spec thuộc milestone nội dung (M2-M6).
- Boot tự vào trận sau 1,2 giây (sảnh ở M5 theo spec mục 23); Esc/P tạm dừng, R chơi lại khi chết.

## M1 art overhaul (sau phản hồi đồ hoạ xấu/thiếu chi tiết)

- Sprite nhân vật tăng từ khung 32px (spec 15.4) lên 48px để đủ chi tiết
  (mặt, trang phục, vết thương) và animation mượt: hero idle 4 / đi 8 /
  chết 6 khung mỗi hướng, zombie đi 8 / đánh 4 / chết 6. Sheet gói 9 cột
  x 2 hàng cho mỗi hướng để mỗi chiều PNG <= 512px (validate.py).
- Pha đi bộ trong view tiến theo quãng đường di chuyển (không theo thời
  gian) nên chân không trượt ở bất kỳ fps nào; nội suy tick 30 Hz giữ nguyên.
- Súng g101 vẽ lại chi tiết hơn trong khung 48px, anchors grip/muzzle sinh
  lại theo khung mới (chỉ là dữ liệu hiển thị, sim/test vector không đổi).
- Tile m01 mở rộng 24 ô (8 biến thể sàn, tường nứt/hỏng, cổng, 8 props
  trang trí không va chạm); phân bố biến thể sàn bằng hash nguyên trộn bit.
- View thêm particles (máu, vỏ đạn, khói nòng, bụi dash), vệt máu tồn lưu,
  số sát thương pop easing, recoil, tracer đạn, bụi môi trường, vignette +
  color grade, HUD phân đoạn. Tất cả view-only, sim tất định không đổi.
- Chế độ chụp chuỗi frame `--sequence=<dir> --frames=<n> --step=<ticks>`
  trong match_view để xuất GIF preview `docs/screens/m1-anim.gif`.

## M1 art v2 (tham khảo Pixel Zombie Arena, user chỉ định 2026-12-09)

- User bác bỏ art v1 (tối, tím, nhiễu, nhân vật nhỏ) và chỉ định tham
  khảo Pixel Zombie Arena trên Roblox, làm giống phong cách đó. Art v2
  vẽ nguyên bản theo phong cách: hero chibi anime đầu to tóc teal mắt
  to, zombie xanh nhạt cute đầu tròn mắt đỏ, sàn sân thượng sáng sạch,
  màu phẳng bão hoà, viền đậm, hiệu ứng/số sát thương to, combo counter.
  Không sao chép asset/nhân vật của game tham khảo.
- Lệch spec: bảng màu Bastion-40 (15.3) được mở rộng thêm 27 màu sáng
  "bz*" trong palette.py; khung nhân vật 64px (spec 15.4: 32px) render
  cao ~2 ô; sheet gói 8 cột (512x448) để qua giới hạn validate 512px.
  Bỏ vignette/color grade/bụi môi trường của v1 cho cảnh sáng sạch.
- Sim/balance/input/test vector không đổi; hash bot giữ nguyên.
