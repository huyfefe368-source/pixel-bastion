# SPEC — Pixel Bastion (đặc tả xây dựng từ số 0, phạm vi đầy đủ)

> Tài liệu tham chiếu đầy đủ cho **Muse AI**. Muse AI **không có sẵn** file, code hay asset nào: mọi thứ trong tài liệu này phải được tự tạo mới trong repo trống.
> Ngôn ngữ hiển thị trong game: **Tiếng Việt (mặc định) + English**. Số cân bằng là giá trị khởi đầu, đặt trong JSON để chỉnh mà không sửa code. Khi thiếu số liệu, chọn giá trị hợp lý và ghi vào `docs/DECISIONS.md`.

---

## 1. Tóm tắt dự án & phạm vi

| Mục | Giá trị |
|---|---|
| Tên | **Pixel Bastion** (tên làm việc) |
| Thể loại | 2D top-down pixel, bắn zombie theo đợt (wave), phong cách như Roblox **"Pixel Zombie Arena"**; có lớp nhân vật (class), súng sưu tầm, thú cưng, thùng quay, co-op 2–4 người, raid |
| Engine | **Godot 4.7.2 stable** (ghim đúng phiên bản này ở mọi nơi: CI, README, export templates) |
| Ngôn ngữ client | **GDScript** (không GDExtension, không Rust) |
| Nền tảng | **Android (APK)**, **iOS (IPA chưa ký, người dùng tự ký)**, PC Windows/Linux (phụ) |
| Build | **GitHub Actions**: APK + IPA chưa ký tải lên artifact mỗi push; gắn vào GitHub Release khi có tag `v*` |
| Repo | Public |
| Online | Server **Node.js 20 (TypeScript)** trên gói hosting Node.js dùng chung (có thể chuyển sang Python), **2 nhân (200% CPU), 2 GB RAM**. Server-authoritative: client chơi bằng sim tất định, server chạy lại (replay) bằng bản port TypeScript để xác minh; co-op dùng lockstep qua server |
| Ngôn ngữ trong game | Tiếng Việt (mặc định) + English |

**Một câu:** *Bắn zombie theo đợt, mua súng ngay trong trận bằng Diamond (Mảnh Tâm Thạch), lên class và cây mastery trong Sảnh, mở thùng, nuôi pet, chơi một mình hoặc 2–4 người, đánh boss và raid.*

### 1.1 Phạm vi bản đầy đủ (v1.0 — làm hết, theo milestone ở mục 23)

| Hạng mục | Số lượng | Mô tả ở mục |
|---|---|---|
| Map | **8** (+ Sảnh) | 11.1 |
| Zombie | **24** loại + **10** elite affix | 10 |
| Boss | **21** (gồm 3 raid boss + 2 sự kiện/world boss) | 10.4 |
| Raid 4 người | **3** | 11.3 |
| Sự kiện / Mutator | **10 / 12** | 11.4 / 11.5 |
| Class | **14** (mỗi class: passive + Q + E + R + Ult T + cây mastery 3 nhánh × 6 nốt × 3 cấp) | 9 |
| Súng | **64** (4 slot × 16; 6 độ hiếm; 4 nguyên tố; 24 archetype; 20 perk; 9 chip) | 8 |
| Pet | **26** (6 độ hiếm, cấp 1–20, sao 0–5) + 3 loại trứng | 12 |
| Thùng | **8** loại | 12.3 |
| Độ khó | Normal, Hard, Blood Moon, Endless | 11.2 |
| Chế độ | Tutorial, Solo, Co-op 2–4, Raid, Daily Challenge, Boss Rush, Bãi Bắn Thử, Dùng thử class | 3.2 |
| Tiền tệ | Diamond (trong trận), Money, Huy hiệu, Sao, (Premium — tắt) | 13.1 |
| Online | Tài khoản, hồ sơ trên server, bảng xếp hạng, co-op, cập nhật nội dung | 20, 21 |

**Nguyên tắc xuyên suốt**
1. **Offline chơi được trước** (M0–M7: toàn bộ nội dung chơi được không cần mạng), online + co-op đến sau (M8–M10).
2. **Mô phỏng (sim) tách khỏi hiển thị**: tick cố định, số nguyên/fixed-point, tất định (deterministic) để server port sang TypeScript và chạy lại được.
3. **Mọi số liệu cân bằng nằm trong JSON** (`game/data/*.json`) sinh từ các bảng trong tài liệu này, không hardcode.
4. **Art tự tạo bằng code** (Python + Pillow) hoặc pixel vẽ tay trên lưới, **không dùng ảnh AI**. Sạch, dễ đọc, không quá chi tiết.
5. **Data-driven**: súng, zombie, boss, class, pet, thùng, map, sự kiện đều là bản ghi dữ liệu + archetype/AI có sẵn; thêm nội dung không cần sửa code.
6. CI phải xanh trước khi thêm tính năng. Commit nhỏ, thường xuyên.
7. Thứ tự ưu tiên khi trễ: giữ **lõi sim tất định + nội dung cốt lõi**; nếu phải cắt thì cắt theo thứ tự: sự kiện theo mùa → số pet (26→16) → map 7–8 → raid 2–3 → class 11–14 → chip/perk phụ. **Không cắt**: server xác minh, sim tất định, 6 map tối thiểu, 12 class tối thiểu.

---

## 2. Công nghệ & phiên bản ghim

| Thành phần | Chọn | Ghi chú |
|---|---|---|
| Engine | Godot **4.7.2** stable | Renderer **Compatibility** (mobile), 2D |
| Client logic | GDScript 2.0 | Sim core là các class `RefCounted` thuần, không kế thừa Node |
| Art tools | Python 3.11+ + Pillow (+ numpy tùy chọn) | Sinh sprite/atlas/tileset + kiểm tra palette |
| Server | **Node.js 20 LTS + TypeScript 5.x**, Fastify (HTTP) + `ws` (WebSocket), `better-sqlite3` hoặc `sql.js`/JSON file | Thay thế: **Python 3.11 + FastAPI** (cùng thiết kế) |
| CI | GitHub Actions | ubuntu-latest (Android, test, server), macos-latest (iOS) |
| Font | **VT323** (mặc định), **Fairfax** / **Fairfax HD** (dự phòng HUD chữ nhỏ) | SIL OFL, đủ dấu tiếng Việt; tải từ nguồn chính thức và ghi vào `ASSETS.md` |
| Âm thanh | SFX sinh bằng sfxr/jsfxr (hoặc script Python tổng hợp WAV) hoặc CC0 | Ghi nguồn + giấy phép vào `ASSETS.md`. Không dùng asset của Roblox/game gốc |

---

## 3. Vòng lặp game, chế độ & luồng màn hình

```
Boot → (online: kiểm tra phiên bản/nội dung) → Sảnh (Lobby)
   Sảnh: đi bộ trong căn cứ 40×30 ô hoặc dùng sidebar: Cửa hàng · Thùng · Thú cưng · Sự kiện · Các lớp; dưới: Súng / CHƠI / Nâng cấp
   → Cổng Chơi: chọn chế độ → map → độ khó → class → loadout → pet → (co-op: phòng/squad) → Bắt đầu
Trận: đếm ngược 3s → Wave 1 → nghỉ 8s (Skip → 2s) → Wave 2 → … → Wave 10 BOSS → …
   Hết máu: còn đồng đội → khán giả tới wave sau hồi đầy · không còn ai → Last Stand 20s (dùng Vé hồi sinh hoặc bỏ) → WIPED OUT → Kết quả → Sảnh
Tạm dừng (chỉ solo): Pause → Tiếp tục / Cài đặt / Bỏ trận
```

- **Trong trận:** Diamond rơi từ zombie, mua súng/nâng cấp **trong trận** ở bảng BUY. Diamond **mất khi hết trận** (chỉ là trạng thái của sim).
- **Ngoài trận:** Money, Huy hiệu, Sao, XP → mua súng/class, nâng +N, mở thùng, nuôi pet, học mastery, nhiệm vụ.
- **Thời lượng:** trận trung bình 10–25 phút ở Normal.

### 3.1 Luồng trận chi tiết
1. Bấm **CHƠI** → chọn cấu hình → tạo `MatchConfig` (offline: client tự tạo; online: server tạo và trả về, gồm `match_id`, `seed`, loadout, class, buff mastery, buff pet, mutator, `content_version`, `sim_version`).
2. Đếm ngược 3s ("3 · 2 · 1 · FIGHT!"). Wave bắt đầu: zombie ra từ **cổng spawn** của map (cách mọi người chơi ≥ 8 ô). Đồng hồ wave `min(90, 45 + w)` giây.
3. Hết đồng hồ hoặc diệt hết → **nghỉ 8s**. **Skip** rút còn 2s, thưởng +20% Diamond của wave kế. Zombie còn lại sang wave sau (cộng dồn, tổng trên màn ≤ trần).
4. **Mỗi 10 wave: boss** (có thanh máu trên đầu màn, gọi đàn). Boss còn sống sang wave sau. Hạ boss → **BOSS DOWN!** → thưởng Huy hiệu/Money → **AIR STRIKE** (vòng đỏ báo trước 3 s, máy bay quét một dải; gây sát thương cả hai phe: zombie thường chết, elite −50% HP, người chơi −30% HP tối đa nếu đứng trong vòng đỏ) + 100 Diamond.
5. Hết máu: nếu còn đồng đội còn sống → **khán giả** chờ đến wave sau, hồi đầy máu; nếu không còn ai → **Last Stand 20s** (đứng yên bò, không bắn; dùng **Vé hồi sinh** → đầy máu + 5s bất tử; hoặc đồng đội cứu). Hết giờ → **WIPED OUT**.
6. Trận kết thúc (chết/rời/mất kết nối quá 60 s): tính **MatchResult** (wave, kill theo loại, boss, Money, XP class, Camp XP, Sao, Huy hiệu, thùng/trứng rơi) → màn kết quả.

### 3.2 Chế độ chơi
| Chế độ | Số người | Mô tả | Yêu cầu |
|---|---|---|---|
| **Tutorial** | 1 | 4 wave hướng dẫn (di chuyển → tự ngắm → mua súng → boss Brute ở wave 4); hoàn thành nhận 1,000 Money + 1 Vé hồi sinh | lần đầu vào game |
| **Solo** | 1 | Normal / Hard / Endless trên 8 map | Normal: map mở khóa |
| **Co-op** | 2–4 | Cùng phòng, lockstep qua server (mục 21) | cần đăng nhập |
| **Raid** | 4 | 3 raid, 3 pha | Camp Lv20 + đạt wave 30 Normal |
| **Daily Challenge** | 1 | Seed chung toàn server theo ngày + 2 mutator, bảng xếp hạng ngày; offline: seed theo ngày từ ngày lịch, không lên BXH | Camp Lv25 |
| **Boss Rush** | 1–4 | Đánh liên tiếp 8 boss ngẫu nhiên có seed, mỗi boss 90 s, mutator ngẫu nhiên; sự kiện/khi mở khóa | Camp Lv40 |
| **Bãi Bắn Thử** | 1 | Bia và zombie bất tử, đổi súng/class tùy ý, không tính thưởng | luôn mở |
| **Dùng thử class** | 1 | Chơi 2 phút với class chưa mua trên Bãi Bắn Thử | luôn mở |

## 4. Điều khiển

### 4.1 Mobile (chính)
| Hành động | Cách làm |
|---|---|
| Di chuyển | **Joystick ảo nổi bên trái** (xuất hiện ở chỗ ngón tay chạm nửa trái màn hình), bán kính 64 px logic, dead-zone 15% |
| Tự ngắm + tự bắn | **Mặc định bật cả hai**. Nút **AUTO** (góc trên phải) bật/tắt |
| Ngắm tay | **Kéo ở nửa phải màn hình**: hướng từ nhân vật tới ngón tay = hướng ngắm; đang kéo thì tắt auto-aim tạm thời; thả tay thì bật lại auto-aim nếu AUTO đang bật |
| Bắn tay | Khi AUTO-FIRE tắt: chạm/giữ nửa phải = bắn |
| Mua trong trận | Bảng **BUY** bên trái: nút **V** (súng kế / Dmg+), nút **C** (HP+) |
| Dash | Nút **Dash** (góc dưới phải) |
| Kỹ năng **Q / E / R** | 3 nút tròn cạnh Dash, có vòng hồi chiêu; kỹ năng đặt tháp/bẫy đặt cách người chơi 2 ô theo hướng `aim` (nếu bị chặn thì đặt gần nhất hợp lệ) |
| **Ult T** | Nút lớn có thanh nạp, sáng khi đầy (class Lv10+) |
| Đổi súng | 4 ô slot ở dưới HUD (chạm để chọn) hoặc vuốt ngang lên nút súng |
| Cứu đồng đội / dùng Vé hồi sinh | Giữ nút **CỨU** khi đứng gần đồng đội gục; nút **HỒI SINH** khi Last Stand |
| Diamond Boost / Skip | Nút **BOOST** (đầu trận), nút **SKIP** (giữa wave nghỉ) |
| Tạm dừng | Nút ⏸ góc trên trái |

### 4.2 PC (phụ)
| Hành động | Phím |
|---|---|
| Di chuyển | WASD / mũi tên |
| Tự ngắm/tự bắn | **F** bật/tắt |
| Ngắm tay | Giữ chuột phải + rê chuột (hướng từ nhân vật tới con trỏ) |
| Bắn tay | Giữ chuột trái |
| BUY | **V** (súng kế/Dmg+), **C** (HP+) |
| Dash | Shift / Space |
| Kỹ năng Q / E / R / Ult T | **Q / E / R / T** (đặt tháp/bẫy theo hướng chuột) |
| Đổi súng | **1–4** hoặc lăn chuột |
| Cứu / Hồi sinh / Boost | **G** (giữ) / **Enter** / **Z** |
| Skip nghỉ | X |
| Tạm dừng | Esc |

### 4.3 Ma trận auto/tay
| AUTO_AIM | AUTO_FIRE | Kết quả |
|---|---|---|
| bật | bật | Tự ngắm + tự bắn khi có mục tiêu trong tầm súng |
| bật | tắt | Tự ngắm; chỉ bắn khi giữ nút bắn |
| tắt | bật | Bắn liên tục theo góc ngắm tay |
| tắt | tắt | Bắn theo góc ngắm tay khi giữ nút bắn |

### 4.4 Chọn mục tiêu tự ngắm (nằm trong sim, tất định)
- Ứng viên: zombie còn sống **trong tầm súng** và **không bị tường che** (kiểm tra đoạn thẳng qua lưới ô bằng thuật toán DDA số nguyên).
- Điểm ưu tiên (số nguyên): `score = dist2_tiles_q16 − boss_bonus − attacking_bonus`, với `boss_bonus = 6 ô²`, `attacking_bonus = 2 ô²` nếu zombie đang trong tầm đánh người chơi.
- Hòa điểm → chọn `entity_id` nhỏ hơn.
- **Giữ mục tiêu cũ** cho tới khi nó chết, ra khỏi tầm, hoặc bị che (chống giật ngắm).

---

## 5. Quy ước góc ngắm, súng 32 góc, hướng thân

### 5.1 Quy ước góc
- Trục như Godot: **+X sang phải, +Y xuống dưới**.
- `aim` là số nguyên **0–4095** (12 bit, 4096 = 360°).
- **aim 0 = phải**, **1024 = xuống**, **2048 = trái**, **3072 = lên**. aim **tăng theo chiều kim đồng hồ** trên màn hình.
- Vector hướng: `dir = (cos_tab[aim], sin_tab[aim])`, bảng 4096 phần tử Q1.15 (hoặc Q16.16), sinh sẵn bằng script, **giống hệt** ở GDScript và TypeScript.
- Đổi vector → aim khi cần: dùng `atan2` xấp xỉ bằng bảng/CORDIC số nguyên (không dùng `atan2` float trong sim).

### 5.2 Súng: 32 góc dựng sẵn
- Mỗi súng có atlas **32 khung**, mỗi khung là súng vẽ ở một góc 11.25°.
- Chỉ số khung: **`idx = ((aim + 64) >> 7) & 31`**. idx 0 = phải, **idx 8 = xuống**, **idx 16 = trái**, **idx 24 = lên**.
- **Lật dọc phía bên trái:** các khung **idx 9–23** được tạo bằng cách **lật dọc (flip vertical)** ảnh súng trước khi xoay, để nòng súng không bị "úp ngược" khi hướng sang trái. idx 8 và idx 24 **không** lật. Cách làm: vẽ **1 sprite súng gốc nằm ngang nhìn sang phải**; script xoay bằng **RotSprite** (phóng ×8 bằng nearest → xoay → thu nhỏ theo đa số pixel) cho idx 0–8 và 24–31; idx 9–23 = lật dọc bản đối xứng.
- Mỗi góc có metadata: `{ "frame": idx, "grip": [x, y], "muzzle": [x, y], "behind_body": bool, "flipped": bool }`.
  - `grip`: điểm tay cầm (gắn vào điểm tay của thân).
  - `muzzle`: điểm đầu nòng (nơi sinh đạn/chớp nòng).
- `behind_body` mặc định **true cho idx 20–28** (súng hướng lên/ra sau). Lúc chạy: **súng vẽ sau thân khi thân quay mặt lên**.
- Không xoay sprite bằng nearest-rotation lúc runtime.

### 5.3 Thân nhân vật: 4 hướng
- Thân có 4 hướng: **xuống / lên / trái**; **phải = lật ngang trái**. Thân vẽ **không cầm súng** (tay để trống, sẵn sàng), súng là sprite rời gắn vào điểm tay.
- Hướng thân lấy từ `aim`:
  - Phải: aim ∈ [3584, 4095] ∪ [0, 512)
  - Xuống: [512, 1536)
  - Trái: [1536, 2560)
  - Lên: [2560, 3584)
- **Hysteresis chống nhấp nháy 128 đơn vị (11.25°)**: chỉ đổi hướng khi aim vượt qua biên thêm 128.

---

## 6. Kiến trúc

### 6.1 Tách sim khỏi hiển thị
```
Input (joystick/phím/auto) ──► InputFrame (mỗi tick)
                                   │
                                   ▼
                         SimWorld.step(input)   ← tất định, 30 tick/s, số nguyên
                                   │
                     SimSnapshot / SimEvents (hit, kill, spawn, pickup…)
                                   │
                                   ▼
                  View (Node2D, Sprite2D, particles, âm thanh, camera shake)
```
- **Sim tick = 30 Hz** cố định (dt = 1/30 s). Render nội suy giữa 2 tick cho mượt.
- Sim **không** dùng: `float`, `Vector2` float, `randf`, `Time`, physics engine của Godot, `Dictionary` có thứ tự không xác định khi duyệt, tín hiệu.
- Sim dùng: `int` (64-bit trong GDScript), **Q16.16 fixed-point**, bảng sin/cos, RNG **xorshift32** có seed, mảng (`Array`/`PackedInt32Array`) theo thứ tự `entity_id` tăng dần.
- Godot chỉ: nhận input, vẽ, phát âm thanh, UI, lưu file.

### 6.2 Đơn vị
| Đơn vị | Giá trị |
|---|---|
| 1 ô (tile) | 65536 đơn vị sim (Q16.16) = **32 px art** |
| Vị trí | Q16.16 |
| Góc | 0–4095 |
| Máu/sát thương | số nguyên "centi" (100 = 1.00 HP) hoặc số nguyên thường; chọn 1 cách và dùng thống nhất |
| Thời gian | số tick (30 tick = 1 s) |

### 6.3 Định dạng input mỗi tick (thiết kế để server replay được)
Mỗi tick = **6 byte little-endian** (hoặc mảng số nguyên):
| Trường | Bit | Ý nghĩa |
|---|---|---|
| `move` | 16 | góc di chuyển 12 bit (0–4095) + độ lớn 4 bit (0–15; 0 = đứng yên) |
| `aim` | 12 | góc ngắm tay 0–4095 |
| `buttons` | 16 | bit 0 FIRE, 1 AUTO_AIM, 2 AUTO_FIRE, 3 MANUAL_AIM_ACTIVE, 4 DASH, 5 BUY_NEXT (súng kế/Dmg+), 6 BUY_HP, 7 SKIP_BREAK, 8 SKILL_Q, 9 SKILL_E, 10 SKILL_R, 11 SKILL_ULT, 12 GUN_NEXT, 13 GUN_PREV, 14 REVIVE_ACTION (cứu đồng đội / dùng Vé hồi sinh), 15 USE_BOOST |
| `gun_select` | 4 | 0 = giữ nguyên, 1–4 = chọn slot súng |

- Input là **mức (level)**, không phải sự kiện: nút được giữ thì bit = 1 ở mọi tick.
- Các nút "lệnh một lần" (BUY, SKIP, DASH, kỹ năng, GUN_NEXT/PREV, USE_BOOST) được sim xử lý ở **cạnh lên** (0→1); FIRE, AUTO_*, MANUAL_AIM_ACTIVE, REVIVE_ACTION là mức.
- **Nhiều người chơi:** `SimWorld.step(inputs: Array)` nhận mảng input theo `player_index` (solo = 1 phần tử). Thứ tự xử lý luôn theo `player_index` tăng dần. Log input của trận = chuỗi `(tick, player_index, 6 byte)`.

### 6.4 RNG
- **xorshift32** (Marsaglia 13/17/5), trạng thái ≠ 0.
- Tách luồng: `rng_wave` (spawn), `rng_drop` (rơi đồ), `rng_crit`, `rng_shop`. Mỗi luồng có seed riêng dẫn xuất từ `match_seed`.

### 6.5 Hash trạng thái (để kiểm tra tất định)
- Mỗi tick (hoặc mỗi 30 tick) tính **FNV-1a 32-bit** trên: tick, vị trí/máu người chơi, danh sách zombie (id, x, y, hp, state) theo id tăng dần, đạn, pickup, Diamond, RNG states, wave.
- Xuất ra `state_hash` để so sánh GDScript ↔ TypeScript.

---

## 7. Quy tắc trận đấu & công thức

### 7.1 Người chơi
| Chỉ số | Giá trị |
|---|---|
| HP, giảm sát thương, tốc chạy, hệ số sát thương súng | **theo class** (bảng mục 9.1; ví dụ Xạ Thủ HP 90, tốc 4.5 ô/s, ×0.96) |
| Bán kính va chạm (ở chân) | 0.35 ô |
| Dash | 3 ô trong 6 tick, hồi 4 s, bất tử trong lúc dash |
| Bán kính hút Diamond/pickup | 1.5 ô (+% từ mastery/pet) |
| Chí mạng | cơ bản 5%, sát thương ×2.0 (cộng từ mastery/perk/pet) |
| Hồi sinh | Vé hồi sinh: đầy máu + 5 s bất tử; cứu bởi đồng đội đứng ≤ 1.5 ô giữ 3 s |
| Last Stand | 20 s (+ `last_stand_s` từ mastery) |
| Trần thực thể | ≤ 200 vật đặt/triệu hồi (tháp, rào, mìn, hồn) mỗi trận; mỗi người chơi ≤ 12 |

### 7.2 Công thức sát thương (toàn số nguyên, làm tròn XUỐNG sau mỗi bước nhân fixed-point)
```
base      = weapon.dmg × (10000 + 600 × plus_level) / 10000        # +N: mỗi +1 = +6%
dmg_pre   = base × class.weapon_dmg_mult × (1 + Σ bonus%)          # mastery, pet, perk, dmg+ trong trận (+15%/cấp), buff, mutator
crit      = (rng_crit < crit_chance) ? ×(2.0 + crit_dmg_bonus) : ×1
element   = tăng/giảm theo kháng của mục tiêu (Lửa −20% → ×0.8; Độc +50% → ×1.5; "Đạn −30%" giảm mọi sát thương đạn thường)
shield/armor: khiên Giáp Cảnh Sát: chỉ nhận 30% từ phía trước (±60° so với hướng nhìn)
final     = max(1, dmg_pre × crit × element × (1 + weakpoint/boss bonus) )
```
- Sát thương kỹ năng của class (Q/E/R/T) được tính theo **"DPS súng"** = `DPS_1target` của súng đang cầm × (1 + 0.06 × plus) × `weapon_dmg_mult` × (1 + `skill_dmg_pct`/100). Ví dụ "gây 71% DPS súng (1s)" = 0.71 × DPS súng, áp trong 1 s.
- Giảm sát thương người chơi nhận: `dmg_in × (1 − dr)`, trần `dr ≤ 60%`. Giảm hồi chiêu trần 40%. Khống chế ≤ 4 s (boss ×0.25). Tốc chạy cộng thêm ≤ +40%.

### 7.3 Công thức wave (dùng cho mọi map, mọi chế độ)
- **Số zombie:** `w ≤ 10: 4 + 4w` · `10 < w ≤ 20: 44 + 2.5·(w − 10)` · `w > 20: 69 + 1.5·(w − 20)`; **trần 150/wave**; **trần đồng thời trên màn: 100** (solo), **140** (co-op 3–4 người).
- **Co-op:** số zombie × `(1 + 0.5·(n − 1))` (làm tròn xuống, vẫn bị trần).
- **Nhân HP zombie:** `w ≤ 30: 1 + 0.12·(w − 1)`; `w > 30: 4.48 × 1.03^(w − 30)` (fixed-point, làm tròn xuống; bảng tra sẵn tới wave 300 sinh từ script).
- **Thời gian wave:** `min(90, 45 + w)` s. **Nghỉ:** 8 s (Skip: 2 s).
- **Spawn:** tối đa 4 con/giây/cổng, rải đều theo thời gian wave; không spawn khi tổng đồng thời đã chạm trần (chờ chỗ trống).
- **Chọn loại zombie:** tập hợp ứng viên = các loại có `from_wave ≤ w` (và nằm trong danh sách cho phép của map). Trọng số `weight(z) = floor(1000 / (1 + idx/3))` với `idx` = thứ tự theo `from_wave` (z01 = 0); **×2** trọng số nếu `w − from_wave < 3` (loại mới). Hạn chế: zombie to (HP ≥ 150) ≤ 15% số lượng wave; loại support/aura/summon mỗi loại ≤ 5%. Dùng `rng_wave`.
- **Elite:** xác suất `0` trước wave 15, rồi `min(25%, 1% × (w − 14))` (Hard ×1.5; sự kiện Sương Dâng +15%); mỗi elite có 1–2 affix (10 affix, mục 10.3) chỉ từ affix đã tới `from` wave; **×3 HP, ×3 Diamond**, viền sáng.
- **Mini-boss Khổng Lồ Nhỏ (z22):** 1 con mỗi 8 wave từ wave 40.
- **Boss HP** (không nhân hệ số HP zombie): `HP_boss = 35 s × DPSref(w) × (1 + 0.6 × (n_người − 1))` với `DPSref(w) = 25 + 4.5·w` (w ≤ 30), sau đó `160 × 1.02^(w − 30)`. Ví dụ: w10 = 2,450; w30 = 5,600 (solo); w90 ≈ 18,370. Boss lặp ở vòng sau: HP theo công thức, **+1 chiêu mới mỗi vòng (tối đa 3 chiêu)**.
- **Lịch boss:** mỗi bội số của 10. Map có 1 boss (m01): boss đó mọi lần. Map có 2 boss (A = "w10…", B = "w20…/w30…"): A ở w10, 30, 50, …; B ở w20, 40, 60, … Tutorial wave 4: Brute (b00). Boss structure (speed 0) đứng yên, chỉ dùng chiêu.
- **Endless:** không có wave cuối; điểm = wave đạt được; bảng xếp hạng theo map.

Ví dụ số zombie solo: w1 = 8 · w3 = 16 · w5 = 24 · w10 = 44 · w15 = 56 · w20 = 69 · w30 = 84 · w50 = 114.

### 7.4 Diamond, combo, BUY trong trận
- Zombie chết rơi Diamond (giá trị theo bảng mục 10.1), tự hút trong bán kính hút. Pickup tồn tại 15 s (nhấp nháy 3 s cuối).
- **Combo** kill liên tiếp (khoảng cách ≤ 3 s): mốc **19 / 26 / 100** kill → **+10% / +20% / +40%** Diamond.
- **Bảng BUY (phím V / C, nút BUY mobile):**
  - **V** — súng kế trong chuỗi loadout: slot 2 = **150**, slot 3 = **500**, slot 4 = **1,200** Diamond (tổng 1,850). Sau khi đủ 4 súng → **Dmg +15%** (5 cấp: **600 / 900 / 1,200 / 1,500 / 1,800**).
  - **C** — **HP tối đa +20** (và hồi 20), 20 cấp; giá cấp n = `100 + 50·n` → 150, 200, …, 1,100.
  - **Kỹ năng Q/E/R không tốn Diamond** (dùng hồi chiêu), trừ kỹ năng **đặt tháp/bẫy**: giá cơ sở ở bảng 9.2 × `(10000 + 300·wave)/10000` (chia nguyên). **Ult T** không tốn Diamond, nạp bằng năng lượng.
- **Diamond Boost:** +1,000 Diamond đầu trận (vật phẩm tiêu hao, nhận từ điểm danh/nhiệm vụ/mã).
- **Blood Moon / Hard boss waves:** Diamond ×2.
- Mọi giá, hồi chiêu, hiệu ứng đọc từ JSON (`economy.json`, `classes.json`…).

