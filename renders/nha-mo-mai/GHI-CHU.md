# Nhà mở mái và phòng chiếu — ghi chú

Thư mục này dựng hai cảnh bằng Blender (Cycles, chạy từ Python) rồi xuất thành khối nhẹ để trang tự vẽ bằng WebGL2.

- `out-phong/`: phòng chiếu màn hình dọc cho CocoDrama.
- `out-nha/`: ngôi nhà Hỷ Garden nhấc mái.
- `preview/`: khối xám và phép khớp máy quay với ảnh thật.
- `nguon/`: mã dựng hình, nướng ánh sáng, xuất và so sánh.
- `xem.mau.html`: trang xem thử, được chép thành `xem.html` trong từng thư mục `out-*`.

Xem thử: trong `out-phong/` hoặc `out-nha/` chạy `python3 -m http.server 8000` rồi mở `http://localhost:8000/xem.html`. Mở thẳng bằng `file://` thì trình duyệt chặn đọc tệp.

## Đọc tệp xuất

Công thức vẽ, không gian tuyến tính, đúng như đề bài:

```
mau = beMat * tong_k( heSo_k * S_k ) + phat * anh * heSo[phatNhom]
```

- `S_k = byte² / 255² * nhom[k].dinh`, đọc từ `den/k.webp` (lưới `mat`) hoặc từ 4 byte thứ k của `den` (lưới `dinh`). Với lưới `dinh`, giải bình phương **trong vertex shader** rồi mới để GPU nội suy, vì ánh sáng ở đỉnh được giải cho phép nội suy tuyến tính.
- `beMat` là ảnh bề mặt (đọc bằng sRGB8, GPU tự đổi sang tuyến tính) nhân `vatlieu.mau` (đã là tuyến tính, có thể lớn hơn 1 ở vài vật liệu nhuộm sáng).
- `uv` tính từ mép trên ảnh, nạp ảnh không lật (`UNPACK_FLIP_Y` tắt). `uvDen` cũng vậy.
- `heSo_k` có thể là một số hoặc ba số R, G, B.
- Ảnh `den/*.webp` phải nạp nguyên trị, không đổi không gian màu, không nhân alpha, không mipmap, lọc tuyến tính.
- `la` và `kinh` vẽ hai mặt; `la` bỏ điểm có alpha dưới 0,5; `kinh` trộn trong suốt, không ghi chiều sâu.

Trường thêm ngoài khung đề bài, trang có thể bỏ qua:

| Trường | Nghĩa |
|---|---|
| `vatlieu[].mo` | độ đục của kính, 0..1 |
| `heSoMau` | bộ hệ số dùng cho hình so sánh và cho trang xem thử lúc mở |

## Phòng chiếu (`out-phong/`)

- 28.254 đỉnh ở lưới `dinh`, 5.540 đỉnh ở lưới `mat`, 2,45 MB cả `xem.html` và ảnh phim mẫu.
- Màn hình là món `loai: "man"`, uv phủ đúng 0..1, gốc ở góc trên bên trái. Trang dán khung phim đang chiếu vào đây.
- Ba nhóm `man-tren`, `man-giua`, `man-duoi` nướng với ánh trắng bằng một đơn vị. Muốn phòng nhuộm theo phim thì lấy màu trung bình tuyến tính của từng phần ba khung phim, nhân khoảng 9, đặt làm hệ số ba kênh. Số 9 cao hơn vật lý một chút để rèm và tay ghế còn thấy màu phim khi đèn tường vẫn bật.
- `den-tuong` để 1 là lúc phòng đang đón khách; khi phim chạy nên hạ về 0,15 tới 0,3.
- `phim-mau.webp` chỉ để xem thử, cắt từ ảnh ứng dụng có sẵn trong kho mã. Trang thật không cần tệp này.
- So sánh ở ba mốc: lệch vị trí 0 điểm ảnh, sai trung bình 1,1 tới 1,7 trên 255, tỉ lệ sáng 0,98 tới 1,01.

Thêm bớt so với đề bài: hai xà gỗ ngang trần, cửa hai lớp bọc vải ở tường sau, vài gối tựa, khăn vắt và ly trên tay ghế để phòng có dấu người ở.

## Ngôi nhà Hỷ Garden (`out-nha/`)

@SO_LIEU@

### Cụm rời và cách nhấc

- `mai-cafe`: mái và diềm xanh của quán. `mai-tren`: mái tầng trên, kể cả hộp che đầu cầu thang. `tang-tren`: cả tầng trên cùng đồ đạc. `tang-tren` luôn đi cùng `mai-tren`: đừng nhấc tầng trên mà để mái lại.
- Trong nhà nướng lúc các cụm che nó **đã nhấc hẳn đi**; mái, vỏ ngoài và sân nướng lúc nhà đóng kín. Vì vậy trong lúc mái đang bay lên, bóng dưới đất không đổi theo; nên cho mái mờ dần hoặc bay ra khỏi khung hình trong khoảng nửa giây đầu.
- `moc[].nhac` ghi cụm nào phải nhấc ở mốc đó. Vào mốc `anh-cafe`, `anh-van-phong`, `anh-tren` thì máy đứng trong phòng, trần đã nhấc nên phía trên là nền trang; đèn chao và đèn ray treo trên xà mảnh nên vẫn ở nguyên chỗ như trong ảnh.

