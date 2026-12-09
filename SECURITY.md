# SECURITY

- Không commit keystore, mật khẩu, `.env` hay secret nào. `export_presets.cfg` để trống keystore; CI nhận qua GitHub Secrets/biến môi trường (spec mục 19.2).
- Repo public: coi mọi file trong repo là công khai.