### 7.5 Ult (T): nạp năng lượng
- Thanh năng lượng **10,000** đơn vị; mở khi class Lv10; đầu trận = 0.
- `+ energy_per_ws` cho mỗi "ws" sát thương gây ra, với **1 ws = sát thương bằng 1 giây DPS súng đang cầm**; `+ energy_per_kill` cho mỗi kill (giá trị theo class, bảng 9.3). Mastery `ult_charge_pct` nhân hệ số nạp.
- Tham chiếu: ~70% năng lượng từ sát thương, 30% từ kill; đầy trong ~60–90 s ở nhịp chơi chuẩn.

### 7.6 Vật phẩm rơi trong trận (pickup)
| ID | Tên | Tỉ lệ rơi (mỗi zombie thường; elite ×3; boss: luôn) | Hiệu ứng |
|---|---|---|---|
| it_diamond | Mảnh Tâm Thạch | 100% (giá trị theo loại) | + Diamond |
| it_medkit | Túi cứu thương | 3% | Hồi 30 HP |
| it_magnet | Nam châm | 2% | Hút mọi Diamond/pickup trên map |
| it_bomb | Bom | 1.5% | Nổ 5 ô quanh người nhặt, 150% DPS súng |
| it_shield | Khiên | 1.5% | Bất tử 5 s |
| it_rage | Cuồng sát | 1% | +50% tốc bắn, +20% tốc chạy trong 8 s |
| it_egg | Trứng pet | từ wave 12: 4% mỗi wave hoàn thành (Thường 80 / Hiếm 18 / Sương 2) | Nhặt = +1 trứng vào kho |
| it_supply | Thùng tiếp tế (map m01) | mỗi 5 wave, điểm ngẫu nhiên có seed | Mở: +3 medkit hoặc +300 Diamond hoặc 1 vật phẩm ngẫu nhiên |
- Boss luôn rơi 1 medkit + 1 vật phẩm ngẫu nhiên khác.

### 7.7 Mục tiêu cảm giác (đo bằng bot mô phỏng)
| Mốc | Mục tiêu |
|---|---|
| Wave 1–3 | Đủ Diamond mua slot 2 trước hết wave 3 |
| Wave 5–8 | Mua slot 3, đặt 1–2 tháp (nếu class có) |
| Wave 10 (boss) | Gần đủ slot 4; boss kéo sang wave 11 nếu chơi tệ |
| Wave 20 | Mở Hard; có thể chết nếu không phòng thủ |
| Trận trung bình | 10–25 phút ở Normal |
- Bot mô phỏng (script GDScript/TS chạy sim không hình, input tự sinh) đo: DPS thực, tỉ lệ sống tới wave 10/20/30 mỗi class; dung sai **±15%** giữa class cùng vai trò, **±25%** giữa các vai trò.

---

## 8. Súng (64), nguyên tố, perk, chip, nâng cấp

### 8.1 Slot & loadout
- **4 slot**: slot 1 súng ngắn (có sẵn đầu trận) · slot 2 shotgun/SMG (offer mua 1) · slot 3 súng trường (offer 2) · slot 4 hạng nặng (offer 3). Mỗi slot có menu riêng ở Sảnh.
- Trước trận chọn **1 súng đã sở hữu cho mỗi slot** → chuỗi loadout. Trong trận mua slot kế bằng V (giá theo **vị trí slot**, không theo súng). Đổi súng đang cầm: nút đổi (mobile) / phím 1–4 / lăn chuột (PC).
- DPS mục tiêu theo slot: **20 / 40 / 65 / 110**.
- `DPS_mục_tiêu = DPS_cơ_sở_slot × hệ_số_độ_hiếm × util`; `dmg` suy ngược từ DPS, tốc bắn, số viên.

### 8.2 Độ hiếm
| Độ hiếm | Hệ số DPS | Ô perk | Giá gốc (Money) | Mảnh súng khi trùng |
|---|---|---|---|---|
| Common | ×1.0 | 0 | 1,500 | 1 |
| Uncommon | ×1.12 | 1 | 4,000 | 2 |
| Rare | ×1.3 | 1 | 12,000 | 5 |
| Epic | ×1.55 | 2 | 28,000 | 12 |
| Legendary | ×1.85 | 2 | 60,000 | 30 |
| Mythic | ×2.2 | 3 | 0 | 80 |
Màu độ hiếm trong UI: Common xám (`st2`), Uncommon lục (`gr3`), Rare lam (`cy2`), Epic tím (`pu2`), Legendary cam/vàng (`or2`/`ye1`), Mythic đỏ ánh kim (`rd2` + highlight `rd3`).

### 8.3 Archetype (24) — hành vi bắn
| Archetype | Kiểu bắn | Tốc đạn (ô/s) | Tỏa (độ) | Windup (s) |
|---|---|---|---|---|
| pistol | single | 18 | 2 | 0 |
| akimbo | alt_single | 18 | 5 | 0 |
| revolver | single | 22 | 1 | 0 |
| flare | single | 14 | 1 | 0 |
| syringe | single | 16 | 1 | 0 |
| harpoon | single_pin | 20 | 0 | 0 |
| cryo | single | 15 | 1 | 0 |
| arc | single_chain | 24 | 1 | 0 |
| launcher_s | lob | 12 | 1 | 0 |
| burst | burst | 20 | 3 | 0 |
| thrown | single_stick | 14 | 3 | 0 |
| shotgun | cone | 16 | 24 | 0 |
| smg | single | 18 | 7 | 0 |
| flame_s | cone | 10 | 30 | 0 |
| sawblade | orbit_forward | 9 | 0 | 0 |
| rifle | single | 22 | 2 | 0 |
| dmr | single | 26 | 0.5 | 0 |
| sniper | hitscan_line | 0 | 0 | 0.15 |
| laser | beam | 0 | 0 | 0.1 |
| minigun | single | 20 | 6 | 0.5 |
| launcher | lob | 12 | 1 | 0 |
| flamethrower | cone | 10 | 28 | 0 |
| railgun | hitscan_line | 0 | 0 | 0.4 |
| melee_wave | arc_wave | 14 | 60 | 0 |
Quy ước kiểu bắn: `single` 1 đạn; `alt_single` đạn luân phiên 2 nòng; `single_pin` đạn ghim/xuyên; `single_chain` đạn + sét nhảy; `lob` đạn parabol nổ chạm đất; `burst` loạt ngắn; `single_stick` ném, dính mục tiêu; `cone` hình nón (shotgun/phun); `orbit_forward` lưỡi cưa bay tới rồi xoay; các kiểu còn lại triển khai theo tên (laser = tia liên tục, minigun có windup).

### 8.4 Danh sách 64 súng (ID, slot, chỉ số)
`Dmg` = sát thương mỗi viên ở +0. `Tốc` = phát/s. `Tầm` = số ô. `Xuyên`: số mục tiêu xuyên thêm hoặc `all`. Nguồn `Thùng …` = nằm trong nhóm phần thưởng của thùng đó (mục 12.3); `Raid …` = chỉ từ raid; `Money` = mua ở Cửa hàng.
| ID | Slot | Tên | Độ hiếm | Archetype | Dmg | Viên | Tốc (phát/s) | Tầm (ô) | Xuyên | Nguyên tố | Nổ (ô) | Chain | DPS 1 mục tiêu | Đặc tính | Nguồn | Giá Money |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| g101 | 1 | **Lục Gác Tường** | Common | pistol | 7 | 1 | 3 | 9 | 0 | — | — | — | 21 | Cân bằng, tin cậy | Khởi đầu | 0 |
| g102 | 1 | **Song Nòng Cảnh Vệ** | Common | akimbo | 4 | 1 | 4.5 | 9 | 0 | — | — | — | 18 | Hai súng, tản đạn nhẹ | Money | 900 |
| g103 | 1 | **Súng Đinh Tán** | Common | pistol | 4 | 1 | 5 | 8 | 0 | — | — | — | 20 | Đinh nhanh, sát thương nhỏ | Money | 900 |
| g104 | 1 | **Lục Cảng Xoay** | Uncommon | revolver | 13 | 1 | 1.6 | 10 | 1 | — | — | — | 21 | Đạn nặng, xuyên 1 | Money | 2,400 |
| g105 | 1 | **Súng Hiệu Tàu** | Uncommon | flare | 10 | 1 | 2 | 8 | 0 | Lửa | — | — | 20 | Đạn pháo sáng, đốt 3s | Money | 2,400 |
| g106 | 1 | **Ống Tiêm Nấm** | Uncommon | syringe | 8 | 1 | 2.5 | 9 | 0 | Độc | — | — | 20 | Tiêm độc nấm, cộng dồn 5 tầng | Thùng Quân Dụng | 0 |
| g107 | 1 | **Lao Neo Bến** | Rare | harpoon | 16 | 1 | 1.5 | 9 | 2 | — | — | — | 24 | Ghim mục tiêu cuối 0.5s, làm chậm 30% | Thùng Hải Cảng | 0 |
| g108 | 1 | **Súng Hơi Lạnh** | Rare | cryo | 10 | 1 | 2.2 | 8 | 0 | Băng | — | — | 22 | Tích lạnh; 5 tầng → đóng băng | Thùng Phòng Lạnh | 0 |
| g109 | 1 | **Súng Dây Sét** | Rare | arc | 10 | 1 | 2.4 | 8 | 0 | Điện | — | 1 | 24 | Sét nhảy thêm 1 mục tiêu | Thùng Phòng Lạnh | 0 |
| g110 | 1 | **Lục Hoa Tiêu** | Rare | revolver | 14 | 1 | 1.8 | 11 | 3 | — | — | — | 25 | Xuyên 3, tầm xa | Money | 7,200 |
| g111 | 1 | **Súng Tia Hội** | Epic | launcher_s | 13 | 1 | 2 | 9 | 0 | — | 1.5 | — | 26 | Đạn nổ lan 1.5 ô | Thùng Quân Dụng | 0 |
| g112 | 1 | **Súng Hai Nòng Lệch** | Epic | burst | 7 | 2 | 2.2 | 9 | 0 | — | — | — | 31 | Bắn đôi, nòng 2 lệch 6° (xuyên 1) | Thùng Hải Cảng | 0 |
| g113 | 1 | **Súng Mảnh Sương** | Epic | syringe | 9 | 1 | 3 | 9 | 0 | Độc | — | 1 | 27 | Độc lan 1 mục tiêu gần khi chết | Event Mùa Sương | 0 |
| g114 | 1 | **Phi Đao Xưởng** | Epic | thrown | 6 | 1 | 5 | 8 | 0 | — | — | — | 30 | Phi đao cắm xuống sàn 3s gây sát thương chậm | Thùng Đồng Hồ | 0 |
| g115 | 1 | **Súng Đồng Hồ Bastion** | Legendary | burst | 6 | 3 | 1.8 | 10 | 1 | — | — | — | 32 | Bắn 3 viên tự dẫn nhẹ; viên thứ 3 +50% | Thùng Đồng Hồ | 0 |
| g116 | 1 | **Lục Cuối Ngày** | Mythic | revolver | 28 | 1 | 1.4 | 12 | all | — | — | — | 39 | Giết mục tiêu: nạp đòn kế +100% (nối tối đa x4) | Raid Mỏ Tâm Thạch | 0 |
| g201 | 2 | **Súng Săn Bến** | Common | shotgun | 5 | 6 | 1.3 | 6 | 0 | — | — | — | 39 | Chùm 6 viên hình quạt | Khởi đầu (offer slot 2) | 0 |
| g202 | 2 | **Súng Săn Cưa Nòng** | Common | shotgun | 5 | 8 | 1.1 | 5 | 0 | — | — | — | 44 | Chùm rộng, tầm ngắn | Money | 1,500 |
| g203 | 2 | **Tiểu Liên Xưởng** | Common | smg | 3 | 1 | 12 | 8 | 0 | — | — | — | 36 | Bắn nhanh, tản đạn | Money | 1,500 |
| g204 | 2 | **Súng Săn Hai Nòng** | Uncommon | shotgun | 4 | 7 | 1.5 | 6 | 0 | — | — | — | 42 | Chùm 7 viên | Money | 4,000 |
| g205 | 2 | **Tiểu Liên Gió** | Uncommon | smg | 3 | 1 | 14 | 8 | 0 | — | — | — | 42 | Tốc bắn cao, giật mạnh | Money | 4,000 |
| g206 | 2 | **Súng Đinh Liên** | Uncommon | smg | 3 | 1 | 16 | 7 | 0 | — | — | — | 48 | Đinh liên tục | Thùng Quân Dụng | 0 |
| g207 | 2 | **Súng Phun Hàn** | Rare | flame_s | 5 | 8 | 1.1 | 5 | 0 | Lửa | — | — | 44 | Chùm lửa, đốt 2s | Thùng Hải Cảng | 0 |
| g208 | 2 | **Súng Sóng Triều** | Rare | shotgun | 6 | 6 | 1.4 | 6 | 0 | Băng | — | — | 50 | Đẩy lùi + làm chậm 20% | Thùng Hải Cảng | 0 |
| g209 | 2 | **Tiểu Liên Điện** | Rare | smg | 4 | 1 | 11 | 8 | 0 | Điện | — | 1 | 44 | Sét nhảy 1 mục tiêu | Thùng Phòng Lạnh | 0 |
| g210 | 2 | **Súng Độc Nấm** | Rare | shotgun | 5 | 7 | 1.2 | 6 | 0 | Độc | — | — | 42 | Chùm độc, cộng dồn tầng | Thùng Quân Dụng | 0 |
| g211 | 2 | **Cưa Vòng** | Epic | sawblade | 12 | 1 | 4 | 6 | all | — | — | — | 48 | Lưỡi cưa quay xuyên mọi mục tiêu | Thùng Đồng Hồ | 0 |
| g212 | 2 | **Súng Săn Chùm Lửa** | Epic | shotgun | 7 | 6 | 1.3 | 6 | 0 | Lửa | 1 | — | 55 | Mỗi viên nổ nhỏ 1 ô | Money | 28,000 |
| g213 | 2 | **Tiểu Liên Băng Hà** | Epic | smg | 5 | 1 | 10 | 8 | 0 | Băng | — | — | 50 | Băng đạn nhanh, cộng 1 tầng lạnh/phát | Thùng Phòng Lạnh | 0 |
| g214 | 2 | **Súng Săn Mảnh Hồn** | Epic | shotgun | 5 | 9 | 1.2 | 6 | 1 | — | — | — | 54 | Mảnh xuyên 1 | Event Mùa Sương | 0 |
| g215 | 2 | **Súng Bão Mảnh** | Legendary | shotgun | 4 | 14 | 1.2 | 6 | 1 | — | — | — | 67 | 14 viên, tản đều, xuyên 1 | Thùng Quân Dụng | 0 |
| g216 | 2 | **Súng Mưa Kim** | Mythic | smg | 4 | 1 | 22 | 8 | 1 | — | — | — | 88 | Bắn tăng dần tốc độ (rate +60% sau 3s) | Raid Nhà Thờ Sương | 0 |
| g301 | 3 | **Trường Tự Động** | Common | rifle | 11 | 1 | 6 | 11 | 1 | — | — | — | 66 | Cân bằng | Khởi đầu (offer slot 3) | 0 |
| g302 | 3 | **Carbine Cảnh Vệ** | Common | rifle | 8 | 1 | 8 | 11 | 0 | — | — | — | 64 | Nhịp nhanh | Money | 2,100 |
| g303 | 3 | **Trường Bán Tự Động** | Common | dmr | 22 | 1 | 3 | 13 | 1 | — | — | — | 66 | Đạn nặng, nhịp chậm | Money | 2,100 |
| g304 | 3 | **Trường Chiến Đấu** | Uncommon | rifle | 12 | 1 | 6 | 12 | 1 | — | — | — | 72 | Xuyên 1 | Money | 5,600 |
| g305 | 3 | **Trường Hơi** | Uncommon | rifle | 8 | 1 | 9 | 11 | 0 | — | — | — | 72 | Tốc bắn cao | Money | 5,600 |
| g306 | 3 | **Bắn Tỉa Nhẹ** | Uncommon | sniper | 46 | 1 | 1.6 | 15 | 2 | — | — | — | 74 | Tầm xa, xuyên 2 | Money | 5,600 |
| g307 | 3 | **Bắn Tỉa Xuyên** | Rare | sniper | 77 | 1 | 1.1 | 16 | 3 | — | — | — | 85 | Tầm xa, xuyên 3 | Thùng Hải Cảng | 0 |
| g308 | 3 | **Trường Truy Đuổi** | Rare | rifle | 10 | 1 | 7.5 | 12 | 0 | — | — | — | 75 | Đạn tự dẫn hướng | Thùng Đồng Hồ | 0 |
| g309 | 3 | **Trường Tia** | Rare | laser | 10 | 1 | 7 | 13 | all | — | — | — | 70 | Tia xanh xuyên mọi mục tiêu | Thùng Phòng Lạnh | 0 |
| g310 | 3 | **Trường Cực Lạnh** | Rare | rifle | 12 | 1 | 6 | 12 | 1 | Băng | — | — | 72 | Tích lạnh, vỡ băng +30% sát thương | Thùng Phòng Lạnh | 0 |
| g311 | 3 | **Trường Sét Chuỗi** | Epic | arc | 13 | 1 | 6.5 | 11 | 0 | Điện | — | 3 | 84 | Sét nhảy 3 mục tiêu | Thùng Phòng Lạnh | 0 |
| g312 | 3 | **Trường Phân Tử** | Epic | rifle | 17 | 1 | 5 | 12 | 0 | — | 1.2 | — | 85 | Đạn nổ nhỏ 1.2 ô | Thùng Quân Dụng | 0 |
| g313 | 3 | **Trường Độc Khí** | Epic | rifle | 14 | 1 | 6 | 12 | 1 | Độc | — | — | 84 | Độc cộng dồn, lan khi chết | Thùng Quân Dụng | 0 |
| g314 | 3 | **Trường Nhiệt** | Epic | rifle | 14 | 1 | 6 | 12 | 1 | Lửa | — | — | 84 | Đốt 3s, cháy lan | Thùng Hải Cảng | 0 |
| g315 | 3 | **Súng Tia Bình Minh** | Legendary | laser | 13 | 1 | 8 | 14 | all | — | — | — | 104 | Tia xuyên mọi mục tiêu; Thử Bắn tại sảnh | Thùng Đồng Hồ | 0 |
| g316 | 3 | **Trường Mặt Trăng Mất** | Mythic | dmr | 33 | 1 | 3.5 | 17 | all | — | — | — | 116 | Đạn xuyên mọi mục tiêu; chí mạng nối lại 0.2s nhịp | Raid Trạm Thủy Triều | 0 |
| g401 | 4 | **Súng Máy Quay Nòng** | Common | minigun | 6 | 1 | 20 | 10 | 2 | — | — | — | 120 | Quay nòng 0.5s, xả liên tục | Khởi đầu (offer slot 4) | 0 |
| g402 | 4 | **Súng Máy Hạng Nặng** | Common | minigun | 5 | 1 | 22 | 10 | 2 | — | — | — | 110 | Nặng hơn, quay nòng 0.6s | Money | 3,000 |
| g403 | 4 | **Lựu Pháo** | Uncommon | launcher | 55 | 1 | 1.8 | 10 | 0 | — | 2.5 | — | 99 | Nổ lan 2.5 ô | Money | 8,000 |
| g404 | 4 | **Súng Phun Lửa** | Uncommon | flamethrower | 10 | 1 | 10 | 4.5 | 0 | Lửa | — | — | 100 | Hình nón đốt 2s; không xuyên | Money | 8,000 |
| g405 | 4 | **Gatling Xích** | Rare | minigun | 6 | 1 | 25 | 10 | 2 | — | — | — | 150 | Quay nòng 1s, xả mạnh | Money | 24,000 |
| g406 | 4 | **Súng Hồ Quang** | Rare | arc | 15 | 1 | 8 | 8 | 0 | Điện | — | 3 | 120 | Sét nhảy 3 mục tiêu | Thùng Phòng Lạnh | 0 |
| g407 | 4 | **Pháo Neo** | Rare | launcher | 105 | 1 | 1.2 | 9 | 0 | — | 1.5 | — | 126 | Kéo mục tiêu lại gần | Thùng Hải Cảng | 0 |
| g408 | 4 | **Pháo Hồn** | Rare | launcher | 57 | 1 | 2 | 10 | 0 | — | 1.5 | — | 114 | Hồn tự dẫn nổ lan 1.5 ô | Thùng Quân Dụng | 0 |
| g409 | 4 | **Súng Băng Hà Nặng** | Epic | flamethrower | 11 | 1 | 12 | 5 | 0 | Băng | — | — | 132 | Phun hơi lạnh hình nón, đóng băng nhanh | Thùng Phòng Lạnh | 0 |
| g410 | 4 | **Súng Độc Khí Nặng** | Epic | flamethrower | 11 | 1 | 12 | 5 | 0 | Độc | — | — | 132 | Phun mây độc, tồn tại 2s trên sàn | Thùng Quân Dụng | 0 |
| g411 | 4 | **Súng Từ Trường** | Epic | railgun | 145 | 1 | 1 | 16 | all | Điện | — | — | 145 | Tia xuyên mọi mục tiêu + choáng 0.3s | Thùng Đồng Hồ | 0 |
| g412 | 4 | **Pháo Nhiệt Hạch** | Epic | launcher | 89 | 1 | 1.5 | 10 | 0 | Lửa | 3 | — | 134 | Nổ lửa lớn 3 ô | Thùng Hải Cảng | 0 |
| g413 | 4 | **Đại Pháo Tâm Thạch** | Legendary | launcher | 116 | 1 | 1.4 | 11 | 0 | — | 3 | — | 162 | Pháo tinh thể: nổ lan 3 ô + mảnh | Raid Mỏ Tâm Thạch | 0 |
| g414 | 4 | **Giáo Quang** | Legendary | laser | 7 | 1 | 25 | 9 | all | — | — | — | 175 | Tia liên tục xuyên mọi mục tiêu | Thùng Đồng Hồ | 0 |
| g415 | 4 | **Lưỡi Sương** | Legendary | melee_wave | 38 | 1 | 4.5 | 5.5 | all | — | — | — | 171 | Sóng chém; mỗi 4 nhát có sóng lớn | Thùng Hải Cảng | 0 |
| g416 | 4 | **Súng Tận Thế Sương** | Mythic | launcher | 151 | 1 | 1.2 | 12 | 0 | — | 3.5 | 2 | 181 | Nổ dây chuyền: viên nổ sinh 2 vụ nổ phụ | Raid Nhà Thờ Sương | 0 |

### 8.5 Nâng cấp +N (0 → +10), perk, chip
- Mỗi +1 = **+6% sát thương** (tối đa +60%). Mốc: **+3** mở 1 ô perk phụ (nếu súng có < 3) · **+5** mở **ô Chip** · **+7** mở **đặc tính ký hiệu** của súng (+25% hiệu ứng đặc trưng, ví dụ bán kính nổ) · **+10** *Tinh Luyện* (viền ánh sáng + 1 perk nhân đôi giá trị).
- **Giá Money** lên +N: `giá_gốc × 0.2 × 1.7^(N−1)` (làm tròn xuống), với `giá_gốc` = `price_money` của súng (nếu 0 — súng khởi đầu/Mythic — dùng giá gốc của độ hiếm ở bảng 8.2; Mythic dùng 60,000). Từ **+4** cần thêm **Mảnh súng** = `giá_trị_mảnh_độ_hiếm × (N − 3)`. Ví dụ súng giá gốc 12,000: +1 = 2,400; +2 = 4,080; +3 = 6,936; +4 = 11,791 (+5 mảnh); +5 = 20,045 (+10 mảnh)…
- **Mảnh súng:** nhận khi trúng súng đã có (= `frag_value` độ hiếm) hoặc phân rã súng không dùng.
- **Perk** (20): súng Uncommon trở lên có ô perk (số ô theo bảng 8.2); gán ngẫu nhiên lúc nhận; **Đổi perk** tốn 50% giá gốc +25% mỗi lần liên tiếp (reset khi đổi súng); perk hiếm cần súng độ hiếm ≥ yêu cầu.
| # | Perk | Hiệu ứng | Độ hiếm tối thiểu |
|---|---|---|---|
| 1 | **Lucky** | 10% xác suất ×2 sát thương | Uncommon |
| 2 | **Thợ Săn** | +10% sát thương lên zombie to (elite/boss) | Uncommon |
| 3 | **Nhặt Nhạnh** | +5% Diamond rơi | Uncommon |
| 4 | **Nhanh Tay** | +8% tốc bắn | Uncommon |
| 5 | **Xuyên Phá** | +1 xuyên | Rare |
| 6 | **Bền Bỉ** | +5% máu tối đa | Rare |
| 7 | **Chí Mạng** | +6% xác suất chí mạng | Rare |
| 8 | **Tầm Xa** | +10% tầm | Rare |
| 9 | **Nhiệt Độ** | +25% hiệu lực nguyên tố | Rare |
| 10 | **Hút Đạn** | Hạ gục: 10% xác suất hồi 1% máu | Rare |
| 11 | **Nổ Lan** | +0.5 ô bán kính nổ (nếu có nổ) | Epic |
| 12 | **Chuỗi Dài** | +1 nhảy chain (nếu có chain) | Epic |
| 13 | **Đạn Lạnh** | +1 tầng lạnh mỗi 5 phát | Epic |
| 14 | **Giết Liên Hoàn** | Hạ gục: +8% tốc bắn 3s (cộng 3 lần) | Epic |
| 15 | **Kỹ Năng Nhanh** | −5% hồi chiêu Q/E/R | Epic |
| 16 | **Bất Tử Ngắn** | Dưới 20% máu: khiên 15% (60s hồi) | Legendary |
| 17 | **Gương Phản** | 8% xác suất đạn nảy 1 lần | Legendary |
| 18 | **Cơn Thịnh Nộ** | Sau mỗi 100 kill +5% sát thương cộng dồn đến 25% (hết trận) | Legendary |
| 19 | **Nhân Đôi** | 3% xác suất bắn thêm 1 phát miễn phí | Legendary |
| 20 | **Mắt Boss** | +12% sát thương lên boss | Epic |
- **Chip (mod)** (9): 1 ô mở ở +5. Chip nhận từ Thùng Chip và mua bằng Money (2,500). Gắn/tháo miễn phí.
| # | Chip | Hiệu ứng | Đánh đổi |
|---|---|---|---|
| 1 | **Chip Xuyên** | +1 xuyên | −6% sát thương |
| 2 | **Chip Chuỗi** | +1 chain (40% sát thương) | −10% sát thương |
| 3 | **Chip Nổ** | Nổ 0.8 ô (60% sát thương) | −12% sát thương trực tiếp |
| 4 | **Lõi Lửa** | Đổi nguyên tố sang Lửa (hoặc cộng thêm +25% hiệu lực) | −5% sát thương |
| 5 | **Lõi Băng** | → Băng | −5% sát thương |
| 6 | **Lõi Điện** | → Điện | −5% sát thương |
| 7 | **Lõi Độc** | → Độc | −5% sát thương |
| 8 | **Chip Chí Mạng** | +8% xác suất chí mạng | −4% tốc bắn |
| 9 | **Chip Tầm** | +15% tầm | −3% sát thương |

### 8.6 Nguyên tố (4) và phản ứng
| Nguyên tố | Trạng thái | Tác dụng |
|---|---|---|
| Lửa | Burn | Đốt 3 s: 25%/s sát thương phát bắn gây ra, tối đa 3 tầng (làm mới thời gian) |
| Băng | Chill | Mỗi tầng −8% tốc; đủ 5 tầng → **đóng băng 1.5 s** (miễn nhiễm 6 s; boss chỉ chậm tối đa 40%) |
| Điện | Shock | Sét nhảy tới 2 mục tiêu trong 3 ô với 40% sát thương; 15% choáng 0.4 s |
| Độc | Poison | Mỗi tầng 8%/s trong 4 s, tối đa 5 tầng; khi chết 50% độc lan sang mục tiêu gần |

| Phản ứng | Điều kiện | Hiệu ứng |
|---|---|---|
| Tan Chảy | Lửa + mục tiêu đang Lạnh | Xóa tầng lạnh, +30% sát thương phát đó |
| Vỡ Băng | Điện/Nổ + mục tiêu đang Đóng băng | Băng vỡ gây 150% sát thương phát đó cho mục tiêu và 60% lan 1.5 ô |
| Pháo Hoa Độc | Lửa + mục tiêu đang Độc | Khi mục tiêu chết: nổ khí độc 1.5 ô (200% DoT còn lại) |
| Dẫn Điện | Điện + mục tiêu đang Độc/Ướt | DoT hiện có nhảy theo sét sang mục tiêu gần |
- Boss: hiệu ứng khống chế giảm 75%; DoT nguyên tố đầy đủ. Zombie có kháng nguyên tố riêng (bảng 10.1).

