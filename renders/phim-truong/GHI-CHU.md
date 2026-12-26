# Phim trường nhỏ cho trang tuyển cộng tác viên: ghi chú bàn giao

Một phim trường nhỏ đang chuẩn bị quay, dựng hoàn toàn bằng mã (Blender chạy từ Python, Cycles). Không dùng công cụ AI tạo ảnh, không có ảnh chụp thật, không người, không thương hiệu có thật.

**Tình trạng:** khối và đường máy đã chốt. Hình đang lên theo cụm; `out/views.json` ghi góc nào đã đủ lớp (`ready`) và cỡ hiện có (`size`). Bản nét sẽ đè cùng tên, trang cứ đọc `size` là đúng.

## Tệp giao

| Tệp | Nội dung |
| --- | --- |
| `out/views/d-00-a.webp`, `d-00-b.webp` … `d-11-a.webp` | 12 mốc khung ngang, góc ngang 66 độ |
| `out/views/m-00-a.webp` … `m-11-a.webp` | 12 mốc khung dọc 9:16, góc ngang 48 độ |
| `out/views/fill-00-a.webp` … `fill-11-a.webp` | 12 hình bù 1280×960, góc ngang 88 độ, đủ cả năm đèn |
| `out/views.json` | mắt, điểm nhìn, tiến độ, lớp, cỡ, mức phơi sáng |
| `out/mesh.bin`, `out/scene.json` | khối: 122 nghìn tam giác, 1,06 MB |
| `out/check.py`, `out/check/` | phép thử khối khớp hình ở chỗ giữa hai mốc |
| `preview/` | sáu góc dừng cỡ nhỏ, đã cộng hai lớp |
| `ma/` | mã dựng cảnh, vật liệu, đường máy, dựng hình, xuất khối, kiểm tra |

## Quy ước

- Mét, X sang phải, Y vào trong, Z lên. Khối giữ nguyên hệ trục này. Dùng three.js thì đặt `camera.up = (0, 0, 1)`.
- `mesh.bin`: vị trí uint16 ×3 theo hộp `min`..`max` từng lưới, khối dữ liệu canh bội số 4 byte, chỉ số u16 hoặc u32, little endian. `matrix` xếp theo cột. Đồ một lớp (lá cây, phông, tường) vẽ hai mặt.
- `kind`: `static`; `glass` là ly và nước (trang không vẽ, hình đã chứa sẵn phần nhìn xuyên); `tv` là `man-24-hinh` (bàn dựng) và `man-nho-hinh` (trên máy quay), kèm `corners` theo thứ tự trên trái, trên phải, dưới phải, dưới trái khi nhìn vào màn hình.
- Trong hình, `man-24-hinh` nằm ở nhóm đèn 5 và `man-nho-hinh` ở nhóm đèn 2: chưa bật đèn đó thì màn hình còn tối, bật rồi thì xám nhạt đều. Trang đặt ảnh thật vào thì nên cho sáng dần theo cùng nhịp.
- Màu: `linear = giải ngược công thức trong đề`, cộng `a + t * b` rồi mã hoá lại. `exposure` đã nhân sẵn trong hình, chỉ ghi để biết. Hàm giải ngược có trong `out/check.py` (`giai_ma`).
- Mỗi mốc có thêm `files` (đường dẫn từng lớp), `lamps` (mỗi lớp gồm những nhóm đèn nào) và `stop` (mốc dừng). Không cần thì bỏ qua.
- Đi giữa mốc i và i+1 thì đèn đang sáng là đúng lớp a của mốc i+1. Ở mốc i trạng thái đó là a, hoặc a + b nếu mốc i vừa bật đèn.
- Hình bù chỉ có một trạng thái đủ đèn: chỉ dùng cho điểm không mốc nào thấy, và nhân nhỏ lại theo số đèn đang bật.
- Lấy màu từ hai mốc gần nhất nhìn thấy điểm đó, trọng số tỉ lệ nghịch với khoảng cách tiến độ. So độ sâu hai lượt (hàm `lay_tu_hinh` trong `out/check.py`, chép sang mã tô bóng được):
  1. nới 4 mm so với chỗ **xa** nhất trong ô 3×3 điểm quanh chỗ lấy màu, để mép vật không bị coi là khuất; đồng thời bỏ hình nào có vật **gần** hơn trong ô 5×5, vì màu của vật đó lem sang tường phía sau và để lại bóng ma viền ghế, viền chân máy;
  2. điểm nào còn trống thì nhận lại những hình đã bỏ ở lượt một.

## Mốc máy thật

Đường cong nối mốc là Catmull-Rom không đều theo tiến độ, hàm `pchip_catmull` trong `ma/kiem_duong.py`, dùng cho cả mắt và điểm nhìn. Khoảng cách gần vật nhất dọc đường: khung ngang 43 cm, khung dọc 47 cm, đều là cạnh máy quay phim. Toạ độ chính xác nằm trong `views.json`.

