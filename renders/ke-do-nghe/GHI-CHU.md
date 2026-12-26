# Kệ đồ nghề: ghi chú bàn giao

Cảnh cho trang Dịch vụ: một kệ gỗ óc chó dài 18 m, tám trạm, mỗi trạm một món đồ nghề làm phim. Mọi khối và mọi hình vẽ trên giấy đều dựng bằng mã (thư mục `ma/`), không dùng công cụ AI tạo ảnh. Ảnh thật chỉ có hai chỗ: màn hình kiểm tra ở trạm 3 (`public/home/careers-shoot.webp`) và điện thoại ở trạm 6 (`public/cocodrama/app-player-vi.webp`).

**Tình trạng:** khối và 19 hình cỡ 1024×1152 trong `out/` khớp nhau, ghép trang được ngay. Đang đẩy dần hình bù, sau đó tới bản 2048×2304 đè cùng tên. Khi soi cỡ lớn, vài món đã được hạ và tựa lại cho chạm hẳn mặt kệ (dời tối đa 3 cm), nên khối mới sẽ thay cùng một lượt với bản nét; định dạng và tên tệp giữ nguyên. `views.json` ghi hình nào đã có (`ready`) và cỡ hiện tại (`size`).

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
- `kind`: `glass` là ly và ba tấm phim lọc (hình đã chứa sẵn cả phần nhìn xuyên qua, cứ chiếu như mặt đục); `tv` là màn hình kiểm tra và điện thoại, muốn chiếu phim thật thì thay đúng hai mặt này. Không có vật `sky`: máy không nhìn thấy cửa sổ hay trời.
- Cách lấy màu cho mỗi điểm, `check.py` và `ma/xem/index.html` đều làm đúng như vậy:
  1. Chiếu điểm vào ba hình `d` gần nhất. Hình nào thấy: độ sâu của điểm không vượt chỗ xa nhất trong ô 3×3 điểm ảnh quanh đó quá 4 mm + 0,15 %.
  2. Trong các hình thấy, lấy hai hình gần nhất thấy *sạch*, tức trong ô 3×3 đó không có vật nào đứng trước hơn 3 cm; trọng số tỉ lệ nghịch với khoảng cách tới máy của hình và nhạt dần trong 20 % sát hai mép trái phải của hình, để không lộ đường nối trên mặt gỗ bóng.
  3. Không hình nào thấy sạch thì mới lấy hình thấy sát viền. Bỏ qua bước này thì viền vật phía trước in thành nét mảnh lên tường phía sau.
  4. Không hình `d` nào thấy thì mới dùng hình bù, cũng tối đa hai hình và cùng cách tính trọng số. Điểm thấp hơn 0,92 m (dưới kệ, sàn) chỉ xét hai hình bù chụp từ dưới kệ (`eye` có z < 0,9) có `look` gần điểm đó nhất; điểm cao hơn chỉ xét ba hình bù nhìn đồ vật (`eye` có z > 0,9) có `look` gần nhất. Tách hai nhóm như vậy vì hình dưới kệ có `look` nằm sát đồ vật nhưng không thấy gì trên kệ.
- `ma/xem/` là trang thử WebGL2 chạy thẳng trên các tệp trong `out/`, có sẵn mã tô bóng cho cách lấy màu trên. Chỗ màu hồng là chỗ không hình nào thấy.
- Khoảng tường trống cho chữ (X = 2k−0,95 .. 2k−0,05, Z từ 1,62 lên) có nền từ #D9C9B6 tới #E9D8C5. Chữ xanh rêu #123A32 đạt tương phản ít nhất 7:1, xanh đêm #0E2338 ít nhất 9:1 ở cả tám trạm, tính cả chỗ tối nhất. Cam đất #C6572B chỉ được 2,5:1, đừng dùng cho chữ nhỏ.
- Lá cây, nơ và ruy băng là mặt một lớp: vẽ cả hai mặt, đừng loại mặt sau.

## Tự quyết

