# Phim trường nhỏ cho trang tuyển cộng tác viên

Dựng hoàn toàn bằng mã (Blender chạy từ Python, Cycles). Đơn vị mét, X sang phải, Y vào trong, Z lên.

## Tình trạng

- `preview/`: sáu góc dừng cỡ nhỏ, đã cộng hai lớp a và b.
- `out/`: đang dựng, đẩy lên theo từng cụm.

## Chạy lại

```bash
python3 -m venv ve && ve/bin/pip install bpy numpy pillow scipy opencv-python-headless pyoidn OpenEXR
```

```bash
TEX=/tmp/tex ve/bin/python ma/hoa_tiet.py && TEX=/tmp/tex ve/bin/python ma/mq_hoa_tiet.py
```

```bash
TEX=/tmp/tex EXR=/tmp ve/bin/python ma/dung.py --bo d --so 0 2 4 --co 1600 1000 --mau 40 --ra out/views
```

## Quyết định

- **Đường máy**: đoạn mốc 06 sang 07 trong đề đi thẳng xuyên qua chính chiếc máy quay ở (0,95; -1,5). Đã dời mốc 06 về (1,7; -1,75; 1,5) và mốc 07 về (0,3; -2,35; 1,5) để máy vòng sau lưng máy quay. `ma/kiem_duong.py` bắn tia dọc đường cong: chỗ gần vật nhất còn cách 43 cm.
- **Mốc 04** nhìn lệch phải hơn đề để 38% bên trái là phông tối, máy quay nằm ở nửa phải khung.
- **Ánh nền**: hai cửa sổ cao, thêm một nguồn mềm vô hình dọc tường trái giả ánh trời dội, và đèn an toàn ấm ở cửa kho sau lưng máy.
- **Một mức phơi sáng** và một bộ cường độ nhóm đèn (`E`, `KHUECH` trong `ma/dung.py`) dùng chung cho mọi hình, mọi lớp.