### 8.7 Quy tắc dữ liệu súng (schema JSON)
```json
{ "id": "g101", "slot": 1, "name_key": "WPN_G101", "rarity": "common", "archetype": "pistol",
  "dmg": 7, "pellets": 1, "fire_rate": 3.0, "range_tiles": 9, "pierce": 0,
  "element": "none", "aoe_radius_tiles": 0, "chain": 0, "perk_slots": 0, "mod_slots": 1,
  "price_money": 0, "frag_value": 1, "source": "starter",
  "upgrade": { "max_plus": 10, "dmg_per_plus_permyriad": 600, "special_plus_levels": [3, 5, 7, 10] },
  "sprite": "gun_g101" }
```
(`fire_rate` đổi sang số tick giữa 2 phát khi nạp: `ticks = round(30 / fire_rate)`; không dùng float trong sim.)

---

## 9. Class (14), kỹ năng và cây Mastery

### 9.1 Quy tắc chung [chốt]
- **Q/E/R mở đủ từ class Lv1** (sau khi sở hữu class); **Ult T mở ở class Lv10**. Cây mastery **chỉ cộng chỉ số/buff**, không mở kỹ năng.
- Class có **cấp riêng** (XP kiếm khi chơi bằng class đó), **trần Lv50**; mỗi cấp từ Lv2 cho **1 điểm mastery** → **49 điểm**. Cây có 3 nhánh × 6 nốt × 3 cấp = 54 cấp; **mỗi cấp tốn 1 điểm**; nốt 6 (Đỉnh Cao) cần **≥ 10 điểm đã đặt trong nhánh đó**. Không thể full cây → luôn phải chọn. Đặt lại (respec) miễn phí; có nút "Tự động" theo nhánh đề xuất.
- **XP class:** `XP(Lv → Lv+1) = round(120 × Lv^1.4)`. XP nhận cuối trận = `50 × wave_đạt + 400 × boss_hạ`, ×1.5 Hard, + `xp_pct` pet.
- **4 class miễn phí khởi đầu:** Vệ Binh, Xạ Thủ, Quân Y, Cơ Khí Sư. Còn lại mua Money (6,000–25,000) hoặc **Thẻ class** từ thùng (đổi thẻ = mở khóa).
- **Passive** luôn bật. Class chọn trước trận; không đổi giữa trận. Mỗi class có sprite thân riêng (mục 15.4).
- **Vai trò → ngân sách cân bằng:** Tank/Support S=0.8 · Bruiser/Control/Engineer S=1.0 · Assault S=1.2. Ngân sách mỗi kỹ năng `S × cd × tỉ_lệ_slot` (Q 35% · E 30% · R 35%); Ult `40 ws × t/70`. Bảng số trong 9.2 đã áp dụng sẵn; **không cần tính lại**, chỉ cần cài đặt đúng.
- **Trần cứng:** giảm sát thương ≤ 60%; giảm hồi chiêu ≤ 40%; khống chế ≤ 4 s (boss ×0.25); tốc chạy +≤ 40%.
- Cách đọc số liệu kỹ năng: **"% DPS súng"** = % của DPS súng đang cầm (7.2); **"ô"** = đơn vị ô; thời gian ở giây.

### 9.2 Bảng 14 class
| ID | Class | Vai trò | Mở khóa | HP | Giảm sát thương | Tốc chạy (ô/s) | Hệ số sát thương súng | Passive |
|---|---|---|---|---|---|---|---|---|
| c01 | **Vệ Binh** | Tank | Miễn phí (khởi đầu) | 135 | 15% | 4.2 | ×0.8 | **Tường Thép**: Giảm 12% sát thương nhận; đứng yên 1.5s → thêm 8%. |
| c02 | **Cuồng Đao** | Bruiser | 6,000 Money | 110 | 8% | 4.5 | ×0.88 | **Khát Máu**: Hồi 3% sát thương gây ra thành máu (giảm còn 1% lên boss). |
| c03 | **Xạ Thủ** | Assault | Miễn phí (khởi đầu) | 90 | 0% | 4.5 | ×0.96 | **Tập Trung**: Bắn liên tiếp một mục tiêu: +1% sát thương mỗi phát trúng, tối đa +10%. |
| c04 | **Pháo Thủ** | Assault | 12,000 Money | 90 | 0% | 4.5 | ×0.96 | **Mảnh Văng**: Bán kính nổ +15%; vụ nổ có 10% bắn mảnh phụ. |
| c05 | **Săn Đêm** | Assault | 12,000 Money | 90 | 0% | 4.5 | ×0.96 | **Dấu Săn**: Phát bắn đầu vào mục tiêu đầy máu +25% sát thương; sát thương lên elite +8%. |
| c06 | **Sát Thủ Bóng** | Assault | 25,000 Money | 90 | 0% | 4.5 | ×0.96 | **Bước Bóng**: Tốc chạy +10%; đòn đầu tiên sau khi lướt +20% sát thương. |
| c07 | **Hỏa Công** | Assault | 25,000 Money | 90 | 0% | 4.5 | ×0.96 | **Lửa Dai**: Thời gian đốt +30%; sát thương lửa +8%. |
| c08 | **Băng Sư** | Control | 25,000 Money | 110 | 0% | 4.5 | ×0.92 | **Hơi Lạnh**: Đòn thường cộng 1 tầng lạnh; aura làm chậm zombie gần 8%. |
| c09 | **Điện Sư** | Control | 25,000 Money | 110 | 0% | 4.5 | ×0.92 | **Tích Điện**: Mỗi 10 phát trúng tạo sét lan; sét lan nhảy thêm 1 mục tiêu. |
| c10 | **Dược Sư** | Control | 25,000 Money | 110 | 0% | 4.5 | ×0.92 | **Độc Tố**: Độc cộng dồn tối đa +1 tầng; hồi nhận từ đồng đội +5%. |
| c11 | **Quân Y** | Support | Miễn phí (khởi đầu) | 125 | 4% | 4.6 | ×0.88 | **Tay Nghề**: Hồi máu nhận +20%; tốc độ cứu đồng đội +30%. |
| c12 | **Cơ Khí Sư** | Engineer | Miễn phí (khởi đầu) | 105 | 4% | 4.4 | ×0.91 | **Thợ Cả**: Tháp +15% máu; giảm 10% giá đặt tháp. |
| c13 | **Chỉ Huy** | Support | 12,000 Money | 125 | 4% | 4.6 | ×0.88 | **Quân Lệnh**: Đồng đội trong 6 ô +5% sát thương; bản thân +3%. |
| c14 | **Gọi Hồn** | Engineer | 25,000 Money | 105 | 4% | 4.4 | ×0.91 | **Tín Đồ Sương**: Thời gian tồn tại hồn +10%; hồn chết hồi 3% máu cho bạn. |

**Kỹ năng đặt tháp/bẫy** (tốn Diamond khi đặt; giá cơ sở ở wave 1 ở cột "Giá Diamond"): c04 E, c05 E, c11 E, c12 Q, c12 E. Mọi kỹ năng khác không tốn Diamond.

### 9.3 Kỹ năng Q / E / R / T của 14 class (56 kỹ năng)
| Class | Phím | Kỹ năng | Hồi chiêu (s) | Giá Diamond | Mô tả (số liệu) |
|---|---|---|---|---|---|
| c01 Vệ Binh | Q | **Đập Khiên** | 8 | — | Đập khiên hình nón: gây 71% DPS súng (1s) và choáng 0.9s mục tiêu trúng. |
| c01 Vệ Binh | E | **Khiêu Khích** | 16 | — | Thu hút zombie trong 5 ô trong 3s (taunt) và giảm 56% sát thương nhận trong 4s. |
| c01 Vệ Binh | R | **Tường Khiên** | 28 | — | Dựng khiên cho đồng đội trong 6 ô: hấp thụ 42% máu tối đa (4 người). |
| c01 Vệ Binh | T | **Pháo Đài Sống** | nạp ult (~75s) | — | 8s: giảm 60% sát thương nhận, thu hút bầy, mỗi giây dội sóng gây ×6.6 DPS súng quanh mình (6 mục tiêu). |
| c02 Cuồng Đao | Q | **Chém Xoáy** | 7 | — | Xoay chém 360°: gây 104% DPS súng lên mỗi mục tiêu (4 mục tiêu). |
| c02 Cuồng Đao | E | **Lao Tới** | 14 | — | Lướt tới 5 ô (không thể bị chặn), gây 155% DPS súng lên đường đi. |
| c02 Cuồng Đao | R | **Cuồng Nộ** | 26 | — | 8s: tăng 68% sát thương; hồi 61% máu tối đa. |
| c02 Cuồng Đao | T | **Đại Huyết Chiến** | nạp ult (~70s) | — | Gầm lên: gây ×6.8 DPS súng (6 mục tiêu), +140% sát thương trong 10s và hồi 67% máu tối đa. |
| c03 Xạ Thủ | Q | **Loạt Đạn Phủ** | 8 | — | Xả một loạt đạn hình quạt: 177% DPS súng lên mỗi mục tiêu (3 mục tiêu). |
| c03 Xạ Thủ | E | **Đạn Xuyên** | 15 | — | 5s: tăng 65% sát thương súng; đạn xuyên thêm 2 mục tiêu; kèm tia phụ gây 92% DPS súng (4 mục tiêu). |
| c03 Xạ Thủ | R | **Mưa Chì** | 28 | — | Vùng đạn rơi 5s (bán kính 3 ô): 93% DPS súng mỗi giây (5 mục tiêu). |
| c03 Xạ Thủ | T | **Điểm Xạ** | nạp ult (~70s) | — | Khóa mục tiêu mạnh nhất: bắn ×26.0 DPS súng một phát; 8s sau đó +150% sát thương và tốc bắn. |
| c04 Pháo Thủ | Q | **Lựu Đạn** | 8 | — | Ném lựu đạn nổ sau 1s: 120% DPS súng (5 mục tiêu). |
| c04 Pháo Thủ | E | **Mìn Dán** | 16 | 60 | Đặt mìn dính, nổ khi bị chạm hoặc sau 8s: 147% DPS súng (4 mục tiêu), làm chậm 2.0s. |
| c04 Pháo Thủ | R | **Pháo Kích** | 30 | — | Gọi loạt pháo trong 3s: 213% DPS súng (8 mục tiêu), choáng 1.8s. |
| c04 Pháo Thủ | T | **Oanh Tạc** | nạp ult (~75s) | — | Thả cơn mưa bom diện rộng: ×6.8 DPS súng (10 mục tiêu) và đốt 31%/s trong 6s. |
| c05 Săn Đêm | Q | **Phát Súng Sâu** | 7 | — | Phát đạn xuyên: 108% DPS súng (3 mục tiêu), làm chậm 0.9s. |
| c05 Săn Đêm | E | **Bẫy Kẹp** | 15 | 58 | Đặt bẫy: trói 3.4s các mục tiêu (3) và gây 114% DPS súng. |
| c05 Săn Đêm | R | **Dấu Tử** | 28 | — | Đánh dấu mục tiêu 8s: mục tiêu chịu thêm 82% sát thương từ cả đội. |
| c05 Săn Đêm | T | **Phát Bắn Định Mệnh** | nạp ult (~80s) | — | Phát đạn một mục tiêu: ×34.3 DPS súng; mục tiêu < 25% máu chết ngay (trừ boss). |
| c06 Sát Thủ Bóng | Q | **Phi Đao Bóng** | 6 | — | Phóng 3 phi đao: 133% DPS súng lên mỗi mục tiêu (3 mục tiêu). |
| c06 Sát Thủ Bóng | E | **Lướt Bóng** | 12 | — | Lướt 6 ô, bất tử trong lúc lướt; gây 114% DPS súng lên mục tiêu trên đường. |
| c06 Sát Thủ Bóng | R | **Ẩn Thân** | 24 | — | 4s: giảm 60% sát thương nhận (zombie mất mục tiêu), sau đó +118% sát thương trong 6s. |
| c06 Sát Thủ Bóng | T | **Vũ Điệu Lưỡi Hái** | nạp ult (~65s) | — | Dịch chuyển tức thời giữa 6 mục tiêu, chém: ×11.4 DPS súng mỗi mục tiêu. |
| c07 Hỏa Công | Q | **Cầu Lửa** | 8 | — | Cầu lửa nổ: 88% DPS súng (3 mục tiêu) và đốt 25%/s trong 4s. |
| c07 Hỏa Công | E | **Tường Lửa** | 16 | — | Dựng đường lửa dài 6 ô trong 6s: 33% DPS súng mỗi giây (6 mục tiêu). |
| c07 Hỏa Công | R | **Bão Lửa** | 28 | — | Lốc lửa quét quanh: 145% DPS súng (6 mục tiêu) và đốt 40%/s 6s. |
| c07 Hỏa Công | T | **Hỏa Ngục** | nạp ult (~75s) | — | Phun biển lửa quanh mình: ×4.2 DPS súng (10 mục tiêu) và đốt 79%/s 6s. |
| c08 Băng Sư | Q | **Lao Băng** | 8 | — | Phóng tinh thể xuyên: 88% DPS súng (3 mục tiêu), làm chậm 1.2s. |
| c08 Băng Sư | E | **Vòng Đóng Băng** | 16 | — | Vòng băng bán kính 4 ô: đóng băng 2.4s (6 mục tiêu) và gây 30% DPS súng. |
| c08 Băng Sư | R | **Bão Tuyết** | 28 | — | Bão tuyết 6s: 25% DPS súng mỗi giây (7 mục tiêu), làm chậm 2.6s. |
| c08 Băng Sư | T | **Kỷ Băng Hà** | nạp ult (~75s) | — | Đóng băng cả vùng 4.0s (12 mục tiêu); băng vỡ gây ×5.0 DPS súng. |
| c09 Điện Sư | Q | **Tia Sét** | 7 | — | Sét nhảy 4 mục tiêu: 104% DPS súng mỗi mục tiêu. |
| c09 Điện Sư | E | **Cột Tĩnh Điện** | 15 | — | Cột điện choáng 1.9s (4 mục tiêu) và gây 96% DPS súng. |
| c09 Điện Sư | R | **Lồng Sét** | 28 | — | Lồng sét 6s: 39% DPS súng mỗi giây (6 mục tiêu), choáng 1.8s lúc đóng lồng. |
| c09 Điện Sư | T | **Bão Sét** | nạp ult (~70s) | — | Cơn bão giáng sét: ×5.5 DPS súng (10 mục tiêu), choáng 4.0s. |
| c10 Dược Sư | Q | **Bình Độc** | 8 | — | Ném bình độc: 26% DPS súng mỗi giây trong 5s (4 mục tiêu). |
| c10 Dược Sư | E | **Thuốc Kích Thích** | 16 | — | Cho 2 người: +27% sát thương/tốc 6s và hồi 18% máu tối đa. |
| c10 Dược Sư | R | **Đám Mây Độc** | 28 | — | Mây độc 7s: 26% DPS súng mỗi giây (8 mục tiêu), làm chậm 1.4s. |
| c10 Dược Sư | T | **Dịch Bệnh** | nạp ult (~75s) | — | Lây độc lên 12 mục tiêu: 64%/s trong 10s; thuốc giải hồi 55% máu cho 3 người. |
| c11 Quân Y | Q | **Băng Bó** | 7 | — | Hồi 18% máu tối đa cho 2 đồng đội gần nhất (hoặc bản thân). |
| c11 Quân Y | E | **Trạm Cứu Thương** | 18 | 64 | Đặt trạm 8s: hồi 22% máu tối đa (3 người), kèm khiên 6%. |
| c11 Quân Y | R | **Máy Sốc Tim** | 30 | — | Hồi sinh 1 đồng đội gục (hoặc hồi cả đội 21% máu) — hồi sinh kèm 3s bất tử. |
| c11 Quân Y | T | **Thiên Sứ Trắng** | nạp ult (~80s) | — | Hào quang 6s: hồi 78% máu, khiên 86%, giảm 56% sát thương nhận cho 4 người. |
| c12 Cơ Khí Sư | Q | **Tháp Súng** | 10 | 29 | Đặt tháp tự động 15s: bắn 39% DPS súng của bạn. |
| c12 Cơ Khí Sư | E | **Hàng Rào Điện** | 16 | 60 | Dựng hàng rào 8s: 14% DPS súng mỗi giây (5 mục tiêu), làm chậm 1.4s. |
| c12 Cơ Khí Sư | R | **Robot Chiến Đấu** | 30 | — | Triệu hồi robot 25s: 49% DPS súng/giây, và khiên 57% cho bạn. |
| c12 Cơ Khí Sư | T | **Pháo Đài Tự Động** | nạp ult (~80s) | — | Dựng 3 tháp mạnh 20s: 102% DPS súng/giây mỗi tháp; tháp bắn nhanh +18%. |
| c13 Chỉ Huy | Q | **Chỉ Điểm** | 8 | — | Chỉ điểm mục tiêu: cả đội +12% sát thương 5s (3 người) và bắn 67% DPS súng. |
| c13 Chỉ Huy | E | **Hô Xung Phong** | 16 | — | 6s: 4 người +19% tốc chạy và tốc bắn. |
| c13 Chỉ Huy | R | **Tiếp Tế** | 28 | — | Thả thùng tiếp tế: hồi 15% máu, khiên 25% (4 người). |
| c13 Chỉ Huy | T | **Không Kích Chỉ Huy** | nạp ult (~75s) | — | Gọi không kích: ×5.1 DPS súng (10 mục tiêu); 10s sau đó cả đội +50% sát thương. |
| c14 Gọi Hồn | Q | **Hồn Chiến** | 9 | — | Gọi 2 hồn 12s: mỗi hồn bắn 22% DPS súng của bạn mỗi giây. |
| c14 Gọi Hồn | E | **Ma Trói** | 16 | — | Xích hồn trói 2.1s (5 mục tiêu) và gây 25%/s trong 3s. |
| c14 Gọi Hồn | R | **Hồn Hộ Vệ** | 28 | — | Gọi 3 hồn 15s (18% DPS súng/giây mỗi hồn) và khiên 49% cho 2 người. |
| c14 Gọi Hồn | T | **Quân Đoàn Sương** | nạp ult (~80s) | — | Gọi 5 hồn lớn 20s: mỗi hồn 76% DPS súng/giây. |

**Nạp Ult (T)** theo class:
| Class | T: nạp/1 đơn vị sát thương | T: năng lượng mỗi kill | T: thời gian nạp tham chiếu (s) |
|---|---|---|---|
| c01 Vệ Binh | 93.3 | 40.0 | 75 |
| c02 Cuồng Đao | 100.0 | 42.9 | 70 |
| c03 Xạ Thủ | 100.0 | 42.9 | 70 |
| c04 Pháo Thủ | 93.3 | 40.0 | 75 |
| c05 Săn Đêm | 87.5 | 37.5 | 80 |
| c06 Sát Thủ Bóng | 107.7 | 46.2 | 65 |
| c07 Hỏa Công | 93.3 | 40.0 | 75 |
| c08 Băng Sư | 93.3 | 40.0 | 75 |
| c09 Điện Sư | 100.0 | 42.9 | 70 |
| c10 Dược Sư | 93.3 | 40.0 | 75 |
| c11 Quân Y | 87.5 | 37.5 | 80 |
| c12 Cơ Khí Sư | 87.5 | 37.5 | 80 |
| c13 Chỉ Huy | 93.3 | 40.0 | 75 |
| c14 Gọi Hồn | 87.5 | 37.5 | 80 |

**HP gốc & thời lượng vật đặt/triệu hồi** (HP gốc ở wave 1; nhân `(10000 + 600·(w − 1))/10000` theo wave lúc đặt/triệu hồi; `hp = 0` = vật kích hoạt một lần, zombie không nhắm):
| ID | Vật đặt/triệu hồi | Loại | HP gốc |
|---|---|---|---|
| `c04.sticky_mine` | Mìn Dán (Pháo Thủ E) | bẫy | 0 (kích hoạt một lần) |
| `c05.jaw_trap` | Bẫy Kẹp (Săn Đêm E) | bẫy | 0 (kích hoạt một lần) |
| `c11.med_station` | Trạm Cứu Thương (Quân Y E) | trạm | 150 |
| `c12.gun_turret` | Tháp Súng (Cơ Khí Sư Q) | tháp | 150 |
| `c12.electric_fence` | Hàng Rào Điện (Cơ Khí Sư E) | rào | 200 |
| `c12.ult_turret` | Tháp của Pháo Đài Tự Động (Cơ Khí Sư T), mỗi tháp | tháp | 300 |
| `c12.combat_robot` | Robot Chiến Đấu (Cơ Khí Sư R) — triệu hồi đi theo | triệu hồi | 120 |
| `c14.spirit` | Hồn (Gọi Hồn Q/R/T), mỗi hồn | triệu hồi | 60 |
Zombie nhắm vật đặt như mục tiêu thường; Ký Sinh (z10) bám được tháp/robot/người.

### 9.4 Cây Mastery của 14 class
Mỗi nhánh có kiểu: **A Tấn Công**, **B Phòng Thủ**, **C Kỹ Thuật**. Cột "Nốt" 1–6 từ trên xuống. Giá trị = `per_rank × cấp (0–3)` cộng dồn.
Từ điển chỉ số (cộng vào `modifiers` của trận): `weapon_dmg_pct` sát thương súng · `skill_dmg_pct` sát thương kỹ năng · `crit_chance_pct` tỉ lệ chí mạng · `q_power_pct / e_power_pct / r_power_pct / ult_power_pct` độ mạnh kỹ năng tương ứng (sát thương/hồi/khiên/thời lượng — tùy kỹ năng) · `hp_pct` HP tối đa · `dr_pct` giảm sát thương · `regen_pct_s` hồi % HP tối đa mỗi giây · `last_stand_s` +giây Last Stand · `cd_reduction_pct` giảm hồi chiêu · `move_speed_pct` tốc chạy · `pickup_radius_pct` bán kính hút · `ult_charge_pct` tốc nạp Ult · `sig_*` nốt đặc trưng của class (mô tả ngay trong ô).

**c01 · Vệ Binh** — nhánh A **Lá Chắn** (Tấn Công) · B **Bức Tường** (Phòng Thủ) · C **Thủ Lĩnh** (Kỹ Thuật)

| Nốt | A: Lá Chắn | B: Bức Tường | C: Thủ Lĩnh |
|---|---|---|---|
| 1 | Đạn Chắc: `weapon_dmg_pct` +1.6%/cấp | Thể Trạng: `hp_pct` +3.9%/cấp | Tập Luyện: `cd_reduction_pct` +2%/cấp |
| 2 | Kỹ Năng Mạnh: `skill_dmg_pct` +2.4%/cấp | Giáp Nhẹ: `dr_pct` +1.56%/cấp | Chân Nhẹ: `move_speed_pct` +1.5%/cấp |
| 3 | Nhắm Chuẩn: `crit_chance_pct` +1.2%/cấp | Hồi Phục: `regen_pct_s` +0.52%HP/s/cấp | Nam Châm: `pickup_radius_pct` +6%/cấp |
| 4 | Phản Đòn: Sát thương phản lên zombie cận chiến +2.4%/cấp | Giáp Dày: Giáp tăng khi trúng đòn +1.56%/cấp | Khí Thế: Phạm vi taunt +5%/cấp |
| 5 | Cường Hóa Đập Khiên: `q_power_pct` +4.8%/cấp | Củng Cố Khiêu Khích: `e_power_pct` +7.8%/cấp | Tối Ưu Tường Khiên: `r_power_pct` +6%/cấp |
| 6 (Đỉnh Cao, cần ≥10 điểm trong nhánh) | Đỉnh Cao: Pháo Đài Sống: `ult_power_pct` +6.4%/cấp | Bất Khuất: `last_stand_s` +1.5s Last Stand thêm/cấp | Đỉnh Cao: Nạp Ult Nhanh: `ult_charge_pct` +5%/cấp |

**c02 · Cuồng Đao** — nhánh A **Lưỡi Đao** (Tấn Công) · B **Da Thịt** (Phòng Thủ) · C **Khí Huyết** (Kỹ Thuật)

| Nốt | A: Lưỡi Đao | B: Da Thịt | C: Khí Huyết |
|---|---|---|---|
| 1 | Đạn Chắc: `weapon_dmg_pct` +2%/cấp | Thể Trạng: `hp_pct` +3.45%/cấp | Tập Luyện: `cd_reduction_pct` +1.8%/cấp |
| 2 | Kỹ Năng Mạnh: `skill_dmg_pct` +3%/cấp | Giáp Nhẹ: `dr_pct` +1.38%/cấp | Chân Nhẹ: `move_speed_pct` +1.35%/cấp |
| 3 | Nhắm Chuẩn: `crit_chance_pct` +1.5%/cấp | Hồi Phục: `regen_pct_s` +0.46%HP/s/cấp | Nam Châm: `pickup_radius_pct` +5.4%/cấp |
| 4 | Sát Thương Khi Máu Thấp: +2.5% sát thương khi dưới 50% máu/cấp | Hút Máu: Hút máu +0.46% sát thương/cấp | Tốc Chém: Tốc độ đánh +1.8%/cấp |
| 5 | Cường Hóa Chém Xoáy: `q_power_pct` +6%/cấp | Củng Cố Lao Tới: `e_power_pct` +6.9%/cấp | Tối Ưu Cuồng Nộ: `r_power_pct` +5.4%/cấp |
| 6 (Đỉnh Cao, cần ≥10 điểm trong nhánh) | Đỉnh Cao: Đại Huyết Chiến: `ult_power_pct` +8%/cấp | Bất Khuất: `last_stand_s` +1.5s Last Stand thêm/cấp | Đỉnh Cao: Nạp Ult Nhanh: `ult_charge_pct` +4.5%/cấp |

**c03 · Xạ Thủ** — nhánh A **Xạ Kích** (Tấn Công) · B **Giáp Trận** (Phòng Thủ) · C **Kỷ Luật** (Kỹ Thuật)

| Nốt | A: Xạ Kích | B: Giáp Trận | C: Kỷ Luật |
|---|---|---|---|
| 1 | Đạn Chắc: `weapon_dmg_pct` +2.3%/cấp | Thể Trạng: `hp_pct` +2.55%/cấp | Tập Luyện: `cd_reduction_pct` +2%/cấp |
| 2 | Kỹ Năng Mạnh: `skill_dmg_pct` +3.45%/cấp | Giáp Nhẹ: `dr_pct` +1.02%/cấp | Chân Nhẹ: `move_speed_pct` +1.5%/cấp |
| 3 | Nhắm Chuẩn: `crit_chance_pct` +1.72%/cấp | Hồi Phục: `regen_pct_s` +0.34%HP/s/cấp | Nam Châm: `pickup_radius_pct` +6%/cấp |
| 4 | Sát Thương Chí Mạng: +4.6% sát thương chí mạng/cấp | Hồi Phục Sau Hạ Gục: Hồi 0.26% máu tối đa mỗi 10 kill/cấp | Đạn Nhanh: Tốc bắn +1.5%/cấp |
| 5 | Cường Hóa Loạt Đạn Phủ: `q_power_pct` +6.9%/cấp | Củng Cố Đạn Xuyên: `e_power_pct` +5.1%/cấp | Tối Ưu Mưa Chì: `r_power_pct` +6%/cấp |
| 6 (Đỉnh Cao, cần ≥10 điểm trong nhánh) | Đỉnh Cao: Điểm Xạ: `ult_power_pct` +9.2%/cấp | Bất Khuất: `last_stand_s` +1.5s Last Stand thêm/cấp | Đỉnh Cao: Nạp Ult Nhanh: `ult_charge_pct` +5%/cấp |

**c04 · Pháo Thủ** — nhánh A **Thuốc Nổ** (Tấn Công) · B **Giáp Bê Tông** (Phòng Thủ) · C **Tính Toán** (Kỹ Thuật)

| Nốt | A: Thuốc Nổ | B: Giáp Bê Tông | C: Tính Toán |
|---|---|---|---|
| 1 | Đạn Chắc: `weapon_dmg_pct` +2.3%/cấp | Thể Trạng: `hp_pct` +2.55%/cấp | Tập Luyện: `cd_reduction_pct` +2%/cấp |
| 2 | Kỹ Năng Mạnh: `skill_dmg_pct` +3.45%/cấp | Giáp Nhẹ: `dr_pct` +1.02%/cấp | Chân Nhẹ: `move_speed_pct` +1.5%/cấp |
| 3 | Nhắm Chuẩn: `crit_chance_pct` +1.72%/cấp | Hồi Phục: `regen_pct_s` +0.34%HP/s/cấp | Nam Châm: `pickup_radius_pct` +6%/cấp |
| 4 | Sát Thương Nổ: +3.45% sát thương nổ/cấp | Chống Nổ: Giảm sát thương tự nổ & nổ lan 2.55%/cấp | Bán Kính: Bán kính nổ +2.5%/cấp |
| 5 | Cường Hóa Lựu Đạn: `q_power_pct` +6.9%/cấp | Củng Cố Mìn Dán: `e_power_pct` +5.1%/cấp | Tối Ưu Pháo Kích: `r_power_pct` +6%/cấp |
| 6 (Đỉnh Cao, cần ≥10 điểm trong nhánh) | Đỉnh Cao: Oanh Tạc: `ult_power_pct` +9.2%/cấp | Bất Khuất: `last_stand_s` +1.5s Last Stand thêm/cấp | Đỉnh Cao: Nạp Ult Nhanh: `ult_charge_pct` +5%/cấp |

