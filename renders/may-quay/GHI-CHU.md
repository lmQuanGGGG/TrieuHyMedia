# Bộ hình Blender cho trang chủ (nhánh riêng, chỉ ghi trong `renders/may-quay/`)

Ba bộ: **vào ống kính** (`out/ngang`, `out/doc`), **cờ-lắp** (`out/clap`), **kính lúp soi phim** (`out/lup*.webp`).
Tất cả dựng bằng Cycles chạy từ Python, không dùng công cụ AI tạo ảnh, không dịch vụ trả phí, không thương hiệu có thật.

## Dựng lại

```bash
pip install bpy numpy pillow scipy opencv-python-headless numba OpenEXR fonttools brotli
```

```bash
cd renders/may-quay/nguon && python hoa_tiet.py && ./dung_het.sh
```

- `MQ_TAM`: thư mục tệp trung gian (mặc định `renders/may-quay/tam`, không commit). `MQ_CHU`: nơi giải nén phông Barlow (giấy phép OFL, gói npm `@fontsource/barlow` và `@fontsource/barlow-semi-condensed`).

## Cách dựng

- `hoa_tiet.py` vẽ mọi hoạ tiết bằng numpy: gỗ óc chó (cắt mô phỏng vòng năm), thang số khắc, tờ phân cảnh (lọc nét chì từ ảnh thật của công ty).
- `canh.py`: phòng là khối hộp khớp phối cảnh ảnh `trieu-hy-office.jpg` (điểm tụ 752,492; tiêu cự ~850 px; trần 3 m), ảnh thật chiếu lên làm phát sáng nên gần xa lệch đúng khi máy đi. Nắng chiều qua khung song, cửa sổ phía người xem lấy từ ảnh đội.
- `may_quay.py`: máy quay tự nghĩ, đúng cỡ đời thật (vòng trước 114 mm, mặt kính 96 mm, thanh 15 mm, răng mô-đun 0,8, 11 lá khẩu).
- `phan_chieu.py`: phản chiếu mặt kính dò tia chính xác qua bốn mặt cầu, tách khỏi lượt chính nên không có hạt và tan dần được ở đoạn đẩy vào.
- `duong_may.py`: đường máy; `dung.py`: lượt chính (EXR); `ghep.py`: ghép, chỉnh màu, ghi WebP; `khung_json.py`: toạ độ lỗ khẩu độ và vòng trước.

## Quyết định đã tự chọn

- Lỗ khẩu độ thủng thật ngay trong lượt chính (tấm khoét sau lá khẩu + kính trong suốt), nên mép lỗ, độ mờ và khúc xạ của alpha khớp tuyệt đối với hình; không cần lượt mặt nạ riêng.
- Từ khung dừng trở đi máy ngắm đồng trục với ống kính, chỉ tiến chậm (không lắc ngang) để lỗ luôn ở đúng tâm.
