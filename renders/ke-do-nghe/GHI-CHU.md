# Kệ đồ nghề: ghi chú bàn giao

Cảnh cho trang Dịch vụ: một kệ gỗ óc chó dài 18 m, tám trạm, mỗi trạm một món đồ nghề làm phim. Mọi khối và mọi hình vẽ trên giấy đều dựng bằng mã (thư mục `ma/`), không dùng công cụ AI tạo ảnh. Ảnh thật chỉ có hai chỗ: màn hình kiểm tra ở trạm 3 (`public/home/careers-shoot.webp`) và điện thoại ở trạm 6 (`public/cocodrama/app-player-vi.webp`).

**Tình trạng:** mới có `preview/` bốn trạm và mã dựng. Khối, bộ 19 hình, hình bù và bản nét đẩy lên dần theo đúng tên ở bảng dưới.

## Tệp giao

| Tệp | Nội dung |
| --- | --- |
| `preview/tram-*.webp` | bốn trạm cỡ nhỏ, đẩy sớm để ghép thử |
| `out/views/d-00.webp` … `d-18.webp` | 19 mốc dọc đường máy, góc ngang 46 độ |
| `out/views/fill-*.webp` | hình bù chỗ khuất, góc ngang 60 độ, 1600×1600 |
| `out/mesh.bin`, `out/scene.json` | khối đã dựng hình |
| `out/views.json` | mắt, điểm nhìn, cỡ từng hình và đường máy |
| `out/check.py`, `out/check/` | phép thử khối khớp hình |
| `ma/` | mã dựng cảnh, vật liệu, dựng hình, xuất khối |

## Quy ước

- Mét. X sang phải, Y vào trong, Z lên. Khối giữ nguyên hệ trục này, không xoay sang Y-up. Dùng three.js thì đặt `camera.up = (0, 0, 1)` hoặc bọc cả cảnh trong một nhóm xoay −90 độ quanh X.
- `mesh.bin`: vị trí uint16 ×3 theo hộp `min`..`max` của từng lưới, mỗi khối dữ liệu canh theo bội số 4 byte; chỉ số u16 hoặc u32; little endian. `matrix` xếp theo cột.
- `scene.json` có thêm hai trường ngoài yêu cầu: `name` và `station` (0 tới 7, chỉ vật thuộc trạm mới có). Không cần thì bỏ qua.
- Ảnh gốc ở góc trên trái, điểm ảnh (i, j) phủ từ i tới i+1. Máy là lỗ kim hoàn hảo, không méo ống kính.
- `kind`: `glass` là ly và ba tấm phim lọc (hình đã chứa sẵn cả phần nhìn xuyên qua, cứ chiếu như mặt đục); `tv` là màn hình kiểm tra và điện thoại, muốn chiếu phim thật thì thay đúng hai mặt này.

## Tự quyết

- Nét mảnh dưới 4 mm chỉ có trong hình: chữ, vạch khắc, dây da ống ngắm, dây đồng hồ, đèn báo trên màn hình.
- Đường cong màu Khronos PBR Neutral, phơi sáng −0,42, giống nhau ở mọi hình. Đã thử mười hai cách; cách này giữ tường ấm như giấy mà màu công ty không bị xỉn. Màu sơn, giấy mẫu được hạ sáng 0,62 lần để khi có nắng thì nhìn ra đúng mã màu công ty.
- Hai màn hình được bù ngược đường cong màu nên ảnh trong đó nhìn đúng như ảnh gốc.
- Nắng: phương vị 47 độ từ trái, cao 33 độ, bóng song cửa thiết kế riêng cho từng trạm. Một số trạm có thêm bóng cành cây ngoài cửa nên sáng mỗi nơi một khác.
- Tấm chắn nắng và dải trời phía sau máy không xuất khối, máy quay không thấy.
- Tờ phân cảnh vẽ chì sinh từ ảnh thật của công ty: tách nét theo ảnh và theo ảnh chiều sâu của `renders/chieu-sau/`, rồi rung nét như vẽ tay.

## Chạy lại

Cần Python 3.11, `pip install bpy==4.5.* numpy pillow scipy`.

```bash
export TEX=/tmp/ke-tex
```

```bash
python ma/hinh_ve.py $TEX
```

```bash
python ma/dung.py --ra out/views --so 0 1 2 3 --co 2048 2304 --mau 64
```

```bash
python ma/xuat.py out
```

```bash
python out/check.py
```