**c05 · Săn Đêm** — nhánh A **Nhắm Chuẩn** (Tấn Công) · B **Ngụy Trang** (Phòng Thủ) · C **Kiên Nhẫn** (Kỹ Thuật)

| Nốt | A: Nhắm Chuẩn | B: Ngụy Trang | C: Kiên Nhẫn |
|---|---|---|---|
| 1 | Đạn Chắc: `weapon_dmg_pct` +2.3%/cấp | Thể Trạng: `hp_pct` +2.55%/cấp | Tập Luyện: `cd_reduction_pct` +2%/cấp |
| 2 | Kỹ Năng Mạnh: `skill_dmg_pct` +3.45%/cấp | Giáp Nhẹ: `dr_pct` +1.02%/cấp | Chân Nhẹ: `move_speed_pct` +1.5%/cấp |
| 3 | Nhắm Chuẩn: `crit_chance_pct` +1.72%/cấp | Hồi Phục: `regen_pct_s` +0.34%HP/s/cấp | Nam Châm: `pickup_radius_pct` +6%/cấp |
| 4 | Bắn Đầu: Chí mạng +1.72% lên mục tiêu >5 ô/cấp | Ẩn Nấp: Giảm sát thương nhận khi đứng yên 1.27%/cấp | Tầm Bắn: Tầm bắn +2%/cấp |
| 5 | Cường Hóa Phát Súng Sâu: `q_power_pct` +6.9%/cấp | Củng Cố Bẫy Kẹp: `e_power_pct` +5.1%/cấp | Tối Ưu Dấu Tử: `r_power_pct` +6%/cấp |
| 6 (Đỉnh Cao, cần ≥10 điểm trong nhánh) | Đỉnh Cao: Phát Bắn Định Mệnh: `ult_power_pct` +9.2%/cấp | Bất Khuất: `last_stand_s` +1.5s Last Stand thêm/cấp | Đỉnh Cao: Nạp Ult Nhanh: `ult_charge_pct` +5%/cấp |

**c06 · Sát Thủ Bóng** — nhánh A **Lưỡi Bóng** (Tấn Công) · B **Bóng Mờ** (Phòng Thủ) · C **Bước Chân** (Kỹ Thuật)

| Nốt | A: Lưỡi Bóng | B: Bóng Mờ | C: Bước Chân |
|---|---|---|---|
| 1 | Đạn Chắc: `weapon_dmg_pct` +2.3%/cấp | Thể Trạng: `hp_pct` +2.55%/cấp | Tập Luyện: `cd_reduction_pct` +2%/cấp |
| 2 | Kỹ Năng Mạnh: `skill_dmg_pct` +3.45%/cấp | Giáp Nhẹ: `dr_pct` +1.02%/cấp | Chân Nhẹ: `move_speed_pct` +1.5%/cấp |
| 3 | Nhắm Chuẩn: `crit_chance_pct` +1.72%/cấp | Hồi Phục: `regen_pct_s` +0.34%HP/s/cấp | Nam Châm: `pickup_radius_pct` +6%/cấp |
| 4 | Chí Mạng: Tỉ lệ chí mạng +1.38%/cấp | Né Tránh: Né đòn đầu mỗi 8s (+1.27% tỉ lệ)/cấp | Tốc Chạy: Tốc chạy +1.5%/cấp |
| 5 | Cường Hóa Phi Đao Bóng: `q_power_pct` +6.9%/cấp | Củng Cố Lướt Bóng: `e_power_pct` +5.1%/cấp | Tối Ưu Ẩn Thân: `r_power_pct` +6%/cấp |
| 6 (Đỉnh Cao, cần ≥10 điểm trong nhánh) | Đỉnh Cao: Vũ Điệu Lưỡi Hái: `ult_power_pct` +9.2%/cấp | Bất Khuất: `last_stand_s` +1.5s Last Stand thêm/cấp | Đỉnh Cao: Nạp Ult Nhanh: `ult_charge_pct` +5%/cấp |

**c07 · Hỏa Công** — nhánh A **Ngọn Lửa** (Tấn Công) · B **Áo Chống Cháy** (Phòng Thủ) · C **Nhiệt** (Kỹ Thuật)

| Nốt | A: Ngọn Lửa | B: Áo Chống Cháy | C: Nhiệt |
|---|---|---|---|
| 1 | Đạn Chắc: `weapon_dmg_pct` +2.3%/cấp | Thể Trạng: `hp_pct` +2.55%/cấp | Tập Luyện: `cd_reduction_pct` +2%/cấp |
| 2 | Kỹ Năng Mạnh: `skill_dmg_pct` +3.45%/cấp | Giáp Nhẹ: `dr_pct` +1.02%/cấp | Chân Nhẹ: `move_speed_pct` +1.5%/cấp |
| 3 | Nhắm Chuẩn: `crit_chance_pct` +1.72%/cấp | Hồi Phục: `regen_pct_s` +0.34%HP/s/cấp | Nam Châm: `pickup_radius_pct` +6%/cấp |
| 4 | Sát Thương Lửa: +3.45% sát thương lửa/cấp | Miễn Nhiễm Lửa: Giảm sát thương lửa/cháy nhận 5.1%/cấp | Cháy Lan: Cháy lan sang mục tiêu gần +4% tỉ lệ/cấp |
| 5 | Cường Hóa Cầu Lửa: `q_power_pct` +6.9%/cấp | Củng Cố Tường Lửa: `e_power_pct` +5.1%/cấp | Tối Ưu Bão Lửa: `r_power_pct` +6%/cấp |
| 6 (Đỉnh Cao, cần ≥10 điểm trong nhánh) | Đỉnh Cao: Hỏa Ngục: `ult_power_pct` +9.2%/cấp | Bất Khuất: `last_stand_s` +1.5s Last Stand thêm/cấp | Đỉnh Cao: Nạp Ult Nhanh: `ult_charge_pct` +5%/cấp |

**c08 · Băng Sư** — nhánh A **Băng Giá** (Tấn Công) · B **Tường Băng** (Phòng Thủ) · C **Sương Mù** (Kỹ Thuật)

| Nốt | A: Băng Giá | B: Tường Băng | C: Sương Mù |
|---|---|---|---|
| 1 | Đạn Chắc: `weapon_dmg_pct` +2%/cấp | Thể Trạng: `hp_pct` +2.7%/cấp | Tập Luyện: `cd_reduction_pct` +2.3%/cấp |
| 2 | Kỹ Năng Mạnh: `skill_dmg_pct` +3%/cấp | Giáp Nhẹ: `dr_pct` +1.08%/cấp | Chân Nhẹ: `move_speed_pct` +1.72%/cấp |
| 3 | Nhắm Chuẩn: `crit_chance_pct` +1.5%/cấp | Hồi Phục: `regen_pct_s` +0.36%HP/s/cấp | Nam Châm: `pickup_radius_pct` +6.9%/cấp |
| 4 | Sát Thương Băng: +3% sát thương lên mục tiêu bị lạnh/cấp | Giáp Băng: Giảm sát thương nhận khi có zombie bị lạnh gần 1.35%/cấp | Thời Gian Đóng Băng: Đóng băng +3.45%/cấp |
| 5 | Cường Hóa Lao Băng: `q_power_pct` +6%/cấp | Củng Cố Vòng Đóng Băng: `e_power_pct` +5.4%/cấp | Tối Ưu Bão Tuyết: `r_power_pct` +6.9%/cấp |
| 6 (Đỉnh Cao, cần ≥10 điểm trong nhánh) | Đỉnh Cao: Kỷ Băng Hà: `ult_power_pct` +8%/cấp | Bất Khuất: `last_stand_s` +1.5s Last Stand thêm/cấp | Đỉnh Cao: Nạp Ult Nhanh: `ult_charge_pct` +5.75%/cấp |

**c09 · Điện Sư** — nhánh A **Dòng Điện** (Tấn Công) · B **Cách Điện** (Phòng Thủ) · C **Tần Số** (Kỹ Thuật)

| Nốt | A: Dòng Điện | B: Cách Điện | C: Tần Số |
|---|---|---|---|
| 1 | Đạn Chắc: `weapon_dmg_pct` +2%/cấp | Thể Trạng: `hp_pct` +2.7%/cấp | Tập Luyện: `cd_reduction_pct` +2.3%/cấp |
| 2 | Kỹ Năng Mạnh: `skill_dmg_pct` +3%/cấp | Giáp Nhẹ: `dr_pct` +1.08%/cấp | Chân Nhẹ: `move_speed_pct` +1.72%/cấp |
| 3 | Nhắm Chuẩn: `crit_chance_pct` +1.5%/cấp | Hồi Phục: `regen_pct_s` +0.36%HP/s/cấp | Nam Châm: `pickup_radius_pct` +6.9%/cấp |
| 4 | Sát Thương Điện: +3% sát thương điện/cấp | Lồng Faraday: Giảm sát thương nhận từ zombie đang bị điện 1.35%/cấp | Số Lần Nhảy: Sét nhảy +4.6% xác suất thêm 1 lần/cấp |
| 5 | Cường Hóa Tia Sét: `q_power_pct` +6%/cấp | Củng Cố Cột Tĩnh Điện: `e_power_pct` +5.4%/cấp | Tối Ưu Lồng Sét: `r_power_pct` +6.9%/cấp |
| 6 (Đỉnh Cao, cần ≥10 điểm trong nhánh) | Đỉnh Cao: Bão Sét: `ult_power_pct` +8%/cấp | Bất Khuất: `last_stand_s` +1.5s Last Stand thêm/cấp | Đỉnh Cao: Nạp Ult Nhanh: `ult_charge_pct` +5.75%/cấp |

**c10 · Dược Sư** — nhánh A **Chất Độc** (Tấn Công) · B **Thể Chất** (Phòng Thủ) · C **Phối Chế** (Kỹ Thuật)

| Nốt | A: Chất Độc | B: Thể Chất | C: Phối Chế |
|---|---|---|---|
| 1 | Đạn Chắc: `weapon_dmg_pct` +2%/cấp | Thể Trạng: `hp_pct` +2.7%/cấp | Tập Luyện: `cd_reduction_pct` +2.3%/cấp |
| 2 | Kỹ Năng Mạnh: `skill_dmg_pct` +3%/cấp | Giáp Nhẹ: `dr_pct` +1.08%/cấp | Chân Nhẹ: `move_speed_pct` +1.72%/cấp |
| 3 | Nhắm Chuẩn: `crit_chance_pct` +1.5%/cấp | Hồi Phục: `regen_pct_s` +0.36%HP/s/cấp | Nam Châm: `pickup_radius_pct` +6.9%/cấp |
| 4 | Sát Thương Độc: +3% sát thương độc/cấp | Kháng Độc: Giảm sát thương độc & sương 5.4%/cấp | Lan Độc: Độc lan khi mục tiêu chết +4.6%/cấp |
| 5 | Cường Hóa Bình Độc: `q_power_pct` +6%/cấp | Củng Cố Thuốc Kích Thích: `e_power_pct` +5.4%/cấp | Tối Ưu Đám Mây Độc: `r_power_pct` +6.9%/cấp |
| 6 (Đỉnh Cao, cần ≥10 điểm trong nhánh) | Đỉnh Cao: Dịch Bệnh: `ult_power_pct` +8%/cấp | Bất Khuất: `last_stand_s` +1.5s Last Stand thêm/cấp | Đỉnh Cao: Nạp Ult Nhanh: `ult_charge_pct` +5.75%/cấp |

**c11 · Quân Y** — nhánh A **Chữa Lành** (Tấn Công) · B **Bệnh Xá** (Phòng Thủ) · C **Cứu Hộ** (Kỹ Thuật)

| Nốt | A: Chữa Lành | B: Bệnh Xá | C: Cứu Hộ |
|---|---|---|---|
| 1 | Đạn Chắc: `weapon_dmg_pct` +1.7%/cấp | Thể Trạng: `hp_pct` +3%/cấp | Tập Luyện: `cd_reduction_pct` +2.5%/cấp |
| 2 | Kỹ Năng Mạnh: `skill_dmg_pct` +2.55%/cấp | Giáp Nhẹ: `dr_pct` +1.2%/cấp | Chân Nhẹ: `move_speed_pct` +1.88%/cấp |
| 3 | Nhắm Chuẩn: `crit_chance_pct` +1.27%/cấp | Hồi Phục: `regen_pct_s` +0.4%HP/s/cấp | Nam Châm: `pickup_radius_pct` +7.5%/cấp |
| 4 | Hiệu Lực Hồi: Hồi máu +2.55%/cấp | Khiên Y Tế: Khiên khi hồi cho người ≥ đầy máu +3%/cấp | Tốc Độ Cứu: Cứu người gục nhanh +5%/cấp |
| 5 | Cường Hóa Băng Bó: `q_power_pct` +5.1%/cấp | Củng Cố Trạm Cứu Thương: `e_power_pct` +6%/cấp | Tối Ưu Máy Sốc Tim: `r_power_pct` +7.5%/cấp |
| 6 (Đỉnh Cao, cần ≥10 điểm trong nhánh) | Đỉnh Cao: Thiên Sứ Trắng: `ult_power_pct` +6.8%/cấp | Bất Khuất: `last_stand_s` +1.5s Last Stand thêm/cấp | Đỉnh Cao: Nạp Ult Nhanh: `ult_charge_pct` +6.25%/cấp |

**c12 · Cơ Khí Sư** — nhánh A **Cơ Khí** (Tấn Công) · B **Giáp Tháp** (Phòng Thủ) · C **Lắp Ráp** (Kỹ Thuật)

| Nốt | A: Cơ Khí | B: Giáp Tháp | C: Lắp Ráp |
|---|---|---|---|
| 1 | Đạn Chắc: `weapon_dmg_pct` +2%/cấp | Thể Trạng: `hp_pct` +3%/cấp | Tập Luyện: `cd_reduction_pct` +2.2%/cấp |
| 2 | Kỹ Năng Mạnh: `skill_dmg_pct` +3%/cấp | Giáp Nhẹ: `dr_pct` +1.2%/cấp | Chân Nhẹ: `move_speed_pct` +1.65%/cấp |
| 3 | Nhắm Chuẩn: `crit_chance_pct` +1.5%/cấp | Hồi Phục: `regen_pct_s` +0.4%HP/s/cấp | Nam Châm: `pickup_radius_pct` +6.6%/cấp |
| 4 | Sát Thương Tháp: +3% sát thương tháp & robot/cấp | Máu Tháp: +5% máu tháp & robot/cấp | Tầm Tháp: Tầm bắn tháp +2.75%/cấp |
| 5 | Cường Hóa Tháp Súng: `q_power_pct` +6%/cấp | Củng Cố Hàng Rào Điện: `e_power_pct` +6%/cấp | Tối Ưu Robot Chiến Đấu: `r_power_pct` +6.6%/cấp |
| 6 (Đỉnh Cao, cần ≥10 điểm trong nhánh) | Đỉnh Cao: Pháo Đài Tự Động: `ult_power_pct` +8%/cấp | Bất Khuất: `last_stand_s` +1.5s Last Stand thêm/cấp | Đỉnh Cao: Nạp Ult Nhanh: `ult_charge_pct` +5.5%/cấp |

**c13 · Chỉ Huy** — nhánh A **Chiến Thuật** (Tấn Công) · B **Hậu Cần** (Phòng Thủ) · C **Thông Tin** (Kỹ Thuật)

| Nốt | A: Chiến Thuật | B: Hậu Cần | C: Thông Tin |
|---|---|---|---|
| 1 | Đạn Chắc: `weapon_dmg_pct` +1.7%/cấp | Thể Trạng: `hp_pct` +3%/cấp | Tập Luyện: `cd_reduction_pct` +2.5%/cấp |
| 2 | Kỹ Năng Mạnh: `skill_dmg_pct` +2.55%/cấp | Giáp Nhẹ: `dr_pct` +1.2%/cấp | Chân Nhẹ: `move_speed_pct` +1.88%/cấp |
| 3 | Nhắm Chuẩn: `crit_chance_pct` +1.27%/cấp | Hồi Phục: `regen_pct_s` +0.4%HP/s/cấp | Nam Châm: `pickup_radius_pct` +7.5%/cấp |
| 4 | Hiệu Lực Aura: Aura +3.4%/cấp | Giáp Chỉ Huy: Giảm sát thương nhận của đồng đội trong aura 1.2%/cấp | Bán Kính Aura: Bán kính aura +5%/cấp |
| 5 | Cường Hóa Chỉ Điểm: `q_power_pct` +5.1%/cấp | Củng Cố Hô Xung Phong: `e_power_pct` +6%/cấp | Tối Ưu Tiếp Tế: `r_power_pct` +7.5%/cấp |
| 6 (Đỉnh Cao, cần ≥10 điểm trong nhánh) | Đỉnh Cao: Không Kích Chỉ Huy: `ult_power_pct` +6.8%/cấp | Bất Khuất: `last_stand_s` +1.5s Last Stand thêm/cấp | Đỉnh Cao: Nạp Ult Nhanh: `ult_charge_pct` +6.25%/cấp |

**c14 · Gọi Hồn** — nhánh A **Linh Hồn** (Tấn Công) · B **Màn Sương** (Phòng Thủ) · C **Giao Cảm** (Kỹ Thuật)

| Nốt | A: Linh Hồn | B: Màn Sương | C: Giao Cảm |
|---|---|---|---|
| 1 | Đạn Chắc: `weapon_dmg_pct` +2%/cấp | Thể Trạng: `hp_pct` +3%/cấp | Tập Luyện: `cd_reduction_pct` +2.2%/cấp |
| 2 | Kỹ Năng Mạnh: `skill_dmg_pct` +3%/cấp | Giáp Nhẹ: `dr_pct` +1.2%/cấp | Chân Nhẹ: `move_speed_pct` +1.65%/cấp |
| 3 | Nhắm Chuẩn: `crit_chance_pct` +1.5%/cấp | Hồi Phục: `regen_pct_s` +0.4%HP/s/cấp | Nam Châm: `pickup_radius_pct` +6.6%/cấp |
| 4 | Sát Thương Hồn: +3% sát thương triệu hồi/cấp | Máu Hồn: +5% máu hồn/cấp | Số Hồn: Xác suất +1 hồn khi triệu hồi 3.3%/cấp |
| 5 | Cường Hóa Hồn Chiến: `q_power_pct` +6%/cấp | Củng Cố Ma Trói: `e_power_pct` +6%/cấp | Tối Ưu Hồn Hộ Vệ: `r_power_pct` +6.6%/cấp |
| 6 (Đỉnh Cao, cần ≥10 điểm trong nhánh) | Đỉnh Cao: Quân Đoàn Sương: `ult_power_pct` +8%/cấp | Bất Khuất: `last_stand_s` +1.5s Last Stand thêm/cấp | Đỉnh Cao: Nạp Ult Nhanh: `ult_charge_pct` +5.5%/cấp |


---

## 10. Zombie (24), elite affix (10), boss (21)

### 10.1 Bảng 24 zombie
HP gốc ở wave 1 (nhân hệ số HP wave, 7.3). `Sát thương` là sát thương mỗi đòn cận chiến hoặc mỗi đạn. `Diamond` rơi khi chết. `Kháng`: "Lửa −20%" = nhận ít 20% sát thương Lửa; "Độc +50%" = nhận thêm 50%; "Đạn −30%" = giảm 30% sát thương đạn thường; "Nổ miễn nhiễm".
| ID | Zombie | AI | HP gốc | Tốc (ô/s) | Sát thương | Đòn/s | Diamond | Kháng | Đặc điểm | Từ wave |
|---|---|---|---|---|---|---|---|---|---|---|
| z01 | **Lê Lết** | chase | 40 | 2.0 | 8 | 1 | 2 | — | Đi chậm, đông đảo — nền của mọi wave | 1 |
| z02 | **Chạy Nhanh** | chase | 28 | 3.8 | 6 | 1.2 | 3 | — | Chạy nhanh, máu thấp | 3 |
| z03 | **Béo Phị** | chase | 160 | 1.4 | 18 | 0.7 | 8 | Lửa −20% | Máu dày, chậm, nổ chất lỏng độc khi chết nhỏ | 5 |
| z04 | **Phun Axit** | ranged | 36 | 1.8 | 10 | 0.6 | 5 | Độc +50% | Bắn cầu axit 8 ô, để lại vũng ăn mòn 3s | 6 |
| z05 | **Nhảy Vồ** | leap | 48 | 2.4 | 16 | 0.5 | 6 | — | Nhảy 5 ô vào chỗ bạn đứng (cảnh báo 0.5s) | 8 |
| z06 | **Gào Thét** | support | 30 | 2.0 | 4 | 0.8 | 6 | — | Gào: zombie quanh nó +20% tốc 5s; ưu tiên tiêu diệt | 10 |
| z07 | **Giáp Cảnh Sát** | armored | 120 | 1.8 | 14 | 0.8 | 10 | Đạn −30%, Điện +30% | Khiên chắn phía trước: chỉ nhận 30% từ phía trước | 12 |
| z08 | **Bom Sống** | explode | 35 | 3.0 | 0 | 0 | 7 | Nổ miễn nhiễm | Chạy lao tới và nổ 2.5 ô sau 1.5s; nổ lan sang zombie khác | 12 |
| z09 | **Mang Bào Tử** | aura | 60 | 1.6 | 6 | 0.6 | 8 | Lửa +40% | Để lại mây bào tử hồi máu zombie 2%/s | 14 |
| z10 | **Ký Sinh** | latch | 30 | 3.2 | 5 | 2 | 9 | — | Bám vào tháp/robot/người, hút máu liên tục (phải hạ nó) | 15 |
| z11 | **Bóng Mờ** | stealth | 45 | 3.0 | 14 | 0.9 | 9 | Độc −25% | Trong suốt tới khi cách 4 ô; rình sau lưng | 16 |
| z12 | **Ném Mảnh** | ranged | 70 | 1.6 | 15 | 0.5 | 9 | — | Ném mảnh vỡ cung đạn 9 ô, xuyên rào chắn mỏng | 18 |
| z13 | **Đào Hầm** | burrow | 90 | 2.2 | 18 | 0.7 | 11 | Nổ −20% | Chui xuống, trồi lên sau lưng/trong tháp; 4s hồi chiêu | 20 |
| z14 | **Cháy Âm Ỉ** | chase | 70 | 2.2 | 10 | 1 | 10 | Lửa miễn nhiễm, Băng +40% | Để lại vệt lửa; đốt bạn khi cận chiến | 22 |
| z15 | **Tĩnh Điện** | chase | 80 | 2.0 | 10 | 0.9 | 11 | Điện miễn nhiễm, Độc +20% | Phóng tia điện chain 3 mục tiêu khi cận chiến | 24 |
| z16 | **Thây Băng** | chase | 110 | 1.8 | 12 | 0.8 | 12 | Băng miễn nhiễm, Lửa +50% | Hơi lạnh làm chậm người trong 3 ô 20% | 26 |
| z17 | **Mẹ Đẻ** | summon | 260 | 1.2 | 10 | 0.4 | 20 | Lửa −20% | Sinh 3 Ấu Trùng mỗi 6s tới tối đa 12; hạ nó dừng sinh | 28 |
| z18 | **Y Tá Nhiễm** | support | 90 | 2.0 | 6 | 0.8 | 14 | — | Hồi 4% máu zombie trong 5 ô mỗi giây (cast 2s, bị gián đoạn khi bị trúng) | 30 |
| z19 | **Cưa Máy** | charge | 220 | 1.6 | 30 | 0.6 | 18 | Đạn −20% | Gồng 1s rồi lao thẳng 8 ô (xuyên rào), choáng 0.8s khi trúng người | 32 |
| z20 | **Pháo Thủ Nhiễm** | ranged | 150 | 1.4 | 40 | 0.3 | 20 | — | Bắn pháo nổ 2 ô từ 11 ô (cảnh báo vòng đỏ 1s) | 34 |
| z21 | **Linh Hồn Mờ** | phase | 100 | 2.6 | 16 | 0.9 | 16 | Đạn −50%, Điện +50% | Xuyên tường 3s mỗi 8s; chỉ nhận sát thương ở dạng 'cứng' | 36 |
| z22 | **Khổng Lồ Nhỏ** | chase | 600 | 1.3 | 45 | 0.5 | 40 | Khống chế −50% | Mini-boss: gạt văng người chơi 3 ô; 1 con mỗi 8 wave từ wave 40 | 40 |
| z23 | **Ấu Trùng** | chase | 15 | 3.4 | 4 | 1 | 1 | — | Do Mẹ Đẻ sinh; rất yếu | 28 |
| z24 | **Bầy Dơi Sương** | swarm | 12 | 4.0 | 3 | 1 | 1 | Lửa −30% | Đàn 10 con bay thẳng; không bị chặn bởi rào | 20 |

### 10.2 Thư viện hành vi AI (14) — tham số hóa trong dữ liệu
| AI | Hành vi |
|---|---|
| `chase` | Đi thẳng/A* theo lưới tới mục tiêu gần nhất (người chơi/tháp), đánh cận chiến khi chạm |
| `ranged` | Giữ khoảng cách 6–11 ô, bắn đạn/cầu theo tốc; lùi nếu bị áp sát < 3 ô |
| `leap` | Đứng cách 5 ô, cảnh báo vòng đỏ 0.5 s rồi nhảy vào vị trí mục tiêu, sát thương khi tiếp đất |
| `explode` | Lao tới; khi cách ≤ 1.5 ô thì nhấp nháy 1.5 s rồi nổ (bán kính theo bảng), nổ lan sang zombie khác |
| `support` | Đi sau bầy, tạo buff/hồi (gào +20% tốc 5 s; Y Tá hồi 4%/s trong 5 ô, cast 2 s bị gián đoạn khi trúng) |
| `aura` | Đi chậm, để lại mây (bào tử hồi máu zombie 2%/s) hoặc vòng sát thương |
| `latch` | Bám vào tháp/robot/người, hút máu liên tục tới khi bị hạ |
| `stealth` | Trong suốt (alpha 20%) tới khi cách 4 ô, rình sau lưng |
| `burrow` | Chui xuống đất đi qua rào, trồi lên gần mục tiêu sau 3 s |
| `summon` | Sinh con (Mẹ Đẻ: 3 Ấu Trùng/6 s tới tối đa 12; dừng khi bị hạ) |
| `charge` | Gồng 1 s rồi lao thẳng 8 ô (xuyên rào), choáng 0.8 s khi trúng người |
| `phase` | Xuyên tường 3 s mỗi 8 s; chỉ nhận sát thương ở dạng "cứng" |
| `swarm` | Đàn bay thẳng, không bị chặn bởi rào; mỗi con rất yếu |
| `armored` | Khiên phía trước giảm sát thương trực diện còn 30% |
Mỗi zombie = `id + ai + tham số` (HP, tốc, sát thương, đòn/s, tầm, thời gian cảnh báo…). Né đường: chạy theo **flow field** (BFS từ mục tiêu trên lưới ô, cập nhật mỗi 10 tick) để 100+ zombie không tốn A* riêng; tránh chồng nhau bằng đẩy nhẹ theo ô.

### 10.3 Elite affix (10)
Elite = zombie thường + 1–2 affix, ×3 HP, ×3 Diamond, viền sáng màu affix. Xác suất: mục 7.3.
| ID | Affix | Hiệu ứng | Từ |
|---|---|---|---|
| a01 | **Giáp Dày** | +60% máu, +25% giảm đạn, −10% tốc | Xuất hiện từ wave 15 |
| a02 | **Cuồng Nộ** | +25% tốc, +30% sát thương; dưới 50% máu cuồng thêm 20% | wave 15 |
| a03 | **Hồi Phục** | Hồi 1.5%/s; ngừng khi vừa trúng đòn 2s | wave 20 |
| a04 | **Phân Tách** | Chết → 3 Ấu Trùng (hoặc 2 bản 40% máu) | wave 20 |
| a05 | **Khiên Hồn** | Khiên 80% máu, tái tạo sau 8s không bị đánh | wave 25 |
| a06 | **Aura Độc** | Mây độc 2.5 ô quanh, 3%/s máu người | wave 25 |
| a07 | **Dịch Chuyển** | Chớp 4 ô về phía bạn mỗi 6s (cảnh báo 0.3s) | wave 30 |
| a08 | **Từ Trường** | Hút/lệch đạn không xuyên trong 2 ô | wave 30 |
| a09 | **Hồi Sinh** | Chết 1 lần, đứng lại 30% máu sau 3s (nên đốt xác bằng Lửa) | wave 35 |
| a10 | **Cộng Hưởng** | Elite gần nhau chia sẻ 30% sát thương nhận | wave 40 |