### Giờ và nhóm đèn

- `gio` là bảng giờ → hệ số bảy nhóm đèn, nội suy tuyến tính giữa hai dòng. Chạy `gio` từ 7 tới 21 là có trọn một ngày. `gioDau` là giờ lúc mở trang.
- `moc[].gio` và `moc[].heSo` là giờ, hệ số hợp với ảnh thật của mốc đó.
- Mặt đất tan dần vào `nen` ở 4 m sát mép. Nền trang nên tô đúng màu `nenMau * tong_k(heSo_k * nhom[k].nen)` (tuyến tính, rồi đổi sang sRGB) thì không thấy đường viền. Ban ngày ra màu giấy, 21 giờ ra xanh đêm.

### Mốc

- Bốn mốc `anh-*` là máy quay giải từ ảnh thật, xem bảng ở dưới.
- `tong` giữ đúng mắt và điểm nhìn của đề bài. Góc 32 độ thì mái và sàn gỗ bị cắt, vì nhà chiếm 43,5 độ bề ngang và 35,6 độ bề đứng, nên `gocNgang` để 60 độ (39,7 độ đứng ở khung 16:10). Khung dọc chỉ cần góc ngang từ 47 độ, khung ngang cần góc đứng từ 38 độ là thấy trọn nhà. Muốn phẳng hơn, giống ống kính dài, thì lùi mắt về (−18,9; −26,3; 18,6) với góc đứng 32 độ.
- `cao-cafe`, `cao-van-phong`, `cao-tren` nhìn cùng hướng với ảnh thật của phòng, chúc khoảng 45 độ, để máy sà xuống `anh-*` không phải xoay vòng. `cao-van-phong` vì thế đứng ở phía sau nhà.
- `tong-dem` là `tong` lúc 20 giờ 30.

### Chỗ khác ảnh, biết trước

- `anh-san`: phần nhìn xuyên kính vào trong quán thấy tường băng ghế và vòm cam, không phải tivi như ảnh, vì mặt bằng đặt sân ở cạnh dài của quán.
- Tường trong bên trái quán ở Y = 4,72 (đề bài 4,5), đo từ ảnh mới khớp được băng ghế và bàn.
- Cổng lưới xanh ở lối đá thấp hơn ảnh khoảng 6%.
- Tường tầng trên cao tới Z = 6,4, hộp cầu thang tới 7,78 để đủ chỗ cho cầu thang thép như ảnh.
- Giàn thép kéo tới X = 3 để che cả bàn ăn như ảnh.

## Bản xem trước (khối xám)

`preview/` có sáu hình: 1 toàn nhà, 2–5 là khối xám chồng nửa trong suốt lên đúng ảnh thật ở mốc của ảnh đó, 6 là phòng chiếu.

Máy quay của bốn ảnh được giải bằng bình phương tối thiểu từ các điểm đo trên ảnh (góc tường, mép trần, mép bàn, ray kính, thảm tròn):

| Mốc | Mắt (m) | Hướng (từ +Y sang +X) | Chúc | Góc ngang | Lệch lớn nhất ở mép tường, bàn, cửa |
|---|---|---|---|---|---|
| anh-cafe | −7,43; 1,51; 1,57 | 89,1° | −5,8° | 73,1° | 1,0% |
| anh-van-phong | 6,27; 7,20; 1,43 | 178,4° | −4,2° | 90,6° | 1,5% |
| anh-tren | 3,10; 4,27; 4,71 | 87,1° | −6,4° | 85,8° | 2,0% |
| anh-san | −0,60; −10,38; 1,70 | 0,2° | 0,2° | 75,8° | xem mục dưới |

## Quyết định về mặt bằng

- `anh-san` nhìn theo +Y đúng mặt bằng đã giao. Hộp kính, trụ gạch, diềm xanh, giàn, bộ sofa, bàn ăn trùng ảnh. Phần nhìn xuyên kính vào trong quán thì khác ảnh: ảnh thật chụp dọc phòng về phía tivi, còn mặt bằng đặt sân ở cạnh dài của quán nên nhìn vào sẽ thấy tường băng ghế.

## Cách dựng lại

```
python3 -m venv may && . may/bin/activate
pip install bpy numpy pillow scipy pyoidn
cd nguon
python -W ignore phong.py nuong xuat ve      # nướng, xuất out-phong/, dựng hình Cycles đối chiếu
python so_sanh.py ../out-phong <thư mục tạm>/phong
```

`nuong` lưu kết quả thô từng nhóm đèn vào thư mục tạm (biến `TAM`), nên `xuat` chạy lại được mà không phải nướng lại. Máy 4 nhân không card đồ hoạ nướng phòng chiếu hết khoảng 14 phút.