Mốc khác với đề:

| Mốc | Đề | Thật | Vì sao |
| --- | --- | --- | --- |
| 02 | nhìn (−3,3; 1,9; 0,95) | nhìn (−3,65; 1,85; 0,95) | để 38% bên trái là tường và sàn tối |
| 04 | nhìn (0,45; 0,8; 1,18) | nhìn (1,15; 0,8; 1,12) | máy quay sang nửa phải, bên trái là phông tối |
| 06 | (1,6; −1,5; 1,5) nhìn (3,2; 0,4; 0,85) | (1,7; −1,75; 1,5) nhìn (3,0; 0,6; 0,85) | đứng trong bán kính máy quay |
| 07 | (0,6; −1,7; 1,5) | (0,3; −2,35; 1,5) | đường 06 sang 07 trong đề đi xuyên máy quay |

Khung dọc: máy lùi hơn khung ngang và chúi xuống, vật chính nằm quanh 31% chiều cao tính từ trên, phần dưới là sàn.

## Tự quyết

- **Một mức phơi sáng** `E` và một bộ cường độ nhóm đèn `KHUECH` (trong `ma/dung.py`) dùng chung cho mọi hình, mọi lớp.
- **Ánh nền**: hai cửa sổ cao, một nguồn mềm vô hình dọc tường trái giả ánh trời dội, đèn an toàn ấm ở cửa kho sau lưng máy.
- **Đèn 2** gồm đầu đèn thật rọi cả vùng và một nguồn cùng chỗ, cùng hướng chỉ ăn vào máy quay: viền sáng rõ mà vệt sáng trên sàn không gắt, vì chỗ đó trang đặt chữ.
- **Đèn 4** có lưới tổ ong nên sáng gom vào ghế, ít tràn ra sàn.
- **Khối giao** rút gọn từ 590 nghìn tam giác xuống 122 nghìn với sai lệch cho phép 0,7 mm (đồ trên trần 1,1 mm). Đồ lặp lại (lá cây, ghế cong) dùng chung lưới.
- **Chỉ có trong hình**: dấu chữ T, băng keo cũ, chữ và vạch trên máy quay, thẻ nhớ, tua thảm (cao 5 mm so với sàn, dày hơn 4 mm một chút nhưng nằm sát mặt).
- **12 hình bù** chọn bằng máy (`ma/chon_bu.py`): ba tấm đặt ở sau phông, sau xe, gầm bàn; chín tấm còn lại lần lượt lấy chỗ vá được nhiều nhất những mảng máy đi ngang nhìn thấy mà mốc hai bên không thấy. Trước khi có hình bù, dọc đường máy thiếu 5,8% diện tích khung; sau khi có thì còn 1,7%.
- Sàn mài và kim loại bóng đổi vệt sáng theo góc nhìn, hình chiếu không thể theo kịp hoàn toàn. Độ nhám sàn được giữ cao để vệt đổi chậm.

## Chạy lại

```bash
python3 -m venv ve && ve/bin/pip install bpy numpy pillow scipy opencv-python-headless pyoidn OpenEXR
```

```bash
export TEX=/tmp/tex EXR=/tmp
```

```bash
ve/bin/python ma/hoa_tiet.py && ve/bin/python ma/mq_hoa_tiet.py
```

Dựng một góc nhỏ để xem:

```bash
ve/bin/python ma/dung.py --bo d --so 0 --co 480 300 --mau 14 --ra /tmp/xem --tong --png
```

Dựng bộ thật; máy 4 nhân thì chạy hai tiến trình cùng lúc, mỗi tiến trình `--luong 2`, thêm `--bo-qua` để chỉ làm phần còn thiếu:

```bash
ve/bin/python ma/dung.py --bo d --so 0 2 4 6 8 10 --co 2240 1400 --mau 48 --luong 2 --ra out/views
```

Đổi mức phơi sáng hay cường độ nhóm đèn thì không phải dựng lại: dựng với `--giu <thư-mục>` để giữ sáu nhóm đèn, sửa `E`, `KHUECH` rồi cộng lại:

```bash
ve/bin/python ma/gop_lai.py <thư-mục> out/views
```

Xuất khối, ghi lại `views.json`, so khối với cảnh thật:

```bash
ve/bin/python ma/xuat.py out
```

```bash
ve/bin/python ma/xuat.py --chi-views
```

```bash
ve/bin/python ma/kiem_khoi.py out
```

Kiểm tra đường máy, dựng hình thật ở chỗ giữa hai mốc rồi đối chiếu:

```bash
ve/bin/python ma/kiem_duong.py
```

```bash
ve/bin/python ma/dung_that.py 0.15 0.50 0.93
```

```bash
python out/check.py
```
