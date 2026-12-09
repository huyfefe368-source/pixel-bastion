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