### 10.4 Bảng 21 boss
Tốc đi bộ (ô/s): người chơi ~4.2–4.6, Lê Lết 2.0; `0` = boss cố định (cấu trúc, chỉ đánh bằng chiêu). Tốc đòn húc/nhảy/lao ghi theo từng đòn. Boss miễn nhiễm choáng ở đòn đang định sẵn; khống chế giảm 75%. HP: công thức 7.3. Mỗi boss có **3 chiêu** (mở dần: chiêu 1 ở vòng đầu, +1 mỗi vòng), **cảnh báo bằng hình đỏ 0.5–1.5 s**, đổi pha ở **50%** HP.
| ID | Boss | Ở đâu / khi nào | Tốc đi (ô/s) | Cơ chế | Thưởng |
|---|---|---|---|---|---|
| b00 | **Brute** | Tutorial wave 4 | 2.2 | Một đòn húc có vạch cảnh báo chữ nhật đỏ 1s; không gọi đàn | Tutorial |
| b01 | **Quỷ Sừng** | Mái Nhà · w10, w50, w90 | 2.6 | Húc có cảnh báo; gọi đàn Lê Lết; vòng 2: dậm chân tạo sóng | Money lớn + Huy hiệu |
| b02 | **Thuyền Trưởng Chìm** | Bến Cảng · w10… | 2.4 | Ném neo xích kéo người; gọi thủy quỷ từ nước; sương dày pha 2 | Huy hiệu |
| b03 | **Cự Hải Sương** | Bến Cảng · w20… | 2.0 | Phun sương làm mù HUD vùng; xúc tu quét 3 hướng; gọi Bầy Dơi Sương | Huy hiệu |
| b04 | **Kẻ Lái Tàu Ma** | Tàu Điện · w10… | 2.8 | Lao theo đường ray (cảnh báo); đẩy toa vào; tắt đèn | Huy hiệu |
| b05 | **Kẻ Đào Hầm** | Tàu Điện · w30… | 1.8 | Chui đất bắn lên cột đá; gọi Đào Hầm; yếu khi nổi | Huy hiệu |
| b06 | **Trưởng Khoa Nhiễm** | Bệnh Viện · w10… | 2.4 | Phát hành khí độc theo phòng; triệu hồi Y Tá; cửa khóa khi bật khiên | Huy hiệu |
| b07 | **Bác Sĩ Giải Phẫu** | Bệnh Viện · w30… | 2.6 | Dao mổ quay (xuyên), vòng xẻ dọc; hồi máu bằng cách hút Y Tá | Huy hiệu |
| b08 | **Kẻ Nấu Thuốc** | Nhà Máy · w10… | 2.4 | Ném bình nổ (kích nổ thùng); vũng axit lan; hóa Độc ở pha 2 | Huy hiệu |
| b09 | **Lò Phản Ứng Sống** | Nhà Máy · w30… | 0 | Quá tải: tăng nhiệt cả map, phải kích 3 van làm mát; nổ hạt nhân nhỏ | Huy hiệu |
| b10 | **Kẻ Dâng Triều** | Đập · w10… | 2.4 | Dâng nước tạm thời; sóng đánh; Điện lan trong nước | Huy hiệu |
| b11 | **Con Đập Sống** | Đập · w30… | 0 | Cửa xả quật; phun thác; hạ cửa kéo nước hạ để đánh lõi | Huy hiệu |
| b12 | **Mẹ Nấm** | Rừng Nấm · w10… | 2.0 | Gieo bào tử; sinh nấm chặn lối; nở ra Mang Bào Tử | Huy hiệu |
| b13 | **Cây Cổ Thụ Sương** | Rừng Nấm · w30… | 0 | Rễ trồi theo mẫu; hồi bằng Sương; yếu Lửa nhưng cháy lan | Huy hiệu |
| b14 | **Người Gõ Chuông** | Tháp Chuông · w10… | 2.2 | Chuông gõ gọi đàn; búa quét tầng; phá chuông để làm choáng | Huy hiệu |
| b15 | **Giám Mục Sương** | Tháp Chuông · w30… | 3.2 | Bay lượn, ném lễ vật; 3 bản sao; (cũng là boss Raid Nhà Thờ Sương dạng mạnh hơn) | Huy hiệu |
| b16 | **Trái Tim Mỏ** | RAID Mỏ Tâm Thạch | 0 | 3 pha: xem mục raid | Mythic gun |
| b17 | **Giám Mục Sương (Raid)** | RAID Nhà Thờ Sương | 3.2 | 3 pha, 3 bản sao | Mythic gun/pet |
| b18 | **Cô Hồn Đại Dương** | RAID Trạm Thủy Triều | 2.4 | 3 pha: sóng thần, phao điện, chìm | Mythic gun |
| b19 | **Cự Nhân Trăng Máu** | Sự kiện Trăng Máu (world boss) | 1.8 | Xuất hiện mỗi Chủ nhật 20:00 (giờ server); toàn bộ người đang online chung 1 thanh máu (shard theo 4 người/phòng) | Quạ Máu, thùng sự kiện |
| b20 | **Bà Chúa Đèn Lồng** | Sự kiện Lễ Hội Đèn Lồng | 2.6 | Đèn lồng nổ theo nhịp, vòng đèn xoay, phải bắn đèn đúng màu | Thỏ Đèn Lồng |

**Thư viện chiêu boss** (dùng lại giữa các boss, tham số hóa): `charge_line` (dải đỏ rồi lao), `summon_wave` (gọi đàn n con mỗi T giây), `shockwave_ring` (vòng sóng lan, nhảy qua bằng dash), `projectile_fan` (quạt đạn), `area_denial` (vòng độc/lửa lưu 6 s), `grab_pull` (neo kéo người), `tele_dash` (chớp tới sau lưng), `pillar_phase` (phá trụ/tiêu cự), `bullet_ring` (vòng đạn xoay), `dark_fog` (sương làm giảm tầm nhìn), `heal_pulse` (hồi máu bản thân khi còn trụ). Mỗi boss chọn 3 chiêu phù hợp mô tả cơ chế ở bảng.
**Boss cấu trúc** (b09 Lò Phản Ứng, b11 Con Đập, b13 Cây Cổ Thụ, b16 Trái Tim Mỏ): đứng yên, có điểm yếu/trụ; thiết kế như "puzzle" tấn công.

---

## 11. Map, độ khó, raid, sự kiện, mutator

### 11.1 Tám map
Mỗi map = file `maps/mXX.json`: kích thước, lưới ô (ASCII: `#` tường, `.` sàn, `~` nước, `,` bùn/cỏ, `^` hố…), cổng spawn (số lượng/tọa độ), điểm xuất phát người chơi, vật cản/props, vùng hiểm họa, danh sách zombie cho phép, danh sách boss. Màn hình logic 640×360 (20 × 11.25 ô), camera theo người chơi.
| ID | Map | Kích thước (ô) | Chủ đề | Cơ chế riêng | Hiểm họa | Mở khóa | Boss |
|---|---|---|---|---|---|---|---|
| m01 | **Mái Nhà Bastion** | 60×34 | Mở đầu · mái các tòa nhà sát Tường | Rào chắn xây được: người chơi dựng/phá rào (Cơ Khí Sư rẻ hơn). Thả tiếp tế (supply drop) mỗi 5 wave ở điểm ngẫu nhiên. | Gió mạnh làm đạn lob lệch nhẹ (tất định theo seed); mép mái đẩy lùi không rơi | Khởi đầu | Brute (tutorial) · Quỷ Sừng (w10) |
| m02 | **Bến Cảng Sương** | 72×40 | Sương mù dày, container, cần cẩu | Sương: tầm nhìn 9 ô (hiệu ứng hiển thị, sim vẫn cho phép bắn); cần cẩu dời container mỗi 60s mở/đóng lối; zombie xuất phát từ tàu cập bến mỗi 10 wave. | Vịnh nước nông làm chậm 30% (cả zombie); đèn hải đăng quét: zombie trong chùm sáng tăng tốc | Lv Camp 3 hoặc Wave 10 | Thuyền Trưởng Chìm (w10) · Cự Hải Sương (w20) |
| m03 | **Tàu Điện Ngầm** | 80×30 | Hành lang hẹp, ga, đường ray | Tàu chạy qua mỗi 45s theo cảnh báo 5s: **giết ngay** zombie thường, 40% máu người chơi; mất điện từng khu (chỉ nhìn 5 ô, đèn pin) cho tới khi bật máy phát. | Ray điện 3rd rail (sát thương Điện lên mọi thứ khi bật) | Wave 15 | Kẻ Lái Tàu Ma (w10) · Kẻ Đào Hầm (w30) |
| m04 | **Bệnh Viện Cũ** | 64×48 | Hành lang, phòng cách ly, nhà xác | Cửa cách ly khóa/mở theo máy phát điện (giữ vị trí 8s để mở); trạm hồi máu cố định (3 lần/trận); zombie ra từ nhà xác theo đợt 'báo động'. | Khí gây mê: vùng ngủ làm chậm người chơi 20% (chỉ khi thiếu mặt nạ) | Wave 20 hoặc mua | Trưởng Khoa Nhiễm (w10) · Bác Sĩ Giải Phẫu (w30) |
| m05 | **Nhà Máy Hóa Chất** | 72×44 | Bồn, ống, thùng thuốc nổ | Thùng nổ & bồn khí cháy: Lửa kích nổ dây chuyền (sát thương lên cả hai phe); Điện + vũng nước = lan điện; vũng độc làm zombie Độc hồi máu. | Rò hơi độc theo chu kỳ 40s (cảnh báo 3s) | Wave 25 hoặc mua | Kẻ Nấu Thuốc (w10) · Lò Phản Ứng Sống (w30) |
| m06 | **Đập Thủy Điện** | 80×50 | Đập, kênh xả, trạm điện | Nước dâng mỗi wave: từ wave 5 mực nước lên 1 bậc (tối đa 4): người và zombie chậm 15%/bậc; Điện lan trong nước; mở cửa xả (công tắc) rút nước và cuốn zombie (thưởng). | Thác xả bất ngờ (cảnh báo 4s) đẩy lùi | Wave 30 hoặc mua | Kẻ Dâng Triều (w10) · Con Đập Sống (w30) |
| m07 | **Rừng Nấm Lạc** | 72×48 | Rừng nấm Sương, bào tử, rễ | Bào tử: đám mây bào tử hồi máu zombie 3%/s & tăng 15% tốc (Lửa đốt sạch bào tử); nấm phát sáng nở mỗi wave chặn lối; mỗi 10 wave 'mùa bào tử' gấp đôi mây. | Rễ trói: vùng rễ giữ chân 1s khi bước vào | Wave 35 hoặc mua | Mẹ Nấm (w10) · Cây Cổ Thụ Sương (w30) |
| m08 | **Tháp Chuông** | 48×64 (dọc) | Tháp cao nhiều tầng, cầu thang xoắn | Bản đồ dọc: nhiều tầng, zombie đến từ cầu thang và lan can; chuông gõ mỗi 20s thu hút thêm đàn đến một tầng (chuông có thể phá bằng đòn mạnh để thoát) — chiến thuật phân tầng; thang kéo (lift) di chuyển người. | Rơi khỏi lan can: bị chuyển xuống tầng dưới + 15% máu | Wave 40 hoặc mua | Người Gõ Chuông (w10) · Giám Mục Sương (w30) |
Chi tiết cài đặt cơ chế:
- **m01 Mái Nhà:** rào dựng/phá được (Cơ Khí Sư rẻ hơn 30%); **supply drop** mỗi 5 wave; gió làm đạn lob lệch ≤ 0.5 ô (tất định theo seed); mép mái đẩy lùi.
- **m02 Bến Cảng:** sương = hiệu ứng hiển thị (tầm nhìn 9 ô, sim vẫn cho bắn); cần cẩu dời container mỗi 60 s mở/đóng lối; zombie xuất hiện từ nước.
- **m03 Tàu Điện Ngầm:** tàu chạy qua mỗi 45 s (cảnh báo 5 s, sát thương cả hai phe); mất điện = hiển thị tối + viền sáng quanh người chơi.
- **m04 Bệnh Viện:** cửa cách ly đóng/mở theo wave; máy phát điện cần bảo vệ (mất = tối).
- **m05 Nhà Máy:** thùng nổ dây chuyền; điện + nước nhân sát thương Điện.
- **m06 Đập:** mực nước dâng 1 bậc mỗi wave từ wave 5 (tối đa 4), mỗi bậc người và zombie chậm 15%; Điện lan trong nước; cửa xả.
- **m07 Rừng Nấm:** bào tử hồi máu zombie; lửa đốt sạch bào tử; rễ cản đường.
- **m08 Tháp Chuông:** nhiều tầng nối cầu thang (đổi tầng = đổi lớp va chạm); chuông gọi đàn mỗi 40 s.
Danh sách zombie cho phép: mọi map dùng toàn bộ 24 loại theo `from_wave`; map có thể thêm trọng số ×2 cho 2 loại hợp chủ đề (m02: z04, z24; m03: z08, z11; m04: z18, z10; m05: z03, z08; m06: z21, z04; m07: z09, z17; m08: z24, z20; m01: z01, z05).

### 11.2 Độ khó
- **Normal** → **Hard** mở sau khi đạt wave 20 ở Normal. **Hard:** HP ×1.5, Money ×1.5, elite sớm hơn (xác suất ×1.5).
- **Blood Moon:** ở mọi wave boss của Hard (và sự kiện Trăng Máu): tint đỏ, zombie +25% tốc, kill rơi **Diamond ×2**.
- **Endless:** không có wave cuối; điểm = wave đạt được.

### 11.3 Ba raid (4 người, mở sau wave 30 Normal)
Mỗi raid: 3 giai đoạn (pha 1: xử lý cơ chế; pha 2: boss + cơn bão; pha 3: boss cuối + chuỗi), arena riêng (map raid), không có wave thường (zombie xuất hiện theo kịch bản của pha), HP boss theo công thức 7.3 với `n = 4`, đồng đội có thể cứu nhau, thất bại khi cả đội gục. Thưởng: 5 Huy hiệu + súng Mythic độc quyền (tỉ lệ 15% mỗi lần hạ, bảo đảm sau 7 lần).
| ID | Raid | Định dạng | Cơ chế | Thưởng độc quyền |
|---|---|---|---|---|
| r01 | **Mỏ Tâm Thạch** | 4 người · 3 giai đoạn | Boss: Trái Tim Mỏ — pha 1: phá 4 trụ tinh thể (cả đội chia 2 nhóm); pha 2: cơn bão mảnh vỡ + lấy lõi; pha 3: nổ chuỗi (tránh vòng đỏ, khiên cộng hưởng). | Súng Mythic 'Lục Cuối Ngày', 'Đại Pháo Tâm Thạch' (L) |
| r02 | **Nhà Thờ Sương** | 4 người · 3 giai đoạn | Boss: Giám Mục Sương — pha 1: gọi tín đồ (đánh theo thứ tự màu); pha 2: 'Sương đỏ' khóa kỹ năng 5s, phải đứng trong vòng sáng; pha 3: hóa Sương nhiều thân (3 bản sao, chỉ 1 thật). | Súng Mythic 'Súng Mưa Kim', 'Súng Tận Thế Sương', pet Mythic 'Bóng Sương Cổ' |
| r03 | **Trạm Thủy Triều** | 4 người · 3 giai đoạn | Boss: Cô Hồn Đại Dương — pha 1: sóng thần theo chu kỳ (leo lên bệ); pha 2: phao điện (kết nối 3 cột); pha 3: 'chìm' (giữ hơi — phải đứng trong bong bóng). | Súng Mythic 'Trường Mặt Trăng Mất', mỹ phẩm raid |

### 11.4 Mười sự kiện
Sự kiện chạy theo **lịch server** (online) hoặc theo **lịch giả lập** (offline: bật ngẫu nhiên theo ngày lịch để thử). Cấu hình trong `events.json` (thời gian, hiệu ứng, thưởng); client chỉ hiển thị banner và áp modifier do server/`MatchConfig` gửi.
| ID | Sự kiện | Hiệu ứng | Khi nào |
|---|---|---|---|
| e01 | **Trăng Máu Cuối Tuần** | Mọi trận Hard ×2 Diamond; world boss Cự Nhân Trăng Máu mỗi CN 20:00 | T6 18:00 → CN 23:59 |
| e02 | **Sương Dâng** | Mọi zombie có 15% xác suất là elite; Money ×1.5 | 2 lần/tháng · 3 ngày |
| e03 | **Lễ Hội Đèn Lồng** | Thỏ Đèn Lồng + boss Bà Chúa Đèn Lồng + thùng sự kiện | Tết Trung thu · 14 ngày |
| e04 | **Đêm Cung Cấp** | Supply drop mỗi 2 wave; chip rơi nhiều | 1 lần/tháng · 2 ngày |
| e05 | **Boss Rush** | Chuỗi boss (b01…b15) mỗi 3 wave; bảng xếp hạng riêng | Mỗi mùa 1 tuần |
| e06 | **Tuần Cơ Khí** | Tháp +30% sát thương; Cơ Khí Sư/Gọi Hồn XP ×2 | 1 tuần/mùa |
| e07 | **Thử Thách Hằng Ngày (Daily Challenge)** | Seed cố định toàn server + 2 mutator; ai cũng chơi cùng một seed; BXH ngày | Mỗi ngày 00:00 |
| e08 | **Tuần Raid** | Raid thưởng ×2 Huy hiệu | Hàng tháng |
| e09 | **Điểm Danh 7 ngày** | Phần thưởng đăng nhập (không mất tiến độ nếu bỏ lỡ) | Luôn luôn |
| e10 | **Mùa (Season)** | Track 40 mốc, sao reset, BXH mùa, vật phẩm mùa | ~4 tuần |

### 11.5 Mười hai mutator (Daily Challenge / Boss Rush)
Daily Challenge = seed ngày + **2 mutator** ngẫu nhiên có seed + độ khó Normal/Hard cố định; Boss Rush = 1 mutator/boss.
| ID | Mutator | Hiệu ứng |
|---|---|---|
| mu01 | **Đêm Không Đạn** | Mọi súng −30% tốc bắn; Q/E/R hồi chiêu −25% |
| mu02 | **Máu Thủy Tinh** | Máu người chơi −50%; sát thương +30% |
| mu03 | **Mưa Lửa** | Mọi 20s một đợt mưa lửa vòng đỏ (cả hai phe) |
| mu04 | **Bầy Đàn** | Zombie ×1.6 số lượng, −35% máu |
| mu05 | **Giáp Nặng** | Zombie +50% giáp, mọi súng +20% xuyên giáp |
| mu06 | **Ma Cà Rồng** | Người chơi hồi 2% sát thương gây ra; không hồi tự nhiên |
| mu07 | **Chỉ Súng Ngắn** | Chỉ dùng slot 1; slot 1 +80% sát thương |
| mu08 | **Mù Sương** | Tầm nhìn 6 ô; zombie thêm Bóng Mờ |
| mu09 | **Điện Từ** | Mọi sát thương Điện +60%; zombie dẫn điện lan 40% |
| mu10 | **Không Hồi Sinh** | Không vé hồi sinh; Diamond ×1.4 |
| mu11 | **Tốc Độ** | Mọi thứ nhanh +25% (cả người chơi) |
| mu12 | **Nhân Đôi Elite** | Elite xuất hiện sớm từ wave 5, ×1.5 |

---

## 12. Thú cưng, trứng, thùng

### 12.1 Quy tắc pet
- **Chỉ tăng chỉ số**; pet đi theo người chơi (sprite 32×32 hoạt ảnh đi 4 khung, idle 2), **không gây sát thương**. Pet là **modifier** `{stat, op:"add_pct", value, source:"pet:p07"}` trong `MatchConfig`.
- **Slot:** 1 khi bắt đầu; ô 2 mở ở **Camp Lv15**; ô 3 ở **Camp Lv35**. Chỉ số của các pet cộng dồn; **tổng sức mạnh các pet ≤ +25%** sát-thương-tương-đương.
- **Độ hiếm & ngân sách (% sức mạnh @Lv1, 0★):** Common 1.0% · Uncommon 1.5% · Rare 2.2% · Epic 3.2% · Legendary 4.5% · Mythic 6.0%.
- **Cấp 1→20:** giá trị ×`(1 + 0.05·(Lv − 1))` (Lv20 = ×1.95). Lên cấp bằng **Thức ăn pet**: cấp L→L+1 cần `5 + 3·L` thức ăn. Nhận thức ăn sau mỗi trận: `floor(wave / 2)` + thưởng nhiệm vụ.
- **Sao ★ 0→5:** mỗi ★ **+10%** (5★ = ×1.5 cộng dồn kiểu `1 + 0.10·★`). Lên sao bằng **trùng cùng loài**: ★1 cần 1 bản trùng, ★2 cần 2, ★3 cần 3, ★4 cần 4, ★5 cần 5. Pet trùng khi đã 5★ → đổi thành 10 Thức ăn pet. **Không có "hợp nhất khác loài".**
- Giá trị hiển thị `max` trong bảng = Lv20 + 5★.
- **Quy đổi 1% sức mạnh →** dmg +1.0% · hp +1.6% · crit +0.5% · tốc chạy +0.7% · Diamond +1.25% · bán kính nhặt +3% · hồi máu +0.05%/s · giảm hồi chiêu +1.5% · giảm sát thương +0.9% · XP +1.2% · dmg boss +1.4% · dmg kỹ năng +1.0%. Chia ngân sách: 2 chỉ số 60/40; 3 chỉ số 50/30/20. (Bảng pet dưới đã tính sẵn.)

### 12.2 Hai mươi sáu pet
| ID | Pet | Độ hiếm | Chỉ số (Lv1 → Lv20, 0★) | Nguồn |
|---|---|---|---|---|
| p01 | **Mèo Bến Cảng** | Common | bán kính nhặt +1.8% → +4.9%; tốc chạy +0.28% → +0.8% | Trứng Thường · Thùng Thú |
| p02 | **Chó Gác Cổng** | Common | HP +0.96% → +2.6%; giảm sát thương +0.36% → +1% | Trứng Thường · Thùng Thú |
| p03 | **Quạ Đưa Tin** | Common | XP +0.72% → +2%; Diamond +0.5% → +1.4% | Trứng Thường · Thùng Thú |
| p04 | **Chuột Cống Nhặt Nhạnh** | Common | Diamond +0.75% → +2%; bán kính nhặt +1.2% → +3.3% | Trứng Thường · Thùng Thú |
| p05 | **Thỏ Chạy Cỏ** | Uncommon | tốc chạy +0.63% → +1.7%; hồi máu/s +0.03% → +0.1% | Trứng Thường · Thùng Thú |
| p06 | **Cú Đêm** | Uncommon | chí mạng +0.45% → +1.2%; sát thương boss +0.84% → +2.3% | Trứng Thường · Thùng Thú |
| p07 | **Rùa Giáp** | Uncommon | giảm sát thương +0.81% → +2.2%; HP +0.96% → +2.6% | Trứng Thường · Thùng Thú |
| p08 | **Dơi Lửa** | Uncommon | sát thương +0.9% → +2.5%; chí mạng +0.3% → +0.8% | Trứng Thường · Thùng Thú |
| p09 | **Ếch Sương** | Uncommon | hồi máu/s +0.04% → +0.1%; HP +0.96% → +2.6% | Trứng Thường · Thùng Thú |
| p10 | **Cáo Than** | Rare | sát thương +1.32% → +3.6%; Diamond +1.1% → +3% | Trứng Hiếm · Thùng Thú |
| p11 | **Sói Xám Tường** | Rare | sát thương +1.32% → +3.6%; HP +1.41% → +3.8% | Trứng Hiếm · Thùng Thú |
| p12 | **Ong Đồng Hồ** | Rare | giảm hồi chiêu +1.98% → +5.4%; tốc chạy +0.62% → +1.7% | Trứng Hiếm · Thùng Thú |
| p13 | **Nhện Thủy Tinh** | Rare | chí mạng +0.66% → +1.8%; sát thương kỹ năng +0.88% → +2.4% | Trứng Hiếm · Thùng Thú |
| p14 | **Rắn Băng** | Rare | giảm sát thương +1.19% → +3.2%; giảm hồi chiêu +1.32% → +3.6% | Trứng Hiếm · Thùng Thú |
| p15 | **Thỏ Đèn Lồng** | Rare | XP +1.58% → +4.3%; Diamond +1.1% → +3% | Event Lễ Hội Đèn Lồng |
| p16 | **Gấu Thợ Rèn** | Epic | HP +2.56% → +7%; giảm sát thương +0.86% → +2.4%; sát thương +0.64% → +1.7% | Trứng Hiếm · Thùng Thú |
| p17 | **Đại Bàng Đèn Pha** | Epic | chí mạng +0.8% → +2.2%; sát thương +0.96% → +2.6%; bán kính nhặt +1.92% → +5.2% | Trứng Hiếm · Thùng Thú |
| p18 | **Hồ Ly Điện** | Epic | sát thương kỹ năng +1.6% → +4.4%; giảm hồi chiêu +1.44% → +3.9%; tốc chạy +0.45% → +1.2% | Trứng Sương · Thùng Thú |
| p19 | **Hươu Than Hồng** | Epic | sát thương +1.6% → +4.4%; sát thương boss +1.34% → +3.7%; HP +1.02% → +2.8% | Trứng Sương · Thùng Thú |
| p20 | **Thằn Lằn Mỏ Tâm Thạch** | Epic | Diamond +2% → +5.5%; XP +1.15% → +3.1%; bán kính nhặt +1.92% → +5.2% | Trứng Sương · Thùng Thú |
| p21 | **Quạ Máu** | Epic | sát thương +1.6% → +4.4%; chí mạng +0.48% → +1.3%; sát thương boss +0.9% → +2.4% | Event Trăng Máu |
| p22 | **Cá Voi Bay Sương** | Legendary | HP +3.6% → +9.8%; hồi máu/s +0.07% → +0.2%; giảm sát thương +0.81% → +2.2% | Trứng Sương · Thùng Thú (Legendary) |
| p23 | **Rồng Con Đồng Hồ** | Legendary | sát thương +2.25% → +6.1%; giảm hồi chiêu +2.02% → +5.5%; chí mạng +0.45% → +1.2% | Trứng Sương · Thùng Thú (Legendary) |
| p24 | **Phượng Hoàng Tro** | Legendary | hồi máu/s +0.11% → +0.3%; sát thương +1.35% → +3.7%; HP +1.44% → +3.9% | Trứng Sương · Thùng Thú (Legendary) |
| p25 | **Bóng Sương Cổ** | Mythic | sát thương +3% → +8.2%; chí mạng +0.9% → +2.5%; giảm hồi chiêu +1.8% → +4.9% | Raid Nhà Thờ Sương (lần đầu hạ boss) |
| p26 | **Linh Thú Tâm Thạch** | Mythic | Diamond +3.75% → +10.2%; XP +2.16% → +5.9%; sát thương +1.2% → +3.3% | Phần thưởng mùa (track cuối) |

**Trứng:** 3 loại. Ấp theo **số wave đã chơi** (không theo giờ thật): Trứng Thường **30 wave**, Hiếm **60 wave**, Sương **100 wave**; ấp tối đa 2 trứng cùng lúc (ô thứ 2 mở ở Camp Lv10). Kết quả theo loại trứng (có seed/RNG server):
| Trứng | Common | Uncommon | Rare | Epic | Legendary | Mythic |
|---|---|---|---|---|---|---|
| Thường | 60 | 30 | 10 | — | — | — |
| Hiếm | — | 40 | 40 | 18 | 2 | — |
| Sương | — | — | 40 | 45 | 14 | 1 |
Trong cùng độ hiếm chọn đều ngẫu nhiên trong nhóm pet có `source` chứa "Trứng" hoặc hợp lệ (pet chỉ từ sự kiện/raid/mùa không ra từ trứng).