- Nét mảnh dưới 4 mm chỉ có trong hình: chữ, vạch khắc và gờ khía trên ống ngắm, khoen đồng hồ, khoen chìa khoá, đèn báo trên màn hình, rãnh cắm phim lọc. Dây da ống ngắm và ruy băng đồng hồ là dây dẹt bản rộng nên có trong khối.
- Phim lọc màu làm thành tấm cứng dày 3 mm cắm trên đế gỗ, để mép có bề dày bắt sáng thay vì tờ phim mỏng.
- Đường cong màu Khronos PBR Neutral, phơi sáng −0,42, giống nhau ở mọi hình. Đã thử mười hai cách; cách này giữ tường ấm như giấy mà màu công ty không bị xỉn. Màu sơn, giấy mẫu được hạ sáng 0,62 lần để khi có nắng thì nhìn ra đúng mã màu công ty.
- Hai màn hình được bù ngược đường cong màu nên ảnh trong đó nhìn đúng như ảnh gốc.
- Nắng: phương vị 47 độ từ trái, cao 33 độ, bóng song cửa thiết kế riêng cho từng trạm. Một số trạm có thêm bóng cành cây ngoài cửa nên sáng mỗi nơi một khác.
- Tấm chắn nắng và dải trời phía sau máy không xuất khối, máy quay không thấy.
- 22 hình bù chọn bằng máy (`ma/chon_bu.py`, kết quả ở `ma/bu.json`): 14 hình nhìn đồ vật và 8 hình chụp ngược từ dưới kệ. Máy tìm chỗ không mốc nào thấy, ưu tiên những chỗ sẽ lộ ra ngay trên đường máy đi, rồi lần lượt chọn vị trí che được nhiều nhất. Tính theo quy tắc lấy màu ở trên, chỗ còn hở dọc đường máy dưới 0,03 % khung hình, đều nằm trong khe giữa các tờ giấy.
- Tia sáng dội lần hai dùng màu phẳng của từng vật liệu thay cho vân chi tiết, nhanh gần gấp đôi; đo ở trạm 5 thì chỉ lệch trung bình 0,5 trên 255. Đặt `CHAM=1` nếu muốn tính đủ.
- Vết trét tay trên tường là một ảnh cao độ phủ trọn 19 m, không lặp lại chỗ nào.
- `check.py` đo ba thứ ở mỗi chỗ giữa hai mốc, so hình chiếu lên khối với hình Cycles dựng thật tại đó: màu; xê dịch của các mảng hình; và viền, tức đường bao từng vật tính từ khối có nằm đúng chỗ hình thật đổi màu hay không. Chỉ đo màu thì không đủ: đồ vật dời 5 tới 10 mm vẫn cho màu gần như cũ. Đã cố tình làm sai để thử: dời đồ vật 3 mm, 5 mm, nâng cả cảnh 4 mm, góc máy sai 1,2 %, ma trận xếp sai chiều, lần nào cũng báo `XEM LẠI`.
- Mọi món đều đã đo bằng mã là chạm mặt kệ hoặc tựa vào tường, vật bên cạnh, hở không quá 0,2 mm, nên phóng to không thấy đồ lơ lửng.
- Chữ trên kịch bản, bảng lịch quay, thẻ mẫu màu là nét ghép ngẫu nhiên xếp theo khuôn chữ đánh máy: nhìn từ xa ra trang in thật, phóng to không đọc được chữ nào. Bảng lịch có số cảnh, số vai theo hàng, tên bối cảnh xoay dọc; mỗi dải một nội dung, không dải nào lặp.
- Tờ phân cảnh vẽ chì sinh từ ảnh thật của công ty: tách nét theo ảnh và theo ảnh chiều sâu của `renders/chieu-sau/`, rồi rung nét như vẽ tay.

## Chạy lại

Cần Python 3.11, `pip install bpy==4.5.* numpy pillow scipy opencv-python-headless`. Trên máy 4 nhân, chạy hai tiến trình cùng lúc với `--luong 2`; thêm `--bo-qua` thì chạy lại chỉ làm phần còn thiếu.

```bash
export TEX=/tmp/ke-tex
```

```bash
python ma/hinh_ve.py $TEX
```

```bash
python ma/dung.py --ra out/views --so 0 1 2 3 --co 2048 2304 --mau 36 --nguong .04 --it 8 --luong 2 --bo-qua
```

```bash
python ma/dung.py --ra out/views --bu 0 1 2 3 --co 1600 1600 --mau 22 --nguong .04 --it 8 --luong 2 --bo-qua
```

```bash
python ma/xuat.py out
```

So khối đã xuất với cảnh trong Blender bằng cách bắn tia:

```bash
python ma/kiem_khoi.py out
```

Dựng hình thật ở chỗ giữa hai mốc rồi so với hình chiếu lên khối:

```bash
python ma/dung.py --ra out/check --dau that- --mat 0.5 1.5 2.5 --co 512 576 --mau 40
```

```bash
python out/check.py
```

Chụp vài khung ở giữa trạm bằng trang thử WebGL2 (cần Node và Playwright):

```bash
node ma/xem/chay.cjs out /tmp 0.5 1.5 13.5
```