### 12.3 Tám loại thùng
- Màn mở thùng: lưới **6 ô phần thưởng kèm %**; nút **Mở 1 / Mở 3 / Mở tất cả / Mua thùng**; **tỉ lệ công khai** trong game (menu Thùng → Tỉ lệ).
- Mỗi thùng có **nhóm phần thưởng**: súng/chip/pet/thẻ class có `source` = tên thùng ở các bảng 8.4 và 12.2, cộng chip và Mảnh súng. Một lần mở = chọn **ô** theo % rồi chọn ngẫu nhiên đồng đều một món độ hiếm đó trong nhóm (ô cùng độ hiếm là các món khác nhau trong nhóm).
- Cấu trúc **A** (6 ô: 40/17/17/17/8/1) và **B** (50/30/14/5/1); số trong bảng là %.
- **Pity (bảo hiểm):** chắc chắn **Legendary** sau 50 lần mở thùng không ra Legendary, **Mythic** sau 150 lần (bộ đếm theo từng loại thùng; ra thì reset).
- RNG thùng: offline dùng RNG thường (xorshift32, seed theo thời gian + bộ đếm); **online: chỉ server** quay (CSPRNG `crypto.randomBytes`), client chỉ chạy hoạt ảnh trên kết quả nhận được. Mỗi lần mở ghi sổ cái (transaction id idempotent).
| Thùng | Cấu trúc | Cách có | Tỉ lệ (%) theo ô | Nội dung |
|---|---|---|---|---|
| **Thùng Quân Dụng** | B | Money/Huy hiệu · mốc sao | Common 0 · Uncommon 50 · Rare 30 · Epic 14 · Legendary 5 · Mythic 1 | Súng/chip hệ bộ binh: súng Common–Epic (Ống Tiêm Nấm, Súng Tia Hội, Trường Phân Tử, Pháo Hồn…), Legendary 'Súng Bão Mảnh', chip. |
| **Thùng Hải Cảng** | A | Huy hiệu · mốc sao | Rare 40 · Epic 17 · Epic 17 · Epic 17 · Legendary 8 · Mythic 1 | Súng bến cảng: Lao Neo Bến, Pháo Neo, Pháo Nhiệt Hạch, Lưỡi Sương (Legendary). |
| **Thùng Phòng Lạnh** | A | Huy hiệu · mốc sao | Rare 40 · Epic 17 · Epic 17 · Epic 17 · Legendary 8 · Mythic 1 | Súng Băng/Điện: Súng Hơi Lạnh, Súng Dây Sét, Trường Tia, Súng Hồ Quang, Súng Từ Trường. |
| **Thùng Đồng Hồ** | A | Huy hiệu (đắt) | Rare 40 · Epic 17 · Epic 17 · Epic 17 · Legendary 8 · Mythic 1 | Cơ khí và tia: Phi Đao Xưởng, Cưa Vòng, Súng Đồng Hồ Bastion (L), Súng Tia Bình Minh (L), Giáo Quang (L). |
| **Thùng Thú** | B | Huy hiệu · mốc sao · sự kiện | Common 50 · Uncommon 30 · Rare 14 · Epic 5 · Legendary 1 · Mythic 0 | Pet (xem Phụ lục C): trứng/thẻ pet 6 độ hiếm. |
| **Thùng Chip** | B | Money | Common 50 · Uncommon 30 · Rare 14 · Epic 5 · Legendary 1 · Mythic 0 | Chip (9 loại) và vé đổi perk. |
| **Thùng Sự Kiện** | A | Vé sự kiện | Rare 40 · Epic 17 · Epic 17 · Epic 17 · Legendary 8 · Mythic 1 | Vật phẩm theo sự kiện (súng/pet/mỹ phẩm giới hạn). |
| **Thùng Mùa** | B | Track mùa | Uncommon 50 · Rare 30 · Epic 14 · Legendary 5 · Mythic 1 | Phần thưởng track mùa (không bán). |

**Giá thùng (đề xuất, trong `economy.json`):**
| Thùng | Giá |
|---|---|
| Quân Dụng | 3,000 Money hoặc 10 Huy hiệu |
| Hải Cảng | 25 Huy hiệu |
| Phòng Lạnh | 25 Huy hiệu |
| Đồng Hồ | 60 Huy hiệu |
| Thú | 20 Huy hiệu |
| Chip | 2,500 Money |
| Sự kiện | 1 Vé sự kiện |
| Mùa | chỉ từ track mùa (không bán) |
Nguồn miễn phí: mốc sao (15★, 50★ — xem 13.4), lần đầu hạ boss, hoàn thành Tutorial, mã quà, điểm danh.

---

## 13. Kinh tế & tiến trình

### 13.1 Các loại tiền
| Loại | Dùng ở | Kiếm | Tiêu | Lưu ở |
|---|---|---|---|---|
| **Diamond** (Mảnh Tâm Thạch) | Trong trận | Zombie rơi, wave/Skip, Blood Moon ×2, combo | Súng kế, Dmg+, HP+, tháp/bẫy | **Chỉ trong sim**; hết hạn cuối trận |
| **Money** (Xu Đồng) | Ngoài trận | Kết quả trận, nhiệm vụ, sao, điểm danh | Mua súng/class, nâng +N, chip, đổi perk, thùng Quân Dụng/Chip | Hồ sơ (local/server) |
| **Huy hiệu** (Huy Hiệu Giữ Đèn) | Ngoài trận | Hạ boss (1), hạ raid (5), nhiệm vụ tuần | Thùng (Hải Cảng, Phòng Lạnh, Đồng Hồ, Thú), thưởng mùa | Hồ sơ |
| **Sao** (Sao Cảnh Vệ) | Ngoài trận | Nhiệm vụ, thành tựu (reset theo mùa) | Mốc thưởng của track sao | Hồ sơ |
| **Mảnh súng** | Ngoài trận | Súng trùng/phân rã | Nâng +4 trở lên | Hồ sơ |
| **Thức ăn pet**, **Trứng**, **Vé hồi sinh**, **Diamond Boost**, **Vé sự kiện**, **Thẻ class** | Ngoài trận | Nhiệm vụ, điểm danh, thùng, rơi trong trận, mã quà | Pet, ấp trứng, hồi sinh, +1,000 Diamond đầu trận, thùng sự kiện, mở class | Hồ sơ |
| **Pha Lê Sương** (Premium) | **TẮT** | — | — | Cột `premium_crystal` luôn = 0; endpoint `/shop/premium/*` luôn trả `403 feature_disabled`; UI ẩn mọi thứ Premium; **không tích hợp SDK thanh toán** |

Nguyên tắc: mọi thứ kiếm bằng chơi; **không bán sức mạnh bằng tiền thật**; không có chuỗi "mua bằng tiền thật" trong game.

### 13.2 Thưởng sau trận
- **Money** = `base(w) + 300 × boss_hạ + floor(tổng_kill / 10)`, với `base(w) = 20·w²` nếu `w ≤ 50`, ngược lại `50,000 + 1,200·(w − 50)`; **Hard ×1.5**; sự kiện/mutator nhân thêm; co-op: mỗi người nhận 100% phần của mình (theo wave chung).  Tham chiếu: w10 ≈ 2,000 · w20 ≈ 8,000 (+boss) · w50 ≈ 50,000.
- **Huy hiệu:** 1 mỗi boss thường hạ; 5 mỗi raid hạ.
- **XP class** = `50 × w + 400 × boss_hạ` (×1.5 Hard). **Camp XP** = `20 × w + 200 × boss_hạ`.
- **Thức ăn pet** = `floor(w / 2)`.
- **Thùng/trứng rơi:** lần đầu hạ mỗi boss: 1 Thùng Quân Dụng; trứng theo 7.6.
- Trận bỏ giữa chừng vẫn nhận thưởng theo wave đã đạt (÷2 nếu bỏ khi chưa chết).

### 13.3 Camp (cấp tài khoản) & mở khóa
`XP(L → L+1) = round(400 × L^1.3)`, trần Lv50. Mở khóa:
| Camp Lv | Mở |
|---|---|
| 1 | Sảnh, Cửa hàng, Súng, Solo Normal, Bãi Bắn Thử |
| 2 | Nhiệm vụ hằng ngày |
| 5 | Thú cưng, Thùng thứ hai trong kho |
| 8 | Bảng xếp hạng |
| 10 | Ô ấp trứng thứ 2, Thùng Chip |
| 15 | Ô pet thứ 2 |
| 20 | Raid (còn cần wave 30 Normal), Co-op quick match |
| 25 | Daily Challenge |
| 35 | Ô pet thứ 3 |
| 40 | Boss Rush |
Hard mở bằng điều kiện riêng (wave 20 Normal), không theo Camp.

### 13.4 Track sao (mùa 30 ngày)
Mốc: **5★ = 4,000 Money · 15★ = 1 Thùng Quân Dụng · 30★ = 1 Trứng Thường · 50★ = 1 Thùng Hải Cảng · 80★ = 1 Trứng Hiếm · 120★ = Thùng Mùa**. Hết mùa: Sao về 0, mốc làm lại; pet Mythic cuối track mùa (p26) cần hoàn thành 3 mùa liên tiếp hoặc 300★ cộng dồn.

### 13.5 Nhiệm vụ
- **Hằng ngày:** 3 nhiệm vụ ngẫu nhiên có seed theo ngày từ pool dưới; làm xong nhận Sao + Money. **Hằng tuần:** 3 nhiệm vụ lớn. **Thành tựu:** một lần.
| Loại | Ví dụ (thưởng) |
|---|---|
| Daily | Đạt wave 5 (1★) · combo 35 (1★) · qua 15 wave (1★) · dùng kỹ năng 60 lần (2★) · đạt wave 10 trong 3 trận (3★) · mua súng thứ 4 trong một trận (1★) · hạ 200 zombie (1★) · hạ 1 boss (2★) · gây 20 phản ứng nguyên tố (2★) · dùng 3 class khác nhau (3★) |
| Weekly | Qua 150 wave tổng (5★ + 1,500 Money) · hạ 5 boss (5★ + 10 Huy hiệu) · hoàn thành 5 co-op (5★ + 1 Thùng Thú) · đạt wave 25 Hard (8★ + 1 Trứng Hiếm) |
| Thành tựu | Hạ 1,000 / 10,000 / 100,000 zombie · mở 50 thùng · sở hữu 20 / 40 / 64 súng · class Lv50 · pet 5★ · hạ cả 21 boss (thưởng Money, Huy hiệu, danh hiệu) |
- Đếm nhiệm vụ bằng **bộ đếm sự kiện tên cố định** do sim phát (`kills`, `kills_by_type`, `waves_cleared`, `skills_used`, `boss_kills`, `reactions`, `combo_max`, `guns_bought`, `revives`…); online: server lấy từ replay.

### 13.6 Điểm danh 7 ngày & mã quà
- Điểm danh (bỏ lỡ **không mất tiến độ**; chỉ tăng ngày khi đăng nhập): D1 500 Money · D2 1 Diamond Boost · D3 1,000 Money · D4 5 Thức ăn pet · D5 2,000 Money · D6 1 Vé hồi sinh · D7 1 Trứng Thường + 3,000 Money. Claim một lần/ngày (online: server chống claim kép).
- **Nhập mã** trong Cài đặt: mã đã định nghĩa trong `redeem_codes.json` (offline) hoặc bảng server (online); mỗi mã dùng 1 lần/tài khoản; ví dụ mã thử `WELCOME2026` = 2,000 Money + 1 Diamond Boost.

### 13.7 Bảng xếp hạng
Theo **wave** (Normal/Hard/Endless, theo map), **kill**, **nhóm** (co-op, tên cố định), **Daily Challenge** (theo ngày), **Boss Rush**. Online: server ghi từ kết quả đã replay xác minh. Offline: chỉ kỷ lục cá nhân.

---

## 14. Sảnh & giao diện (Tiếng Việt + English)

### 14.1 Sảnh đi bộ
- Căn cứ **40 × 30 ô**, đi bộ bằng joystick/WASD (cùng điều khiển với trận); đứng gần quầy → nút **Mở** (hoặc chạm quầy).
- **Sidebar luôn hiện** (mobile-first): Cửa hàng · Thùng · Thú cưng · Sự kiện · Các lớp; dưới cùng **Súng / CHƠI / Nâng cấp**. Mọi menu mở được bằng nút, không bắt buộc đi bộ tới quầy.
- Các quầy: **Súng** (menu 4 slot), **Nâng cấp** (+N/perk/chip), **Class + mastery** (có Dùng thử), **Cổng Chơi** (chế độ/map/độ khó/solo hoặc squad), **Thùng**, **Thú cưng**, **Nhiệm vụ**, **Sự kiện/điểm danh**, **Bảng xếp hạng**, **Bãi Bắn Thử**, **Cài đặt** (âm, rung, rung màn, đồ họa, nhập mã), **Thương nhân** (đổi Huy hiệu lấy vật phẩm tiêu hao), **Gương** (đổi cosmetic/danh hiệu).
- Người chơi khác (online) chỉ hiện dạng bóng mờ ở sảnh với tên (tối đa 8 người/kênh); không chat văn bản, chỉ 8 emote.

### 14.2 Danh sách màn hình
| Màn | Thành phần |
|---|---|
| **Boot** | Logo Pixel Bastion, thanh tải, phiên bản; online: kiểm tra phiên bản app/nội dung |
| **Tài khoản** (M8) | Đăng nhập khách / tạo tài khoản mật khẩu + mã khôi phục |
| **Sảnh** | Căn cứ đi bộ, sidebar, thanh tiền trên cùng (Money, Huy hiệu, Sao, Camp Lv) |
| **Cổng Chơi** | Chế độ, map (khóa/mở), độ khó, class, loadout 4 slot, pet, (co-op: tạo/vào phòng bằng mã 6 ký tự hoặc ghép nhanh), nút BẮT ĐẦU, kỷ lục |
| **Súng/Loadout** | 4 ô loadout trên cùng (hiếm + hậu tố +N), 4 tab slot, lưới thẻ (Đang dùng / Đã sở hữu / Khóa giá Money / Từ Thùng), panel chi tiết (perk, DPS, tầm, xuyên…), nút Mua / Trang bị / Thử bắn / Đi tới Thùng |
| **Nâng cấp** | Chọn súng → +N hiện tại → +N kế → chi phí Money + Mảnh → Nâng cấp; tab Perk (đổi perk), tab Chip (gắn/tháo) |
| **Class** | Lưới 14 class (khóa/mở, giá), chi tiết passive + Q/E/R/T (mô tả, hồi chiêu), **cây Mastery 3 nhánh × 6 nốt** (chạm nốt để thêm điểm, hiện điểm còn), nút Dùng thử, Đặt lại, Tự động |
| **Pet** | Kho pet, slot pet, nâng cấp (Thức ăn), sao, ấp trứng (thanh tiến độ theo wave) |
| **Thùng** | Kho thùng, màn mở (lưới 6 ô + %), Mở 1/3/tất cả, bảng tỉ lệ + pity, hoạt ảnh quay |
| **Nhiệm vụ** | Daily/Weekly/Thành tựu, track sao với 6 mốc, nút nhận |
| **Sự kiện** | Sự kiện đang chạy (banner + thời gian), điểm danh 7 ngày |
| **Bảng xếp hạng** | Tab: Wave / Kill / Nhóm / Daily / Boss Rush; lọc map + độ khó |
| **Cửa hàng** | Súng (4 tab slot) + Class + Chip + Thùng + vật phẩm tiêu hao, giá Money/Huy hiệu |
| **Cài đặt** | Ngôn ngữ VI/EN · Master/SFX/Nhạc · Rung màn 0–100% · Rung thiết bị · Auto-aim · Auto-fire · Joystick cố định/nổi · Kích thước nút · Đồ họa (Cao/Thấp) · Chế độ mù màu · Nhập mã · Liên kết tài khoản |
| **HUD trận** | Trên trái: thanh HP (số), khiên; trên giữa: **WAVE n**, đồng hồ wave, số zombie còn lại; trên phải: Diamond, nút AUTO, ⏸, combo; dưới trái: joystick; trái giữa: bảng BUY (V súng kế/Dmg+, C HP+) kèm giá; dưới phải: nút **Dash**, **Q E R**, **T (thanh nạp Ult)**, đổi súng (4 ô slot); thanh máu boss trên cùng khi có boss; thanh máu đồng đội (co-op) |
| **Pause** | Tiếp tục · Cài đặt · Bỏ trận (xác nhận) |
| **Last Stand/Spectator** | Đếm ngược 20 s, nút Vé hồi sinh, xem đồng đội (co-op) |
| **Kết quả** | "WIPED OUT" hoặc "VICTORY" (raid), wave, kill theo loại, boss, Diamond nhặt, Money/XP/Camp XP/Huy hiệu/Sao, thùng/trứng rơi, kỷ lục mới, bảng xếp hạng nhóm; nút Chơi lại / Sảnh |

### 14.3 Quy tắc UI
- UI pixel, khung 9-slice 8 px, viền `ink0`, nền `ink1`/`ink2`, chữ `white`, nhấn mạnh `ye1`; màu độ hiếm theo 8.2.
- Vùng chạm tối thiểu **48 × 48 px logic**; hỗ trợ safe area bằng `DisplayServer.get_display_safe_area()`.
- Mọi chuỗi qua `tr()`; file `locale/ui.csv` cột `keys,vi,en` (tên súng/class/pet/zombie cũng ở đây: `WPN_G101`, `CLS_C01`, `PET_P01`, `ZED_Z01`, `BOSS_B01`…). Ví dụ: `UI_PLAY` CHƠI/PLAY · `UI_SHOP` CỬA HÀNG/SHOP · `UI_WAVE` ĐỢT/WAVE · `UI_WIPED` BỊ TIÊU DIỆT/WIPED OUT · `UI_BUY_NEXT` SÚNG KẾ/NEXT GUN · `UI_UPGRADE` NÂNG CẤP/UPGRADE.
- Font **VT323** cho mọi chữ (kích thước 16/24/32 px); **Fairfax / Fairfax HD** dự phòng chữ nhỏ HUD ≤ 12 px. Kiểm dấu tiếng Việt bằng chuỗi `ẮẰẲẴẶ Ơ Ư Đ Ữ Ỵ ầệỗ ỹ ợ ự` trong test.
- Truy cập: chế độ **mù màu** (vòng cảnh báo đổi màu + hình dạng/viền khác), thang chữ 100/125/150%, phụ đề độ hiếm bằng chữ (không chỉ bằng màu), rung màn 0–100%.

---

## 15. Nghệ thuật (pixel art tự tạo) & game feel

### 15.1 Phong cách
- Pixel 2D top-down, góc nhìn **3/4 từ trên xuống** (thấy đỉnh đầu và vai). Tham khảo tinh thần (không chép) Enter the Gungeon / Brotato / Nuclear Throne: hình khối rõ, ít chi tiết vụn, đọc được khi 100 con trên màn.
- **Không dùng ảnh AI, không "pixelize" ảnh AI.** Mọi pixel do code đặt: hình cơ bản (chữ nhật, elip pixel-perfect), **bản đồ ký tự (ASCII pixel map)** cho chi tiết. Có thể vẽ tay bằng Aseprite/LibreSprite nhưng vẫn phải tuân palette.
- Mục tiêu chất lượng: "như người vẽ tay có chủ đích" — có chiều sâu, không phẳng lì, không vuông như hộp; cũng không chi tiết li ti kiểu AI.

### 15.2 Quy tắc cứng
1. **Bảng màu 40 màu** dưới đây. Cấm màu ngoài bảng. Alpha chỉ **0 hoặc 255** (trừ bóng dưới chân: alpha ~45% cho phép).
2. **Viền ngoài tối 1 px** màu `ink0`, luôn kín, không viền đôi, không thủng. Chi tiết trong ngăn bằng viền trong `ink0` hoặc màu tối nhất của họ màu.
3. **3–4 sắc độ mỗi họ màu**; sáng từ **trên-trái**; bóng đổ hơi ngả tím/xanh (dùng `ink*`).
4. Không gradient, không dither, không blur, không anti-alias.
5. Highlight chọn lọc vài pixel; không pixel lạc (mồ côi).
6. Chi tiết < 2 px chỉ dùng cho mắt/đốm sáng.
7. Người chơi tương phản cao (quân phục xanh `gr*`, da `sk*`); zombie da lục xám `zo*` trên sàn tối → dễ phân biệt.

### 15.3 Bảng màu (Bastion-40) — hex
```
ink0 14111f   ink1 231d38   ink2 342c52   ink3 4d4574   ink4 7b72a3   ink5 b3adce   white f7f3ff
sk0  8f4a3c   sk1  c9785a  sk2  eaa57c   sk3  ffd2a8
gr0  2a3d2e   gr1  466b3a  gr2  6f9a44   gr3  a4c95a
zo0  28423f   zo1  4c7a68  zo2  86b08a   zo3  c5dba4
br0  3a2230   br1  6b3f33  br2  a06a43   br3  d19a63
rd0  5a1f3a   rd1  a02e3c  rd2  e0503f   rd3  ff9a73
or1  d9621e   or2  f59a2a  ye1  ffd23f   ye2  fff3a3
cy0  1e4a7a   cy1  2f86b8  cy2  5ac8e0   cy3  b5f0f2
pu0  3d2a6b   pu1  6b44a8  pu2  a475d8
st1  5d6a8f   st2  98a6c4
```
Gợi ý dùng: `ink*` viền/UI/bóng; `sk*` da người; `gr*` quân phục; `zo*` da zombie/cỏ úa; `br*` gỗ/đất/tóc nâu; `rd*` máu/cảnh báo/HP; `or*, ye*` lửa/đạn/Diamond; `cy*` băng/điện/khiên; `pu*` độc/hiếm; `st*` kim loại/bê tông.

### 15.4 Kích thước sprite
| Đối tượng | Khung | Ghi chú |
|---|---|---|
| Tile sàn/tường | **32 × 32** | mỗi map: 5 biến thể sàn + 4 chi tiết (nứt, vệt, cỏ, rác) + tường khối có mặt trên (cao 40 px), liền mạch (tileable) |
| Người chơi (14 class) | **32 × 32** (thân ≈ 26–28 px) | đầu to ≈ 40% chiều cao; thân **không cầm súng** |
| Zombie (23 loại, trừ Khổng Lồ Nhỏ) | **32 × 32** | béo/lớn rộng ≈ 26–28 px; elite dùng cùng sprite + viền shader |
| Mini-boss Khổng Lồ Nhỏ | **48 × 48** | |
| Boss thường (b00–b15, b20) | **64 × 64** | |
| Boss cấu trúc (b09, b11, b13, b16) và boss raid/world (b17–b19) | **96 × 96** | |
| Pet (26) | **32 × 32** (thân ≈ 14–18 px) | đi 4 khung, idle 2; icon 24 × 24 |
| Súng cầm tay (64) | **≈ 20–26 × 8–12 px** trong khung 32 × 32 | nằm ngang nhìn phải; 32 góc dựng sẵn; icon menu = sprite phóng ×2 |
| Vật đặt (tháp, rào, mìn, trạm, robot, hồn) | 16–32 px | |
| Đạn / VFX | 8–32 px | |
| Pickup / vật phẩm | 12–16 px | |
| Icon UI | 16 × 16 / 24 × 24 | icon vật phẩm, tiền, kỹ năng (56 icon kỹ năng 24 × 24 vẽ theo hình dạng + màu họ) |
| Portrait class (menu) | 48 × 48 | vẽ riêng đầu + vai từ cùng bộ tham số |
| Độ phân giải logic | **640 × 360** | phóng số nguyên, Nearest |

### 15.5 Số khung hoạt ảnh
| Đối tượng | Hướng | Khung |
|---|---|---|
| Người chơi | 3 (xuống, lên, ngang + lật) | idle 2 · đi 4 (tiếp xúc – nhấc – tiếp xúc – nhấc, thân nhún 1 px ở khung nhấc) · trúng đòn 1 (flash shader) · chết 4 · cast kỹ năng 2 |
| Zombie | 3 | đi 4 · đánh 2 · chết 4 (+ 2 khung cảnh báo cho zombie có đòn đặc biệt: nhảy, nổ, gồng) |
| Boss | 2 (trước, ngang) | idle 2 · đi 4 · mỗi chiêu 3 · chết 6 |
| Pet | 3 | đi 4 · idle 2 |
| VFX | — | chớp nòng 3 · trúng đạn 3 · nổ 6 · lửa 4 · điện 3 · băng vỡ 4 · độc 4 · air strike 6 · khiên 2 · hồi máu 4 · taunt 3 |
| Pickup | — | 2 (nhấp nhô) |
Chuyển động "sống" (nhún, giật nòng, rung khi chết) làm bằng code.

### 15.6 Sinh asset hàng loạt bằng tham số (bắt buộc, để một AI làm được khối lượng này)
Mục tiêu ≈ 14 class + 24 zombie + 21 boss + 26 pet + 64 súng × 32 góc + 8 tileset. **Không vẽ tay từng khung**; mỗi nhóm có một builder tham số hóa trong `tools/art/`:
- **`build_hero.py`**: 1 bộ xương/thân chung (3 hướng × idle/đi/chết) + **tham số class**: họ màu giáp, kiểu mũ/tóc, vai, balô, phụ kiện, tông da. Bảng nhìn của 14 class:
| ID | Class | Nhìn |
|---|---|---|
| c01 | Vệ Binh | giáp thép `st1/st2` dày, vai to, khiên nhỏ ở lưng, mũ trụ, viền `cy1` |
| c02 | Cuồng Đao | áo da `br*`, tóc rối, băng đô đỏ `rd1`, găng, dao ở thắt lưng |
| c03 | Xạ Thủ | áo quân phục xanh `gr1–gr3`, mũ lưỡi trai, bao đạn chéo ngực |
| c04 | Pháo Thủ | giáp cam `or1`, mũ bảo hộ, balô đạn pháo lớn |
| c05 | Săn Đêm | áo choàng tối `ink2–ink3` có mũ trùm, kính ngắm `cy2` |
| c06 | Sát Thủ Bóng | đồ bó tối `ink1–ink3`, khăn che mặt `pu1`, dải sáng tím |
| c07 | Hỏa Công | giáp đỏ-cam `rd1/or2`, bình xăng sau lưng, kính bảo hộ |
| c08 | Băng Sư | áo choàng lam `cy1–cy3`, tinh thể băng trên vai |
| c09 | Điện Sư | áo vàng `ye1`, cuộn dây trên lưng, tóc dựng, tia xanh `cy3` |
| c10 | Dược Sư | blouse trắng-xanh lục `zo2/white`, bình thuốc `pu1`, khẩu trang |
| c11 | Quân Y | trắng `white` + chữ thập đỏ `rd1`, túi y tế |
| c12 | Cơ Khí Sư | áo liền thân cam `or1`, cờ lê, kính hàn, đai dụng cụ |
| c13 | Chỉ Huy | áo choàng đỏ sẫm `rd0–rd1`, mũ sĩ quan, ống nhòm, cầu vai vàng `ye1` |
| c14 | Gọi Hồn | áo tím `pu0–pu2`, sừng nhỏ/mũ, lồng đèn xanh `cy2` bay cạnh |
- **`build_zombies.py`**: 5 khuôn thân (gầy, béo, to, nhỏ/chạy, bay) × tham số (màu da `zo*`, quần áo, đặc điểm). Bảng nhìn zombie:
| ID | Nhìn | ID | Nhìn |
|---|---|---|---|
| z01 Lê Lết | gầy, da `zo1`, đi khuỵu, tay thõng | z13 Đào Hầm | thấp, tay móng to, đất bám `br1`, mắt nhỏ |
| z02 Chạy Nhanh | gầy, gập lưng, chân dài, mắt đỏ `rd2` | z14 Cháy Âm Ỉ | cháy sém, vệt lửa `or2` trên vai/tóc, da `br0` |
| z03 Béo Phị | bụng to nhiều túi, da `zo1`, rộng 28 px | z15 Tĩnh Điện | tóc dựng, tia `cy3`/`ye1` quanh tay |
| z04 Phun Axit | cổ phình `gr3`, miệng mở, nhỏ giọt axit | z16 Thây Băng | da xanh nhạt `cy2–cy3`, sương lạnh, tinh thể |
| z05 Nhảy Vồ | chân dài, bắp chân to, tư thế nhún | z17 Mẹ Đẻ | rất to, bụng sinh sản nhiều túi `pu1`, rộng 30 px |
| z06 Gào Thét | miệng rộng, họng sáng `rd3`, vai nhô | z18 Y Tá Nhiễm | áo y tá rách `white`/`rd1`, ống tiêm lớn |
| z07 Giáp Cảnh Sát | áo cảnh sát `cy0`, khiên ván `st1` phía trước | z19 Cưa Máy | tay phải là lưỡi cưa `st2`, yếm công nhân `or1` |
| z08 Bom Sống | thuốc nổ `rd1` quấn bụng, đèn nháy `ye1` | z20 Pháo Thủ Nhiễm | ống pháo `st1` trên vai, áo lính rách `gr0` |
| z09 Mang Bào Tử | nấm `pu2/br3` mọc trên lưng, tỏa bào tử | z21 Linh Hồn Mờ | trong suốt 60%, viền `pu2`, không chân (bóng ma) |
| z10 Ký Sinh | thân dài, nhiều xúc tu bám, nhỏ | z22 Khổng Lồ Nhỏ | khổng lồ 48 px, da đỏ-nâu, xích quanh tay |
| z11 Bóng Mờ | bóng tối `ink2`, viền sáng `ink5`, mắt `cy3` | z23 Ấu Trùng | nhỏ 16 px, trắng nhợt `zo3` |
| z12 Ném Mảnh | tay mang tảng bê tông/mảnh sắt `st1`, vai lệch | z24 Bầy Dơi Sương | 10 dơi 8 px xanh tối `zo0`, cánh đập 2 khung |
  Mọi zombie phải **khác nhau rõ về silhouette** (hình dáng, kích thước, phụ kiện), không chỉ đổi màu.
- **`build_bosses.py`**: khung nhân vật to + bộ phận (đầu, thân, tay, vũ khí) ghép từ các hình cơ bản; 21 boss theo tên/cơ chế (bảng 10.4); màu họ chủ đề map (m01 `br*`, m02 `cy*`+`st*`, m03 `st*`+`ink*`, m04 `zo*`+`white`, m05 `gr*`+`ye1`, m06 `cy0–cy1`+`st*`, m07 `pu*`+`br*`, m08 `st2`+`ye1`).
- **`build_guns.py`**: **24 archetype** (mỗi archetype 1 hình gốc nằm ngang 20–26 × 8–12 px) × **64 súng** (khác nhau bằng màu họ độ hiếm, kích thước, phụ kiện, họ màu nguyên tố cho nòng/ống: Lửa `or*`, Băng `cy*`, Điện `ye*`+`cy3`, Độc `pu*`/`gr3`). Sinh **32 góc** (5.2) + `gun_anchors.json` (grip/muzzle/behind_body/flipped) cho mọi súng.
- **`build_pets.py`**: 8 khuôn thú (mèo, chó, chim, thỏ, rùa, cáo, rồng nhỏ, linh hồn) × màu họ độ hiếm + phụ kiện → 26 pet.
- **`build_tiles.py`**: 8 tileset theo bảng màu chủ đề map (11.1); mỗi tileset có sàn/tường/props/hiểm họa; đảm bảo liền mạch bằng kiểm tra viền.
- **`build_ui.py`**: khung 9-slice, nút, thanh, icon (tiền, nguyên tố, độ hiếm, kỹ năng 56, vật phẩm 8, trạng thái).
- **`build_vfx.py`**: hiệu ứng theo bảng 15.5.
Mỗi builder tự xuất PNG + spritesheet JSON (`frames`, `fps`, `anchors`) + ảnh preview ×4 vào `docs/art-preview/` để người duyệt xem nhanh.


### 15.7 Game feel (bắt buộc)
| Hiệu ứng | Thông số |
|---|---|
| Hit-stop | 2 tick khi trúng boss/elite, 1 tick khi hạ elite; không áp cho đạn thường |
| Screen shake | nhẹ 1–2 px khi bắn shotgun/nổ, 3–4 px khi boss dậm; có thanh chỉnh 0–100% |
| Hit flash | sprite trắng 2 khung (shader) |
| Knockback | 0.2–0.5 ô tùy súng (shotgun mạnh), boss miễn nhiễm |
| Số sát thương nổi | trắng; chí mạng/nguyên tố theo màu nguyên tố; viền `ink0` |
| Particles | vỏ đạn, máu (pixel `rd1/rd2`), bụi khi dash, mảnh băng/lửa/điện/độc |
| Âm thanh | tiếng bắn riêng từng loại súng, trúng, zombie chết, mua, wave bắt đầu/kết thúc, boss gầm |

---

## 16. Cấu trúc thư mục & đặt tên

```
pixel-bastion/
  README.md   LICENSE   ASSETS.md   SECURITY.md
  .gitignore                    # .godot/, build/, *.keystore, *.jks, .env, node_modules/, dist/
  docs/
    SPEC.md                     # bản sao đặc tả này (nguồn để sinh JSON)
    art-preview/  screens/
  game/                         # project Godot 4.7.2
    project.godot
    export_presets.cfg          # KHÔNG chứa mật khẩu keystore
    assets/ (sprites/ atlas/ tiles/ ui/ fonts/ audio/ shaders/)
    scenes/
      boot/Boot.tscn
      lobby/Lobby.tscn
      match/Match.tscn
      ui/ (Hud, Pause, Results, PlayGate, Loadout, Upgrade, ClassMenu, Mastery, PetMenu, CrateMenu, Quests, Events, Leaderboard, Shop, Settings, Account, RoomLobby, LastStand)
    scripts/
      autoload/   event_bus.gd settings.gd locale_manager.gd save_manager.gd game_state.gd content_store.gd audio_manager.gd scene_router.gd api_client.gd session.gd match_bridge.gd
      sim/        sim_world.gd sim_fixed.gd sim_rng.gd sim_trig.gd sim_input.gd sim_player.gd sim_zombie.gd sim_ai.gd sim_boss.gd sim_bullet.gd sim_weapon.gd sim_element.gd sim_skill.gd sim_class.gd sim_placeable.gd sim_wave.gd sim_pickup.gd sim_economy.gd sim_flow.gd sim_hash.gd
      view/       match_view.gd actor_view.gd gun_view.gd fx_manager.gd camera_rig.gd damage_numbers.gd
      input/      virtual_joystick.gd aim_touch.gd input_mapper.gd
      meta/       profile.gd crate_roller.gd pet_manager.gd mastery.gd quest_manager.gd economy.gd rewards.gd
      net/        ws_client.gd room_client.gd lockstep.gd
      ui/         ...
    data/         weapons.json weapon_system.json classes.json enemies.json affixes.json bosses.json maps.json maps/m01.json…m08.json raids.json events.json mutators.json pets.json crates.json economy.json quests.json redeem_codes.json items.json waves.json gun_anchors.json
    locale/ui.csv
    tests/        test_runner.gd test_*.gd vectors/*.json
  tools/
    art/          palette.py pixelkit.py build_*.py validate.py sheet.py
    data/         build_data.py   # parse bảng Markdown trong docs/SPEC.md → game/data/*.json + validate
    vectors/      gen_vectors.gd  # sinh test vector tất định
    sim_bot/      bot.gd          # bot mô phỏng đo DPS/tỉ lệ sống
  server/         # M8+: Node.js + TypeScript
    package.json  tsconfig.json
    src/ index.ts http/ ws/ sim/ (port của game/scripts/sim) storage/ content/ rooms/ auth/ economy/
    test/vectors/ # copy/symlink của game/tests/vectors
  .github/workflows/ ci.yml android.yml ios.yml server.yml release.yml
```
**Quy ước đặt tên:** file/thư mục `snake_case`; class `PascalCase` (`class_name SimWorld`); scene `PascalCase.tscn`; hằng `UPPER_SNAKE`; tín hiệu quá khứ (`zombie_died`); ID dữ liệu: súng `g101…g416`, zombie `z01…z24`, boss `b00…b20`, class `c01…c14`, pet `p01…p26`, map `m01…m08`, raid `r01…r03`, affix `a01…a10`, sự kiện `e01…e10`, mutator `mu01…mu12`, vật phẩm `it_*`.

**Autoload (thứ tự):**
| Tên | Vai trò |
|---|---|
| `EventBus` | Khai báo tín hiệu toàn cục, không logic |
| `Settings` | Cài đặt người dùng (âm, rung, ngôn ngữ, auto, đồ họa) |
| `LocaleManager` | Chọn vi/en |
| `SaveManager` | Đọc/ghi `user://save.json` (offline) |
| `GameState` | Hồ sơ hiển thị: Money, súng, loadout, class, pet, thùng, quest… |
| `ContentStore` | Nạp JSON `res://data`; online: tải/cache nội dung từ server |
| `AudioManager` | SFX/nhạc, 3 bus (Master, SFX, Nhạc) |
| `SceneRouter` | Chuyển màn có fade |
| `Session` / `ApiClient` | (M8) token, HTTP/WS tới server; không tin gói "thưởng" từ client |
| `MatchBridge` | Tạo/nhận `MatchConfig`, thu input theo tick, nộp log; (co-op) lockstep |

---

## 17. Dữ liệu JSON

Tất cả số trong các bảng ở mục 7–13 phải nằm trong JSON. **Lưu bản đặc tả này vào `docs/SPEC.md` và viết `tools/data/build_data.py` để parse các bảng Markdown** thành JSON (tránh gõ tay 64 súng/14 class), kèm kiểm tra: đủ số lượng (64 súng, 14 class, 24 zombie, 10 affix, 21 boss, 8 map, 3 raid, 10 sự kiện, 12 mutator, 26 pet, 8 thùng), ID duy nhất, tham chiếu hợp lệ (nguồn súng ↔ thùng, boss ↔ map).

| File | Nội dung |
|---|---|
| `weapons.json` | 64 súng (8.7) |
| `weapon_system.json` | rarity, 24 archetype, 20 perk, 9 chip, elements, reactions |
| `classes.json` | 14 class: base, passive, abilities Q/E/R/T (với `effects[]`: `{k: dmg|dot|cc|dr|shield|heal|summon|buff|util, val, dur, t, n, a}` suy từ mô tả), mastery 3 × 6 |
| `enemies.json` / `affixes.json` / `bosses.json` | zombie, affix, boss + tham số chiêu |
| `maps.json`, `maps/mXX.json` | thông số + lưới ô |
| `raids.json`, `events.json`, `mutators.json` | |
| `pets.json`, `crates.json` | pet, thùng + pity |
| `economy.json` | giá V/C/Dmg+, combo, Skip, Boost, giá +N, giá thùng, thưởng trận, Camp, XP curve |
| `quests.json`, `redeem_codes.json` | |
| `items.json` | pickup + vật phẩm tiêu hao |
| `waves.json` | công thức wave, bảng HP wave/boss (tra sẵn), trọng số zombie |

Ví dụ `crates.json`:
```json
{ "schema_version": 1,
  "pity": { "legendary": 50, "mythic": 150 },
  "crates": [ { "id": "crate_supply", "name_key": "CRATE_SUPPLY", "structure": "B", "price": { "money": 3000, "badges": 10 },
                "cells": [ ["common", 0], ["uncommon", 50], ["rare", 30], ["epic", 14], ["legendary", 5], ["mythic", 1] ] } ] }
```
- Số thập phân trong JSON (vd `fire_rate: 3.0`) đổi sang tick/fixed-point khi nạp. Sim không dùng float sau khi nạp.
- `schema_version`, `content_version` ở mọi file; `ruleset_hash` (SHA-256 của các file ảnh hưởng sim) đi kèm `MatchConfig`.

---

## 18. Lưu dữ liệu (offline) & hồ sơ online

### 18.1 Save cục bộ `user://save.json` (offline)
```json
{
  "save_version": 2,
  "profile": { "money": 1250, "badges": 3, "stars": 4, "gun_fragments": 7, "camp_xp": 540, "camp_level": 4,
               "items": { "revive_ticket": 1, "diamond_boost": 0, "pet_food": 12, "eggs": { "common": 1, "rare": 0, "mist": 0 }, "event_ticket": 0 } },
  "guns": { "g101": { "plus": 2, "perks": [], "chip": null }, "g201": { "plus": 0, "perks": ["lucky"], "chip": null } },
  "loadout": ["g101", "g201", null, null],
  "classes": { "c03": { "level": 7, "xp": 310, "points_spent": { "A": 3, "B": 2, "C": 1 }, "nodes": { "O1": 2, "D1": 1 } } },
  "selected_class": "c03",
  "pets": { "p01": { "level": 3, "stars": 1, "copies": 0 } },
  "pet_slots": ["p01", null, null],
  "eggs_incubating": [ { "type": "common", "waves_left": 22 } ],
  "crates": { "crate_supply": 2 },
  "pity": { "crate_supply": { "legendary": 12, "mythic": 12 } },
  "quests": { "date": "2026-12-09", "daily": [], "weekly": [], "achievements": {} },
  "checkin": { "day": 3, "last_claim": "2026-12-08" },
  "star_track": { "season": "2026-12", "claimed": [5] },
  "best_wave": { "m01:normal": 14, "m01:hard": 0, "m01:endless": 14 },
  "unlocked_maps": ["m01"],
  "stats": { "matches": 12, "kills": 1530, "bosses": 3 },
  "settings": { "lang": "vi", "master": 0.8, "sfx": 1.0, "music": 0.6, "shake": 0.7, "vibration": true,
                "auto_aim": true, "auto_fire": true, "joystick_floating": true, "colorblind": false, "gfx": "high" },
  "checksum": "fnv1a32-of-canonical-json"
}
```
- Ghi **nguyên tử**: ghi `save.json.tmp` → đổi tên thành `save.json`; giữ `save.bak`. Lưu sau mỗi trận, mỗi lần mua/nâng cấp/mở thùng, khi app vào nền (`NOTIFICATION_APPLICATION_PAUSED`).
- Sai checksum → thử `save.bak`; hỏng cả hai → tạo mới và báo người chơi. Có `save_version` + hàm migrate.
### 18.2 Hồ sơ online (M8+)
- Hồ sơ trên server là **nguồn sự thật**; client chỉ giữ cache hiển thị (`user://profile_cache.json`) ghi đè bởi server. Chế độ online và offline là **hai hồ sơ tách biệt** (offline không lên bảng xếp hạng/co-op).
- Mọi thay đổi (mua, nâng cấp, mở thùng, mastery, claim) là **lệnh gọi API**; server kiểm tra số dư/điều kiện, ghi **sổ cái** (`ledger`: `txn_id` idempotent, loại, số tiền, trước/sau).

---

## 19. CI/CD — GitHub Actions (APK + IPA chưa ký)

### 19.1 Nguyên tắc
- Ghim Godot **4.7.2**: tải `Godot_v4.7.2-stable_linux.x86_64.zip` (ubuntu) / `Godot_v4.7.2-stable_macos.universal.zip` (macOS) và `Godot_v4.7.2-stable_export_templates.tpz`.
- Mỗi push/PR: chạy test + kiểm tra art + build APK + build IPA chưa ký → upload artifact.
- Tag `v*`: tạo GitHub Release và đính kèm APK + IPA.
- Không commit keystore/mật khẩu. Repo public: không để secret trong file.

### 19.2 Secrets cho ký release Android (tùy chọn)
| Secret | Nội dung |
|---|---|
| `ANDROID_RELEASE_KEYSTORE_BASE64` | file `.jks`/`.keystore` mã hóa base64 |
| `ANDROID_RELEASE_KEYSTORE_PASSWORD` | mật khẩu keystore |
| `ANDROID_RELEASE_KEY_ALIAS` | alias khóa |
| `ANDROID_RELEASE_KEY_PASSWORD` | mật khẩu khóa |

Nếu thiếu secret → chỉ xuất APK **debug** (vẫn cài được để test).

### 19.3 `export_presets.cfg` (hướng dẫn)
- **Android** (tên preset `Android`): `platform="Android"`, `gradle_build/use_gradle_build=false` (xuất APK trực tiếp, không cần Gradle), kiến trúc `arm64-v8a=true` (+ `armeabi-v7a=true` tùy chọn), `package/unique_name="com.pixelbastion.game"`, `version/name`, `version/code` tăng mỗi release, `screen/immersive_mode=true`, hướng `landscape`. Quyền: chỉ `INTERNET` (từ M8). Keystore để trống trong file; CI truyền qua biến môi trường `GODOT_ANDROID_KEYSTORE_DEBUG_PATH/USER/PASSWORD` và `GODOT_ANDROID_KEYSTORE_RELEASE_PATH/USER/PASSWORD`.
- **iOS** (tên preset `iOS`): `platform="iOS"`, `application/bundle_identifier="com.pixelbastion.game"`, `application/app_store_team_id=""` (để trống), kiến trúc arm64, hướng landscape. Xuất ra **Xcode project**.
- **Windows/Linux** (tùy chọn): preset `Windows Desktop`, `Linux`.

### 19.4 `.github/workflows/ci.yml` — test + kiểm tra
```yaml
name: ci
on:
  push:
    branches: [main]
  pull_request:

env:
  GODOT_VERSION: "4.7.2"

jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Install Godot
        run: |
          curl -fsSL -o godot.zip "https://github.com/godotengine/godot/releases/download/${GODOT_VERSION}-stable/Godot_v${GODOT_VERSION}-stable_linux.x86_64.zip"
          unzip -q godot.zip
          sudo mv "Godot_v${GODOT_VERSION}-stable_linux.x86_64" /usr/local/bin/godot
          godot --version
      - name: Import project
        run: godot --headless --path game --import || true
      - name: GDScript tests
        run: godot --headless --path game --script res://tests/test_runner.gd
      - name: Art validation (palette, sizes, alpha)
        run: |
          pip install pillow
          python tools/art/validate.py game/assets
      - name: Data build check (tables to JSON)
        run: python tools/data/build_data.py --check
```
- `test_runner.gd` kế thừa `SceneTree`, chạy các test, `quit(1)` nếu có lỗi.

### 19.5 `.github/workflows/android.yml` — APK
```yaml
name: android
on:
  push:
    branches: [main]
    tags: ["v*"]
  pull_request:
  workflow_dispatch:

env:
  GODOT_VERSION: "4.7.2"
  EXPORT_NAME: "PixelBastion"

jobs:
  apk:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up JDK 17
        uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: "17"

      - name: Install Godot + export templates
        run: |
          BASE="https://github.com/godotengine/godot/releases/download/${GODOT_VERSION}-stable"
          curl -fsSL -o godot.zip "$BASE/Godot_v${GODOT_VERSION}-stable_linux.x86_64.zip"
          unzip -q godot.zip && sudo mv "Godot_v${GODOT_VERSION}-stable_linux.x86_64" /usr/local/bin/godot
          curl -fsSL -o templates.tpz "$BASE/Godot_v${GODOT_VERSION}-stable_export_templates.tpz"
          mkdir -p "$HOME/.local/share/godot/export_templates/${GODOT_VERSION}.stable"
          unzip -q templates.tpz
          mv templates/* "$HOME/.local/share/godot/export_templates/${GODOT_VERSION}.stable/"
          godot --version

      - name: Create debug keystore
        run: |
          keytool -genkeypair -v -keystore "$HOME/debug.keystore" -storepass android -alias androiddebugkey \
            -keypass android -keyalg RSA -keysize 2048 -validity 10000 \
            -dname "CN=Android Debug,O=Android,C=US"
          echo "GODOT_ANDROID_KEYSTORE_DEBUG_PATH=$HOME/debug.keystore" >> "$GITHUB_ENV"
          echo "GODOT_ANDROID_KEYSTORE_DEBUG_USER=androiddebugkey" >> "$GITHUB_ENV"
          echo "GODOT_ANDROID_KEYSTORE_DEBUG_PASSWORD=android" >> "$GITHUB_ENV"

      - name: Prepare release keystore (optional)
        env:
          KS_B64: ${{ secrets.ANDROID_RELEASE_KEYSTORE_BASE64 }}
          KS_PASS: ${{ secrets.ANDROID_RELEASE_KEYSTORE_PASSWORD }}
          KS_ALIAS: ${{ secrets.ANDROID_RELEASE_KEY_ALIAS }}
          KS_KEY_PASS: ${{ secrets.ANDROID_RELEASE_KEY_PASSWORD }}
        run: |
          if [ -n "$KS_B64" ]; then
            echo "$KS_B64" | base64 -d > "$HOME/release.keystore"
            echo "GODOT_ANDROID_KEYSTORE_RELEASE_PATH=$HOME/release.keystore" >> "$GITHUB_ENV"
            echo "GODOT_ANDROID_KEYSTORE_RELEASE_USER=$KS_ALIAS" >> "$GITHUB_ENV"
            echo "GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD=$KS_PASS" >> "$GITHUB_ENV"
            echo "HAS_RELEASE=1" >> "$GITHUB_ENV"
          else
            echo "HAS_RELEASE=0" >> "$GITHUB_ENV"
          fi

      - name: Import project
        run: godot --headless --path game --import || true

      - name: Export APK (debug)
        run: |
          mkdir -p build
          godot --headless --path game --export-debug "Android" "../build/${EXPORT_NAME}-debug.apk"
          ls -la build

      - name: Export APK (release, if keystore secret exists)
        if: env.HAS_RELEASE == '1'
        run: godot --headless --path game --export-release "Android" "../build/${EXPORT_NAME}-release.apk"

      - name: Upload APK artifact
        uses: actions/upload-artifact@v4
        with:
          name: android-apk
          path: build/*.apk
          if-no-files-found: error

      - name: Attach to GitHub Release (tags)
        if: startsWith(github.ref, 'refs/tags/v')
        uses: softprops/action-gh-release@v2
        with:
          files: build/*.apk
```

### 19.6 `.github/workflows/ios.yml` — IPA chưa ký
```yaml
name: ios
on:
  push:
    branches: [main]
    tags: ["v*"]
  pull_request:
  workflow_dispatch:

env:
  GODOT_VERSION: "4.7.2"
  EXPORT_NAME: "PixelBastion"

jobs:
  ipa:
    runs-on: macos-latest
    steps:
      - uses: actions/checkout@v4

      - name: Install Godot + export templates
        run: |
          BASE="https://github.com/godotengine/godot/releases/download/${GODOT_VERSION}-stable"
          curl -fsSL -o godot.zip "$BASE/Godot_v${GODOT_VERSION}-stable_macos.universal.zip"
          unzip -q godot.zip
          sudo mv Godot.app /Applications/Godot.app
          sudo ln -sf /Applications/Godot.app/Contents/MacOS/Godot /usr/local/bin/godot
          curl -fsSL -o templates.tpz "$BASE/Godot_v${GODOT_VERSION}-stable_export_templates.tpz"
          mkdir -p "$HOME/Library/Application Support/Godot/export_templates/${GODOT_VERSION}.stable"
          unzip -q templates.tpz
          mv templates/* "$HOME/Library/Application Support/Godot/export_templates/${GODOT_VERSION}.stable/"
          godot --version
          xcodebuild -version

      - name: Import project
        run: godot --headless --path game --import || true

      - name: Export Xcode project
        run: |
          mkdir -p build/ios
          godot --headless --path game --export-release "iOS" "../build/ios/${EXPORT_NAME}.ipa"
          ls -la build/ios

      - name: Build unsigned .app with xcodebuild
        run: |
          cd build/ios
          PROJ=$(ls -d *.xcodeproj | head -n1)
          SCHEME="${PROJ%.xcodeproj}"
          xcodebuild -project "$PROJ" -scheme "$SCHEME" -configuration Release \
            -sdk iphoneos -destination "generic/platform=iOS" \
            -derivedDataPath ./dd \
            CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY="" \
            CODE_SIGN_ENTITLEMENTS="" DEVELOPMENT_TEAM="" \
            build
          APP=$(find ./dd/Build/Products -name "*.app" -type d | head -n1)
          test -n "$APP"
          mkdir -p Payload
          cp -R "$APP" Payload/
          zip -qry "${EXPORT_NAME}-unsigned.ipa" Payload
          ls -la

      - name: Upload IPA artifact
        uses: actions/upload-artifact@v4
        with:
          name: ios-ipa-unsigned
          path: build/ios/*-unsigned.ipa
          if-no-files-found: error

      - name: Attach to GitHub Release (tags)
        if: startsWith(github.ref, 'refs/tags/v')
        uses: softprops/action-gh-release@v2
        with:
          files: build/ios/*-unsigned.ipa
```
- Godot khi xuất iOS tạo Xcode project cạnh đường dẫn xuất; bước trên tự tìm `*.xcodeproj`. Nếu Godot đã tạo sẵn `.ipa`, xóa/bỏ qua, chỉ dùng bản unsigned từ xcodebuild.
- IPA chưa ký: người dùng tự ký bằng Sideloadly/AltStore hoặc tài khoản Apple Developer. Ghi cách cài trong `README.md`.

### 19.7 Server CI (M8+): `.github/workflows/server.yml`
```yaml
name: server
on:
  push:
    branches: [main]
    paths: ["server/**", "game/tests/vectors/**"]
  pull_request:
    paths: ["server/**", "game/tests/vectors/**"]
jobs:
  build:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: server
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: npm
          cache-dependency-path: server/package-lock.json
      - run: npm ci
      - run: npm run build
      - run: npm test   # gồm chạy test vectors dùng chung với GDScript
```

---

## 20. Server online (Node.js + TypeScript) — xác thực bằng replay

### 20.1 Môi trường hosting
- Gói **hosting Node.js dùng chung**, có thể chuyển sang **Python**. Giới hạn: **200% CPU (2 nhân), 2 GB RAM**. **Không chạy được binary Rust**, không có quyền root.
- Chọn: **Node.js 20 LTS + TypeScript**, Fastify (REST) + `ws` (WebSocket).
- Thay thế: **Python 3.11 + FastAPI + uvicorn** (cùng API, cùng thiết kế replay; sim port sang Python với số nguyên Python — chậm hơn, dùng khi host chỉ có Python).

### 20.2 Nguyên tắc chống gian lận: server-authoritative bằng replay
1. Client xin bắt đầu trận: `POST /api/v1/match/start {mode, difficulty, loadout}` → server kiểm tra loadout hợp lệ theo hồ sơ **trên server**, tạo `match_id`, `seed`, trả `{match_id, seed, content_version, sim_version}`.
2. Client chơi **cục bộ** bằng sim tất định (không trễ mạng), ghi lại **input từng tick** (6 byte/tick).
3. Client gửi input theo lô: mỗi **5 giây** hoặc **mỗi khi hết wave**, qua WebSocket (nhị phân) hoặc `POST /api/v1/match/{id}/inputs` (base64), kèm `from_tick`, `to_tick`, `client_hash` (hash trạng thái ở `to_tick`).
4. Server **chạy lại** sim bằng bản **port TypeScript** với `seed` + input nhận được → tính kết quả (wave, kill, boss, Money, XP) và `server_hash`.
5. `client_hash ≠ server_hash` → đánh dấu gian lận, **kết quả bị hủy**. Kết quả client tự báo **luôn bị bỏ qua**.
6. Kết thúc: `POST /api/v1/match/{id}/finish` → server trả `MatchResult` chính thức; cập nhật hồ sơ/bảng xếp hạng.
- Tốc độ: server có thể replay nhanh hơn thời gian thực (không cần thời gian thực). Giới hạn: tổng tick ≤ thời gian thực của trận × 30 × 1.05 (chống gửi nhanh bất thường) và trận tối đa 60 phút.

### 20.3 Port sim sang TypeScript — quy tắc giữ giống hệt
- Chỉ dùng **số nguyên**. Trong JS, số nguyên an toàn tới 2^53; phép nhân Q16.16 của hai giá trị lớn có thể vượt → dùng **`BigInt`** cho phép nhân/chia fixed-point, hoặc dùng `Math.imul` cho 32-bit khi chứng minh đủ.
- Phép chia làm tròn **về 0** hoặc **xuống** phải giống GDScript (GDScript chia số nguyên làm tròn về 0). Ghi rõ trong code chung một hàm `fx_div`.
- Dịch bit: JS dịch bit trên 32-bit có dấu → dùng cho xorshift32 với `>>> 0`.
- Bảng sin/cos **sinh từ cùng một script** và lưu thành file JSON dùng chung cho cả hai.
- Cùng thứ tự duyệt entity (theo id), cùng cách làm tròn, cùng RNG.
- **Test vectors dùng chung**: `game/tests/vectors/*.json`, mỗi file:
```json
{
  "name": "wave1_autoaim",
  "sim_version": 1,
  "seed": 123456789,
  "content_version": 1,
  "inputs_hex": "000000000003…",
  "checkpoints": [ { "tick": 30, "hash": "a1b2c3d4" }, { "tick": 900, "hash": "0f0f0f0f" } ]
}
```
  CI chạy vectors bằng **GDScript** (job `ci`) và **TypeScript** (job `server`); cả hai phải khớp `hash`. Thêm vector cho: di chuyển sát tường, shotgun nhiều viên, nguyên tố/phản ứng, boss, BUY, dash, đổi auto/tay.

- **Phạm vi port:** toàn bộ sim ở mục 6–11 (wave, AI zombie, boss, súng/nguyên tố, class/kỹ năng, vật đặt, kinh tế trận) phải có bản TypeScript giống hệt. Port **từng module** (fixed → rng → trig → input → world → weapon → zombie AI → boss → class), mỗi module có **vector riêng** trước khi sang module kế; nếu một module lệch, sửa ngay rồi mới đi tiếp.

### 20.4 API (REST + WS) — bản đầy đủ
Tiền tố `/api/v1`. Mọi endpoint (trừ `health`, `auth/*`, `content/*`) cần header `Authorization: Bearer <token>`. Mọi lệnh thay đổi hồ sơ có `txn_id` (UUID) để idempotent. Giới hạn tốc độ: 30 request/10 s/token (HTTP), 90 gói/s/kết nối (WS).
| Endpoint | Mô tả |
|---|---|
| `GET /health` | `{ok, version, sim_version, protocol}` |
| `POST /auth/guest` | tạo tài khoản khách → `{player_id, token}`; token ngẫu nhiên 32 byte, lưu hash SHA-256 |
| `POST /auth/register`, `POST /auth/login`, `POST /auth/recover` | tài khoản mật khẩu (scrypt) + mã khôi phục; liên kết từ khách |
| `GET /profile` | toàn bộ hồ sơ (tiền, súng, class, pet, thùng, quest, kỷ lục) |
| `POST /shop/buy` | mua súng/class/chip/thùng/vật phẩm (server kiểm giá/số dư) |
| `POST /gun/upgrade`, `/gun/perk/reroll`, `/gun/chip` | nâng +N, đổi perk, gắn chip |
| `POST /class/select`, `/class/mastery` | chọn class, đặt/đặt lại điểm mastery |
| `POST /pet/equip`, `/pet/feed`, `/egg/incubate`, `/egg/hatch` | pet, trứng |
| `POST /crate/open` | `{crate_id, count}` → server quay (CSPRNG) + pity + sổ cái → kết quả |
| `POST /quest/claim`, `/checkin/claim`, `/starTrack/claim`, `/code/redeem` | nhận thưởng |
| `POST /match/start` | solo/practice/daily: tạo trận → `{match_id, seed, config}` |
| `POST /match/{id}/inputs` | gửi lô input (base64) kèm `from_tick`, `to_tick`, `client_hash` |
| `POST /match/{id}/finish` | kết thúc → `MatchResult` chính thức |
| `GET /leaderboard?board=wave|kill|group|daily|bossrush&map=&difficulty=` | top 100 + hạng của mình |
| `GET /events/active` | sự kiện đang chạy |
| `POST /rooms/create`, `/rooms/join`, `/rooms/quick` | tạo/vào phòng co-op (mục 21) |
| `WS /ws/room/{room_id}` | kênh lockstep co-op (mục 21) |
| `GET /content/config`, `/content/manifest`, `/content/{file}` | cập nhật nội dung (20.6) |
Mã lỗi chuẩn: `400 bad_request`, `401 unauthorized`, `403 feature_disabled`, `409 conflict`, `422 invalid_state`, `429 rate_limited`.

### 20.5 Lưu trữ (bảng)
`players(id, token_hash, name, created_at)` · `credentials(player_id, login, pass_hash, recovery_hash)` · `profiles(player_id, version, data_json, updated_at)` · `ledger(txn_id, player_id, kind, delta_json, before_json, after_json, at)` · `matches(id, player_id|room_id, seed, mode, map_id, difficulty, content_version, ruleset_hash, sim_version, status, started_at, finished_at, result_json, inputs_blob)` · `rooms(id, code, state, host, map_id, difficulty, created_at)` · `room_players(room_id, player_id, class_id, slot)` · `leaderboard(board, key, player_id|group_id, score, achieved_at)` · `codes(code, reward_json, max_uses)` · `code_uses(code, player_id)` · `events(id, start_at, end_at, config_json)` · `audit(at, player_id, kind, detail)`.
- Ưu tiên **SQLite** (`better-sqlite3`, chế độ WAL) nếu host cho ghi file bền; nếu không build được native → **`sql.js`** (WASM) lưu file định kỳ, hoặc **JSON file** ghi nguyên tử; nếu hosting cung cấp **MySQL** → dùng MySQL (cùng schema). Dọn `inputs_blob` của trận đã xác minh sau 7 ngày.

### 20.6 Cập nhật nội dung từ server
- `content/manifest`: `{content_version, files:[{name, sha256, size, url}], min_app}`.
- Client lúc boot: lấy manifest → so với cache `user://content/` → tải file đổi → kiểm SHA-256 → dùng. Lỗi mạng/sai hash → dùng cache cũ hoặc dữ liệu đóng trong app (`res://data`).
- Bản đầu chỉ cập nhật dữ liệu JSON; gói asset PCK tải từ server là mở rộng (M11).

### 20.7 Triển khai trên hosting Node.js dùng chung (không root)
1. Panel hosting: tạo app Node.js, chọn **Node 20**, thư mục app (vd `~/pixel-bastion-server`), file khởi động `dist/index.js`.
2. Đưa code lên: `git clone` qua SSH của hosting, hoặc upload zip qua File Manager, hoặc CI build `dist/` rồi upload.
3. Cài & build: `npm ci --omit=dev` nếu `dist/` đã build sẵn trong CI (khuyến nghị, tránh build trên host yếu); nếu không: `npm ci && npm run build`.
4. `package.json`:
```json
{
  "name": "pixel-bastion-server",
  "engines": { "node": ">=20" },
  "scripts": {
    "build": "tsc -p tsconfig.json",
    "start": "node dist/index.js",
    "test": "vitest run"
  }
}
```
5. Biến môi trường (đặt trong panel, không commit): `PORT` (host cấp; code đọc `process.env.PORT`, mặc định 3000 khi chạy local), `HOST=0.0.0.0`, `DATA_DIR` (thư mục ghi được cho SQLite/JSON), `TOKEN_SECRET`, `CONTENT_DIR`, `NODE_ENV=production`, `LOG_LEVEL=info`.
6. Code lắng nghe: `app.listen({ port: Number(process.env.PORT) || 3000, host: process.env.HOST || "0.0.0.0" })`.
7. Không mở cổng tùy ý, không cài gói hệ thống, không systemd; dùng trình quản lý tiến trình của hosting (Passenger/PM2 của panel) để tự khởi động lại.
8. WebSocket: kiểm tra host/proxy có hỗ trợ nâng cấp WS; nếu không, dùng REST gửi lô input (đã có endpoint).
9. Kiểm tra: `curl https://<domain>/api/v1/health`.

### 20.8 Chống gian lận (các lớp)
| Mã | Mối đe dọa | Biện pháp |
|---|---|---|
| T1 | Báo kết quả giả | Kết quả **chỉ** do server tính từ replay; kết quả client bị bỏ qua |
| T2 | Sửa input/macro bất khả thi | Input hợp lệ theo sim (không thể bắn nhanh hơn tốc súng, kỹ năng bị khóa bởi hồi chiêu trong sim) |
| T3 | Sửa tiền/DPS ở client | Loadout/class/mastery/pet lấy từ hồ sơ server khi `match/start`, client không tự khai |
| T4 | Replay lại/đổi seed | `seed` do server cấp, gắn `match_id` dùng một lần, hạn 2 giờ |
| T5 | Gửi nhanh/chậm bất thường | Tổng tick ≤ thời gian thật × 30 × 1.05; trận tối đa 60 phút; mỗi trận 1 phiên |
| T6 | Desync cố ý | So hash; sai → hủy kết quả + cờ nghi vấn; 3 lần → khóa BXH |
| T7 | Spam API | Rate limit, kích thước body ≤ 256 KB |
| T8 | Lộ token | Token băm trong DB, xoay vòng khi đăng nhập lại; HTTPS bắt buộc |
| T9 | Nhận thưởng kép | `txn_id` idempotent + transaction DB |
| T10 | Tiền thật/IAP | Hook Premium tắt (13.1); cờ `premium_enabled=false` trong cấu hình server |

### 20.9 Ngân sách tài nguyên server (dưới 2 GB RAM, 2 nhân)
| Hạng mục | Ngân sách |
|---|---|
| Tiến trình Node (nền) + framework | ~120 MB |
| SQLite/cache | ≤ 96 MB |
| Replay solo đang chạy | ≤ 20 MB/trận; **tối đa 4 replay đồng thời** (hàng đợi) → ≤ 80 MB |
| Phòng co-op đang chạy (shadow sim) | ≤ 25 MB/phòng; **tối đa 24 phòng** (≤ 96 người) → ≤ 600 MB |
| WS kết nối | ~60 KB/kết nối × 400 = ~24 MB |
| **Tổng mục tiêu** | **≤ 1.0 GB**, đặt `--max-old-space-size=1280`; còn dư để host/OS |
| CPU | Shadow sim 1 phòng ≈ 1.5–3% của 1 nhân; replay solo 20 phút (36,000 tick) mục tiêu ≤ 4 s CPU; dùng tối đa **2 `worker_threads`** cho sim (không chẹn event loop); ngoài ra xử lý I/O trên luồng chính |
- Chặn khi quá tải: từ chối tạo phòng mới (`503 busy`) khi CPU trung bình 1 phút > 85% hoặc RSS > 1.2 GB; hàng đợi replay tối đa 50 trận.
- Theo dõi: `GET /health` trả `rss_mb`, `rooms`, `queue`, `cpu_pct`; log mỗi phút.

---

## 21. Co-op 2–4 người & Raid (server Node.js, lockstep)

### 21.1 Mô hình
- **Lockstep xác định:** mọi client chạy **cùng một sim tất định** với cùng `MatchConfig` và cùng chuỗi input của tất cả người chơi. Server chỉ **thu input, gom thành khung (frame), phát lại cho mọi người**, đồng thời chạy **shadow sim** (TypeScript) để xác minh và tính kết quả. Không có "client authority".
- Số người: 2–4 (Raid cố định 4). Mỗi người có class, loadout, pet, buff riêng (từ hồ sơ server lúc `START`).
- **Co-op scaling:** số zombie × `(1 + 0.5·(n−1))`; HP boss `×(1 + 0.6·(n−1))`; trần đồng thời 140; Diamond rơi là pickup chung (ai nhặt người đó nhận), BUY riêng từng người; Money/XP sau trận **từng người** theo wave chung (không chia).
- **Không có friendly fire** (đạn/nổ/hiệu ứng của người chơi không gây hại đồng đội); AIR STRIKE vẫn gây sát thương cả hai phe (7.3).

### 21.2 Phòng (room)
- Trạng thái: `LOBBY → READY → COUNTDOWN(3s) → RUNNING → ENDED`.
- **Tạo phòng** (`/rooms/create`): host chọn chế độ (co-op/raid), map, độ khó; server cấp **mã 6 ký tự** (A–Z, 2–9, bỏ 0/O/1/I) và `room_id`. **Vào phòng** bằng mã. **Ghép nhanh** (`/rooms/quick`): hàng đợi theo (map, độ khó, chế độ); đủ 4 người hoặc sau 20 s có ≥ 2 người thì bắt đầu.
- Mỗi người chọn class/loadout (từ hồ sơ), bấm **READY**; host bấm **BẮT ĐẦU** khi mọi người sẵn sàng (hoặc tự bắt đầu sau 30 s kể từ lúc đủ người sẵn sàng).
- Khi bắt đầu, server gửi `START` cho tất cả: `match_id, seed, map, difficulty, mode, players[{index, player_id, name, class_id, class_level, mastery_buffs, pet_buffs, loadout[4]{weapon_id, plus, perks, chip}}], mutators, content_version, ruleset_hash, sim_version, input_delay`.
- Không có ai vào giữa trận (join in progress) ở phiên bản đầu; người rớt mạng có thể vào lại (21.5).

### 21.3 Giao thức WebSocket (nhị phân, little-endian)
| Mã | Hướng | Nội dung |
|---|---|---|
| 0x01 `HELLO` | C→S | `token`, `room_id`, `protocol`, `sim_version` |
| 0x02 `ROOM_STATE` | S→C | danh sách người chơi, ready, host |
| 0x03 `READY` | C→S | `ready: bool`, `class_id` |
| 0x04 `START` | S→C | như trên (JSON nén) |
| 0x10 `INPUT` | C→S | `from_tick: u32`, `n: u8 (1–4)`, `n × 6 byte input` (tick ≥ tick hiện tại + 1; client gửi trước `input_delay` tick) |
| 0x11 `FRAME` | S→C | `from_tick: u32`, `n: u8 (2)`, `n × P × 6 byte` (P = số người, thứ tự theo `index`), cờ `filled` bitmask cho input điền thay |
| 0x12 `HASH` | C→S | `tick: u32`, `hash: u32` (mỗi 30 tick) |
| 0x13 `DESYNC` | S→C | `tick`, `reason`; kèm quyết định (kick/hủy) |
| 0x14 `PING/PONG` | hai chiều | RTT để chỉnh `input_delay` |
| 0x15 `EMOTE` | hai chiều | 0–7, không ảnh hưởng sim |
| 0x20 `END` | S→C | `MatchResult` JSON (mỗi người) |
| 0x21 `RESYNC` | S→C | phát lại FRAME từ `from_tick` (reconnect) |

### 21.4 Đồng bộ tick
- `input_delay` mặc định **6 tick (200 ms)**, tự chỉnh 4–10 theo RTT (RTT p95 + 50 ms, làm tròn lên bội 2 tick); đổi chỉ qua `FRAME` có cờ `delay_change` ở tick xác định để mọi người đổi cùng lúc.
- Client ở tick `t` gửi input cho tick `t + input_delay`. Client **chỉ bước sim tới tick `t`** khi đã nhận FRAME chứa mọi input của tick `t`; thiếu thì **dừng** (hiển thị biểu tượng đồng bộ), tối đa chờ 2 s rồi coi là mất kết nối.
- Server gom input theo tick: tick `T` tới hạn lúc `start_time + T × 33.33 ms + 60 ms` (chịu trễ). Người nào thiếu input tick `T` → server **điền** bằng input trước đó (giữ hướng di chuyển, xóa các nút lệnh một lần, giữ cờ auto) và đánh dấu `filled`; input thật đến muộn **bị bỏ**. FRAME được phát **mỗi 2 tick (15 Hz)**.
- **Chuỗi FRAME phát đi là nhật ký chuẩn (canonical input log)**: shadow sim và mọi client dùng đúng chuỗi này → kết quả trùng khớp.
- Tick của sim vẫn cố định 30 Hz; hiển thị nội suy.
- Băng thông: FRAME 4 người = 8 + 2×4×6 = 56 byte × 15/s ≈ 0.8 KB/s mỗi client xuống; INPUT lên ≈ 0.2 KB/s.

### 21.5 Mất kết nối & vào lại
- Mất < 60 s: client giữ sim; khi nối lại gửi `HELLO` với `last_tick`; server phát `RESYNC` các FRAME thiếu; client chạy bù nhanh (headless step, tối đa 600 tick/giây).
- Trong lúc mất kết nối, input của người đó được **điền** như 21.4; sau 10 s nhân vật của họ đứng yên và được coi là "gục" (có thể được cứu).
- Mất > 60 s hoặc app bị đóng: người đó bị loại khỏi trận (kết quả tính tới wave đã đạt, thưởng ÷2); trận tiếp tục với những người còn lại.

### 21.6 Xác minh & kết quả
- Server chạy **shadow sim** (TypeScript, `worker_threads`, tối đa 2 worker xử lý nhiều phòng luân phiên) bằng cùng `MatchConfig` + chuỗi FRAME; so `hash` mỗi 30 tick với `HASH` của từng client:
  - Client lệch shadow → gửi `DESYNC`, loại client đó (thành khán giả), đánh dấu nghi vấn;
  - Tất cả client cùng lệch shadow → lỗi port: ghi log `sim_mismatch`, **hủy phần thưởng** của trận và báo lỗi (để dev sửa).
- Kết thúc: shadow sim tính `MatchResult` từng người → cộng thưởng vào hồ sơ (sổ cái) → gửi `END`. Kết quả client tự báo bị bỏ qua.
- **Test vectors co-op:** thêm vector với 2–4 người (inputs xen kẽ + `filled`), kiểm hash GDScript và TS giống nhau.

### 21.7 Chết, cứu, khán giả (co-op)
- Hết máu → **gục** (đứng bò, 20 s Last Stand cá nhân): đồng đội đứng ≤ 1.5 ô giữ nút Cứu 3 s → hồi 40% HP; Quân Y hồi sinh nhanh bằng R/E theo mô tả class; **Vé hồi sinh** tự cứu (đầy máu + 5 s bất tử).
- Hết 20 s mà chưa được cứu → **khán giả** (xem camera đồng đội); **hồi đầy máu ở đầu wave kế** nếu còn đồng đội sống.
- Cả đội gục → `WIPED OUT` (Last Stand toàn đội 20 s để dùng vé hồi sinh).

### 21.8 Raid (4 người)
- Mở: Camp Lv20 + wave 30 Normal. Raid dùng lockstep như co-op nhưng **map riêng** và **kịch bản pha** (dữ liệu `raids.json`: danh sách pha, điều kiện chuyển pha, boss, cơ chế, thời gian giới hạn 12 phút).
- 3 pha mỗi raid (bảng 11.3); HP boss công thức 7.3 với `n = 4`; hết 12 phút = thất bại.
- Thưởng theo 11.3; mỗi người nhận riêng; hạ lần đầu: thêm 1 Thùng Đồng Hồ.

### 21.9 World boss sự kiện (Trăng Máu)
- Mỗi **phòng 4 người** đánh một bản **Cự Nhân Trăng Máu (b19)**; sát thương đã **xác minh** của mọi phòng được cộng vào một **thanh máu toàn server** hiển thị trên sảnh. Khi cạn: mọi người tham gia nhận thưởng sự kiện (Quạ Máu, thùng sự kiện). Mỗi người tối đa 3 lần tham gia mỗi ngày sự kiện.

### 21.10 Đảm bảo ngân sách khi nhiều phòng
- Phòng không có input trong 30 s → đóng. Shadow sim chạy **thời gian thực theo FRAME** (không nhanh hơn), tick sim ≤ 4 ms trung bình/tick/phòng (đo trong CI bằng benchmark vector dài 2 phút).
- Số phòng tối đa 24; khi vượt trả `503 busy`; ghép nhanh xếp hàng.

---

## 22. Hiệu năng (Android cấu hình thấp)

| Chỉ số | Mục tiêu |
|---|---|
| FPS | 60 FPS máy tầm trung; ≥ 30 FPS máy thấp (2–3 GB RAM, GPU yếu) |
| Zombie cùng lúc | 100 solo / 140 co-op |
| Đạn cùng lúc | 300 |
| Vật đặt/triệu hồi | ≤ 200 (≤ 12 mỗi người) |
| Draw calls | ≤ 150 |
| Bộ nhớ | ≤ 450 MB |
| Kích thước APK | ≤ 120 MB (art nén PNG, âm thanh ogg 64 kbps) |
| Thời gian khởi động | ≤ 4 s |
| Sim tick (CPU di động) | ≤ 6 ms/tick trung bình ở 100 zombie (GDScript; tối ưu bằng mảng packed, tránh cấp phát) |
Kỹ thuật: object pool cho zombie/đạn/pickup/số sát thương/particles; atlas texture; flow field chung thay A* riêng từng con; spatial hash lưới ô cho va chạm/ngắm; cập nhật AI zombie xa theo chu kỳ (mỗi 3 tick); `MultiMeshInstance2D` cho đạn nếu cần; mức đồ họa thấp tắt bóng/particle phụ; shader đơn giản (flash, outline elite).
Nếu GDScript không đạt ngân sách sim: tối ưu cấu trúc dữ liệu (struct-of-arrays bằng `PackedInt32Array`), chạy sim ở luồng riêng (`Thread`) và vẽ nội suy; **không** chuyển sang Rust/C++.

---

## 23. Milestones & tiêu chí nghiệm thu

Thứ tự: **lõi offline (M0–M5) → làm đầy nội dung (M6–M7) → online/co-op (M8–M10) → hoàn thiện (M11)**. Không nhảy cóc; CI xanh mới sang milestone kế.

### M0 — Repo + CI xanh, xuất APK + IPA từ scene rỗng
- Repo, cấu trúc thư mục (mục 16), `.gitignore`, `README.md`, `ASSETS.md`.
- Project Godot 4.7.2, renderer Compatibility, viewport 640×360, stretch `viewport`, hướng landscape, font VT323 + Fairfax nhập sẵn.
- `Boot.tscn` hiện "PIXEL BASTION" + phiên bản; `tools/art/palette.py` + `validate.py`; `tools/data/build_data.py` khung.
- Workflow `ci.yml`, `android.yml`, `ios.yml` (mục 19).
- **Nghiệm thu:** 3 workflow xanh; artifact có `PixelBastion-debug.apk` và `PixelBastion-unsigned.ipa`; APK cài/mở được; tag `v0.0.1` tạo Release có 2 file.

### M1 — Lõi chiến đấu: di chuyển, bắn, 1 zombie
- Sim: fixed-point, RNG, tick 30 Hz, input frame (6.3), hash, lưới ô + va chạm tường, flow field.
- Người chơi (class tạm "Xạ Thủ"), joystick/WASD, auto-aim/auto-fire + kéo ngắm tay (quy ước góc mục 5), pistol g101, đạn, zombie z01, người chơi chết.
- Art: hero (3 hướng, idle/đi/chết), z01, pistol 32 góc + anchors, tile sàn/tường 1 map, chớp nòng, flash.
- **Nghiệm thu:** test unit fixed/RNG/trig/aim/flow pass; **test vector đầu tiên** sinh ra; 3 phút chơi trên APK không crash; súng xoay đúng 32 góc, không úp ngược bên trái; thân 4 hướng không nhấp nháy.

### M2 — Wave, 24 loại zombie, elite, boss đầu tiên
- Wave director (7.3), nghỉ/Skip, Diamond + combo, 24 zombie với 14 AI (10.2), elite 10 affix, Khổng Lồ Nhỏ, boss b00 + b01 (3 chiêu, AIR STRIKE), Tutorial 4 wave.
- Art: 24 zombie (builder), boss b00/b01, VFX, pickup.
- **Nghiệm thu:** bot chơi tới wave 30 không crash; số zombie đúng công thức (test); ≥ 30 FPS máy thấp ở 100 zombie; mỗi AI có test hành vi; boss HP đúng bảng (w10 = 2,450; w30 = 5,600).

### M3 — Súng, nguyên tố, vật phẩm, BUY
- 64 súng + 24 archetype + 20 perk + 9 chip + +N; 4 nguyên tố + 4 phản ứng; 8 pickup; bảng BUY (V/C/Dmg+); đổi súng; đạn lob/cone/chain/laser/windup…
- Art: 64 súng × 32 góc (builder), VFX nguyên tố.
- **Nghiệm thu:** test từng archetype và nguyên tố/phản ứng đúng số liệu; BUY trừ đúng Diamond; DPS đo bằng bot trong ±10% bảng `DPS 1 mục tiêu`; dữ liệu súng đọc từ JSON sinh bởi `build_data.py`.

### M4 — 14 class: passive, Q/E/R/T, mastery, vật đặt/triệu hồi
- 14 class với kỹ năng (cài các `effects` theo mô tả: dmg/dot/cc/dr/shield/heal/summon/buff/util), Ult nạp năng lượng, vật đặt (tháp, rào, mìn, bẫy, trạm, robot, hồn) có HP và AI, mastery áp vào chỉ số, XP class.
- Art: 14 thân class, icon 56 kỹ năng, vật đặt.
- **Nghiệm thu:** mỗi kỹ năng có test sim (hiệu ứng + hồi chiêu); bot đo tỉ lệ sống: các class cùng vai trò lệch ≤ 15%, giữa các vai trò ≤ 25%; không vượt trần cứng 9.1.

### M5 — Meta offline: Sảnh, UI, shop, thùng, pet, nhiệm vụ, save, âm thanh
- Sảnh đi bộ + mọi quầy; mọi màn hình ở 14.2 (trừ Tài khoản/Co-op/Raid); thưởng sau trận (13.2), Camp, class XP, thùng (8 loại + pity), pet 26 + trứng, nhiệm vụ, điểm danh, mã, track sao; save (18.1); VI/EN hoàn chỉnh; âm thanh SFX + nhạc; hit-stop/shake/particles.
- **Nghiệm thu:** đi trọn vòng Boot → Sảnh → Cổng Chơi → trận → Kết quả → Sảnh; mở 100 thùng giả lập: tỉ lệ thực tế khớp bảng ±3% và pity đúng; save: tắt/mở giữ nguyên, xóa file chính → phục hồi từ `.bak`; đổi ngôn ngữ đổi toàn bộ chữ + dấu tiếng Việt đúng; mọi nút ≥ 48 px logic.

### M6 — Làm đầy nội dung: 8 map, 21 boss, chế độ, sự kiện, mutator
- 8 map với cơ chế/hiểm họa riêng (11.1), 21 boss với chiêu (10.4), độ khó Hard/Blood Moon/Endless, Daily Challenge (seed ngày), Boss Rush, 12 mutator, 10 sự kiện (lịch giả lập), Bãi Bắn Thử, Dùng thử class.
- Art: 8 tileset + props, 21 boss, hiểm họa map.
- **Nghiệm thu:** mỗi map chơi được tới wave 20 bằng bot; mỗi boss hạ được bằng bot ở wave tương ứng (±), không kẹt/không crash; mỗi mutator/sự kiện áp đúng hiệu ứng (test).

### M7 — Raid (offline thử nghiệm) & hoàn thiện cân bằng
- 3 raid với kịch bản pha chạy được ở chế độ 1 người + bot đồng đội giả (để test), thưởng Mythic.
- Vòng cân bằng bằng bot cho 14 class × 8 map; chỉnh `economy.json`/`waves.json`; kiểm nhịp Money (13.2).
- **Nghiệm thu:** raid chạy từ đầu tới cuối trong test; bảng kiểm cân bằng (DPS, tỉ lệ sống, nhịp Money) lưu ở `docs/balance_report.md`.

### M8 — Server Node.js: tài khoản, hồ sơ online, replay xác minh solo
- `server/` theo mục 20: auth, profile + sổ cái, shop/upgrade/crate (CSPRNG server), match start/inputs/finish, **port TypeScript của sim**, **test vectors dùng chung (GDScript + TS)** trong CI, bảng xếp hạng, manifest nội dung, deploy hosting.
- Client: `ApiClient`, đăng nhập, hồ sơ online, gửi input, nhận `MatchResult`; chế độ offline vẫn dùng được.
- **Nghiệm thu:** vector khớp 100%; input/kết quả giả → server từ chối; RAM server < 1 GB khi 4 replay đồng thời; deploy với `PORT` env, không root; test tải 24 phiên replay.

### M9 — Co-op 2–4 người (lockstep)
- Phòng (tạo/vào/ghép nhanh), giao thức WS (21.3), đồng bộ tick/`input_delay`/`filled`, shadow sim + hash, mất/vào lại kết nối, cứu/khán giả, scaling co-op.
- **Nghiệm thu:** 4 client giả lập (script) chơi 10 phút không desync; vector co-op khớp; rớt mạng 20 s vào lại được; 24 phòng đồng thời trong test tải: RSS ≤ 1.2 GB, CPU trung bình ≤ 85%; độ trễ nhập → hiển thị ≤ 300 ms trên mạng 100 ms RTT.

### M10 — Raid online, world boss, sự kiện live, BXH nhóm
- Raid 4 người qua server, Cự Nhân Trăng Máu (thanh máu toàn server), sự kiện theo lịch server, BXH nhóm/Daily/Boss Rush, quest đếm từ replay.
- **Nghiệm thu:** hoàn thành 3 raid bằng 4 client giả lập; sự kiện bật/tắt đúng lịch; kết quả BXH khớp replay.

### M11 — RC, cập nhật nội dung nóng, soak
- Cập nhật nội dung JSON từ server (manifest + hash + cache + rollback), (PCK asset: tùy chọn), tối ưu cuối, `SECURITY.md`, `gitleaks` trong CI, tài liệu người chơi, bản `v1.0.0`.
- **Nghiệm thu:** soak 24 giờ giả lập 24 phòng: RSS phẳng, không lệch xác minh; build APK + IPA từ tag; không lỗi nghiêm trọng mở; checklist 24 hoàn thành.

---

## 24. Definition of Done & checklist kiểm thử

**Mỗi milestone "xong" khi:**
- [ ] Code đã commit, push; **CI xanh** (ci, android, ios; từ M8 thêm server).
- [ ] Có APK + IPA artifact tải được của commit đó.
- [ ] Test tự động mới cho logic sim; test vector cập nhật.
- [ ] Không lỗi/cảnh báo GDScript mới trong log import.
- [ ] Art mới qua `tools/art/validate.py` (palette, kích thước, alpha, viền kín).
- [ ] `README.md` cập nhật: cách build, cài APK, ký IPA, tiến độ milestone.
- [ ] Ảnh chụp màn hình (×3) của tính năng mới trong `docs/screens/`.
- [ ] Báo cáo ngắn: đã làm gì, kết quả CI, link artifact, vấn đề còn lại.

**Checklist thủ công (trước khi báo xong):**
- [ ] Android: cài APK debug, chơi 5 phút, xoay ngang, nút Back = pause, nền/quay lại không mất trạng thái.
- [ ] iOS: IPA chưa ký có `Payload/*.app`, ký thử bằng công cụ sideload.
- [ ] Joystick nổi đúng chỗ chạm, dead-zone, không kẹt khi nhấc tay.
- [ ] Auto-aim không giật giữa 2 mục tiêu; kéo tay tắt auto, thả ra bật lại.
- [ ] Súng 32 góc đúng chiều; thân 4 hướng không nhấp nháy; nòng/đạn khớp `muzzle`.
- [ ] Wave: số lượng/thời gian/nghỉ/skip/boss đúng; zombie chọn đúng loại theo wave.
- [ ] BUY: giá đúng; không mua được khi thiếu Diamond.
- [ ] Mỗi nguyên tố + phản ứng đúng; mỗi class: Q/E/R/T đúng mô tả; Ult nạp đúng.
- [ ] Thùng: tỉ lệ + pity; pet: cấp/sao/ấp trứng; nhiệm vụ đếm đúng.
- [ ] UI: VI/EN, dấu tiếng Việt, safe area, nút ≥ 48 px, chế độ mù màu.
- [ ] Hiệu năng: 100 zombie + 300 đạn ≥ 30 FPS máy thấp.
- [ ] Save/Hồ sơ: tắt mở app; file hỏng; (online) sổ cái khớp.
- [ ] Co-op: không desync 10 phút; rớt/vào lại; cứu đồng đội; khán giả.
- [ ] Bảo mật: không keystore/secret/token trong repo; `gitleaks` sạch.

---

## 25. Quy tắc làm việc cho Muse AI
1. Làm theo thứ tự M0 → M11; không nhảy cóc. M0 phải xanh trước khi làm gameplay.
2. Commit nhỏ, thông điệp rõ (`m3: add shotgun archetype`), push thường xuyên.
3. **Làm hết phạm vi trong tài liệu này** (mục 1.1) theo milestone; khi một số liệu thiếu, chọn giá trị hợp lý, ghi vào `docs/DECISIONS.md` và để trong JSON để chỉnh.
4. Mọi số cân bằng trong `game/data/*.json` (sinh từ bảng bằng `build_data.py`).
5. Sim tất định: không float, không thời gian thực, không RNG không seed, duyệt theo id tăng dần.
6. Không commit secret, keystore, token. Repo public.
7. Khi một việc quá lớn: chia thành nhiều commit/PR nhỏ theo tính năng; ưu tiên chạy được rồi mới đánh bóng.
8. Cuối mỗi milestone: báo cáo ngắn (đã làm gì, CI, link artifact, ảnh chụp, vấn đề còn lại).
