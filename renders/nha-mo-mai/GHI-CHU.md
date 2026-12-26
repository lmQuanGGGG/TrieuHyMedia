# Nhà mở mái và phòng chiếu — ghi chú

Thư mục này dựng hai cảnh bằng Blender (Cycles, chạy từ Python) rồi xuất thành khối nhẹ để trang tự vẽ bằng WebGL2.

- `out-phong/`: phòng chiếu màn hình dọc cho CocoDrama.
- `out-nha/`: ngôi nhà Hỷ Garden nhấc mái.
- `preview/`: khối xám và phép khớp máy quay với ảnh thật.
- `nguon/`: mã dựng hình, nướng ánh sáng, xuất và so sánh.
- `xem.mau.html`: trang xem thử, được chép thành `xem.html` trong từng thư mục `out-*`.

Xem thử: trong `out-phong/` hoặc `out-nha/` chạy `python3 -m http.server 8000` rồi mở `http://localhost:8000/xem.html`. Mở thẳng bằng `file://` thì trình duyệt chặn đọc tệp. Thêm `?nho` vào sau địa chỉ để nạp bản đồ ánh sáng nửa cỡ.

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
- `dinh_k` là mức 99,7% tính trên những điểm nhóm k thật sự chiếu tới (sáng hơn 10% của mức), vì đèn vườn chỉ rọi sân, tính cả trong nhà thì mức quá thấp. Riêng `den-vuon` đặt 5,0 và `den-nha` đặt 4,4, cao hơn mức ấy, để giữ quầng sáng cạnh bóng đèn trên xà và trên tường. Chỗ nào vẫn vượt thì cắt ở `dinh_k` theo từng kênh.
- `thuong` và `man` vẽ một mặt, bật `CULL_FACE`. Tấm mỏng nhìn được từ hai phía đã có sẵn hai lớp quay lưng vào nhau, cách nhau dưới 1 mm.
- `kinh` và `la` vẽ hai mặt, trộn **trong không gian tuyến tính**. Trộn thẳng lên canvas là trộn trên số sRGB, kính và tấm lợp mờ sẽ tối đi thấy rõ. `xem.html` vẽ vào khung `SRGB8_ALPHA8` khử răng cưa 4 mẫu rồi mới chép ra canvas.
- Trộn kiểu nhân sẵn độ phủ: shader trả `vec4(mau * phu, phu)`, `blendFunc(ONE, ONE_MINUS_SRC_ALPHA)`. Nếu để `SRC_ALPHA` thì màu bị cắt ở 1 trước khi nhân, tấm lợp mờ cạnh bóng đèn ngả xanh.
- `kinh`: độ phủ là `vatlieu[].mo`, màu là `mau` nhân ánh sáng như mọi vật. Tấm lợp giàn thép (`tam-mo`) đã nhân sẵn 1,25 trong `mau` để sáng như ảnh, trang không phải bù thêm.
- `la` vẽ ba lượt: lượt 1 phần đặc, có ghi chiều sâu; lượt 2 trộn phần mép và phần xa; lượt 3 chỉ ghi chiều sâu chỗ lá dày, để kính vẽ sau không đè lên tán cây. Bỏ hẳn điểm có alpha dưới 0,5 cũng chạy, nhưng tán cây ở xa sẽ lấm tấm.
- `kinh` vẽ sau cùng, không ghi chiều sâu. Tam giác của `la` và `kinh` đã xếp từ xa tới gần theo hướng nhìn của mốc `tong`.
- Mặt gần của máy quay nên lùi theo khoảng cách: `kẹp(0,4 × khoảng cách từ mắt tới hộp bao, 0,05 m, 4 m)`, tính cả độ cao cụm đang nhấc. Để cố định 5 cm thì nhìn từ mốc `tong` chiều sâu thô đi nhiều.
- Biến truyền sang fragment shader (`S`, `uv`, `uvDen`) nên khai báo `centroid`. Thiếu nó thì mép vật nhỏ hiện chấm đen hoặc chấm sáng khi bật khử răng cưa.
- Kiểm bằng Chromium không card đồ hoạ (SwiftShader) thì mép hai tường giáp nhau và quanh chụp đèn có vệt chấm li ti. Đó là do SwiftShader dùng chung một chiều sâu cho cả 4 mẫu khử răng cưa nên để lộ mặt nằm ngay sau; tắt khử răng cưa là hết. Theo chuẩn WebGL2, card đồ hoạ tính chiều sâu riêng cho từng mẫu nên không bị, nhưng chưa thử trên máy có card thật. Muốn chụp hình sạch ở máy không card thì mở `xem.html?chup=3` với `deviceScaleFactor` 3 (mỗi điểm một mẫu) rồi thu nhỏ ba lần; `so_sanh.py` làm như vậy.

Trường thêm ngoài khung đề bài, trang có thể bỏ qua:

| Trường | Nghĩa |
|---|---|
| `vatlieu[].mo` | độ đục của kính, 0..1 |
| `heSoMau` | bộ hệ số dùng cho hình so sánh và cho trang xem thử lúc mở |
| `moc[].nhac` | cụm rời phải nhấc ở mốc đó |
| `moc[].gio`, `moc[].heSo` | giờ trong ngày và hệ số bảy nhóm đèn của mốc đó |
| `moc[].tanAnh` | trạng thái mái và đèn để tan vào ảnh thật, chỉ có ở mốc `anh-*` |
| `moc[].qua` | điểm lái cho đường bay từ trên cao xuống góc ảnh |
| `moc[].vua` | góc ngang và góc đứng nhỏ nhất vẫn thấy trọn nhà |
| `moc[].nuongKhi` | cụm vắng mặt lúc nướng, chỉ dùng cho hình so sánh |
| `gio`, `gioDau` | bảng giờ → hệ số đèn, và giờ lúc mở trang |
| `nenMau` | màu giấy của nền, tuyến tính |

## Phòng chiếu (`out-phong/`)

- 28.918 đỉnh ở lưới `dinh`, 5.672 đỉnh ở lưới `mat`, 2,44 MB cả `xem.html` và ảnh phim mẫu.
- Màn hình là món `loai: "man"`, uv phủ đúng 0..1, gốc ở góc trên bên trái. Trang dán khung phim đang chiếu vào đây.
- Ba nhóm `man-tren`, `man-giua`, `man-duoi` nướng với ánh trắng bằng một đơn vị. Muốn phòng nhuộm theo phim thì lấy màu trung bình tuyến tính của từng phần ba khung phim, nhân khoảng 9, đặt làm hệ số ba kênh. Số 9 cao hơn vật lý một chút để rèm và tay ghế còn thấy màu phim khi đèn tường vẫn bật.
- `den-tuong` để 1 là lúc phòng đang đón khách; khi phim chạy nên hạ về 0,15 tới 0,3.
- `phim-mau.webp` chỉ để xem thử, cắt từ ảnh ứng dụng có sẵn trong kho mã. Trang thật không cần tệp này.
- So sánh ở ba mốc: lệch vị trí 0 điểm ảnh, sai trung bình 0,8 tới 1,5 trên 255, tỉ lệ sáng 0,99 tới 1,01.

Thêm bớt so với đề bài: hai xà gỗ ngang trần, cửa hai lớp bọc vải ở tường sau, vài gối tựa, khăn vắt và ly trên tay ghế để phòng có dấu người ở.

## Ngôi nhà Hỷ Garden (`out-nha/`)

- 65.846 đỉnh ở lưới `dinh`, 6.093 đỉnh ở lưới `mat`, 97.080 tam giác, 5,96 MB cả `xem.html` (chưa tính `so-sanh/`). Phần nặng nhất là `dinh.bin` (4,29 MB); nén gzip còn 1,95 MB, nên máy chủ nên bật nén cho tệp `.bin`.
- 109 món, bảy nhóm đèn, mười mốc, 14 ảnh bề mặt.
- So sánh ở mười mốc: lệch vị trí 0 điểm ảnh, sai trung bình 1,6 tới 3,9 trên 255, tỉ lệ sáng 0,98 tới 1,01. Chỗ còn lệch là bóng nắng trên bàn dựng phim, bậc thang và tán lá, vì ánh sáng ở đó nằm theo đỉnh lưới.

### Cụm rời và cách nhấc

- `mai-cafe`: mái và diềm xanh của quán. `mai-tren`: mái tầng trên, kể cả mái kính và hai mảng tường che đầu cầu thang. `tang-tren`: cả tầng trên cùng đồ đạc. `tang-tren` luôn đi cùng `mai-tren`: đừng nhấc tầng trên mà để mái lại.
- Đèn của tầng trên đi theo `tang-tren`: lúc nướng văn phòng với tầng trên đã nhấc, các đèn đó tắt, nên bóng đổ trong văn phòng chỉ do đèn của chính nó.
- Hai mảng tường bê tông cao phía sau và bên phải cầu thang đi cùng `tang-tren`, nên khi mái trên nhấc thì cầu thang vẫn có tường dựa như trong ảnh. Trần hành lang hạ thấp cũng đi cùng `tang-tren`.
- Trong nhà nướng lúc các cụm che nó **đã nhấc hẳn đi**; mái, vỏ ngoài và sân nướng lúc nhà đóng kín. Vì vậy trong lúc mái đang bay lên, bóng dưới đất không đổi theo; nên cho mái mờ dần hoặc bay ra khỏi khung hình trong khoảng nửa giây đầu.
- `moc[].nhac` ghi cụm nào phải nhấc ở mốc đó. `moc[].nuongKhi` ghi cụm nào vắng mặt lúc nướng, chỉ dùng cho hình so sánh.

### Giờ và nhóm đèn

- `gio` là bảng giờ → hệ số bảy nhóm đèn, nội suy tuyến tính giữa hai dòng. Chạy `gio` từ 7 tới 21 là có trọn một ngày. `gioDau` là giờ lúc mở trang.
- `moc[].gio` và `moc[].heSo` là giờ và hệ số của mốc đó, lấy từ bảng trên.
- Mặt đất tan dần vào `nen` ở 4 m sát mép. Nền trang nên tô đúng màu `nenMau * tong_k(heSo_k * nhom[k].nen)` (tuyến tính, rồi đổi sang sRGB) thì không thấy đường viền. Ban ngày ra màu giấy, 21 giờ ra xanh đêm.

### Mốc

- Bốn mốc `anh-*` là máy quay giải từ ảnh thật, xem bảng ở dưới.
- `tong` giữ đúng mắt và điểm nhìn của đề bài. Góc 32 độ thì mái và sàn gỗ bị cắt, vì nhà chiếm 43,5 độ bề ngang và 35,6 độ bề đứng, nên `gocNgang` để 60 độ (39,7 độ đứng ở khung 16:10). `moc[].vua` là `[47, 38]`: góc ngang nhỏ nhất cho khung dọc và góc đứng nhỏ nhất cho khung ngang mà vẫn thấy trọn nhà. Muốn phẳng hơn, giống ống kính dài, thì lùi mắt về (−18,9; −26,3; 18,6) với góc đứng 32 độ.
- `cao-cafe`, `cao-van-phong`, `cao-tren` nhìn cùng hướng với ảnh thật của phòng, chúc khoảng 45 độ, để máy sà xuống `anh-*` không phải xoay vòng. `cao-van-phong` vì thế đứng ở phía sau nhà.
- `tong-dem` là `tong` lúc 20 giờ 30.

### Tan vào ảnh thật

Bốn mốc `anh-*` có thêm `tanAnh`, là trạng thái giống ảnh nhất: `nhac` rỗng (các cụm đã hạ về chỗ cũ) và một bộ `heSo` riêng. Nên làm theo thứ tự này, `xem.html` cũng làm vậy khi bấm các nút góc ảnh:

1. Mái đang nhấc, máy sà từ `cao-*` xuống `anh-*`. Ba mốc trong nhà có `qua` là điểm lái: bay theo đường Bézier bậc ba từ `cao` qua trung điểm của `cao` và `qua`, qua `qua`, tới `anh` thì máy không xuyên tường hay chạm xà. Bay thẳng thì góc văn phòng bị xuyên tường sau.
2. Máy đứng yên trong phòng thì hạ các cụm về chỗ cũ. Lúc này mái về thành trần đen như ảnh, người xem không thấy nó bay ngang mặt.
3. Trong khoảng 0,9 giây kéo hệ số đèn từ `heSo` sang `tanAnh.heSo`, rồi làm mờ sang ảnh thật.

Bộ hệ số trong `tanAnh` do `nguon/khop_anh.py` dò: vẽ riêng từng nhóm đèn rồi tìm mức cho màu lệch ảnh ít nhất. Đối chiếu ở `so-sanh/doi-anh-*.jpg`, bên trái là ảnh, bên phải là khối 3D.

### Chỗ khác ảnh, biết trước

Chia ảnh thành ô nhỏ rồi dò độ lệch từng ô với hình dựng lúc mái khép: trung vị 0,4% bề ngang ở quán và văn phòng, 0,9% ở tầng trên, 1,2% ở sân. Mép tường, mép bàn, cửa đo tay đều dưới 3%, trừ ba chỗ:

- `anh-van-phong`: chân tường hành lang nhìn qua vách kính thấp hơn ảnh 3,7 tới 4,6%. Trong ảnh hành lang sâu khoảng 5 m, còn mặt bằng chỉ cho 2,2 m.
- `anh-tren`: đường dầm phía trên vách kính lệch 4,0%.
- `anh-san`: mép dưới cổng lưới xanh thấp hơn ảnh 4,6%.

Hai chỗ khác nội dung vì mặt bằng không giống ảnh:

- `anh-san`: nhìn xuyên kính vào quán thấy tường băng ghế và vòm cam, không phải tivi, vì mặt bằng đặt sân ở cạnh dài của quán.
- `anh-van-phong`: qua cửa lưới xanh thấy vườn và nền trời, còn trong ảnh là sân đầy đèn vàng.

### Làm khác đề bài

- Tường trong bên trái quán ở Y = 4,72 (đề bài 4,5), đo từ ảnh mới khớp được băng ghế và bàn.
- Tường tầng trên cao tới Z = 6,4, hộp cầu thang tới 7,78 để đủ chỗ cho cầu thang thép như ảnh. Vế thang trên áp sát tường nên rộng 1,7 m.
- Giàn thép kéo tới X = 3 để che cả bàn ăn như ảnh, và có vân như gỗ sơn cam nâu.
- Hành lang có trần đen hạ thấp, dải gạch trên cửa, một tủ kỹ thuật cánh gỗ hẹp và một bình phong trắng đứng trước cổng lưới, đều để khớp phần nhìn qua vách kính ở `anh-van-phong`.
- Bản đồ ánh sáng 1,58 cm một điểm cho sàn và tường (đề bài khoảng 1,4 cm), vì cả nhà cùng nằm trên một tấm 2048. Đất quanh nhà khoảng 5,6 cm.
- Khung kính, xà, chân bàn, bậc thang chia đoạn 40 tới 80 cm thay vì 25 cm, vì ánh sáng ở đó đổi chậm; nhờ vậy `dinh.bin` không vượt ngân sách. Chỗ nào nội suy sai nhiều thì đã tự chia thêm đỉnh (xem dưới). Mặt bàn, sàn, tường lớn nằm ở lưới `mat` nên bóng vẫn nét.
- Trong 14 ảnh bề mặt, `la.webp` và `bien.webp` là tấm ghép nhiều hình nhỏ (lá, biển, tranh, bìa sách, màn hình) nên không lặp liền mép; mười hai tấm còn lại lặp được.

## Bản xem trước (khối xám)

`preview/` có sáu hình: 1 toàn nhà, 2–5 là khối xám chồng nửa trong suốt lên đúng ảnh thật ở mốc của ảnh đó, 6 là phòng chiếu.

Máy quay của bốn ảnh được giải bằng bình phương tối thiểu từ các điểm đo trên ảnh (góc tường, mép trần, mép bàn, ray kính, thảm tròn):

| Mốc | Mắt (m) | Hướng (từ +Y sang +X) | Chúc | Góc ngang | Lệch lớn nhất lúc giải máy |
|---|---|---|---|---|---|
| anh-cafe | −7,43; 1,51; 1,57 | 89,1° | −5,8° | 73,1° | 1,0% |
| anh-van-phong | 6,27; 7,20; 1,43 | 178,4° | −4,2° | 90,6° | 1,5% |
| anh-tren | 3,10; 4,27; 4,71 | 87,1° | −6,4° | 85,8° | 2,0% |
| anh-san | −0,60; −10,38; 1,70 | 0,2° | 0,2° | 75,8° | 4,6% (cổng lưới), còn lại dưới 2,5% |

## Cách dựng lại

```
python3 -m venv may && . may/bin/activate
pip install bpy numpy pillow scipy pyoidn
cd nguon
python -W ignore phong.py nuong xuat ve      # nướng, xuất out-phong/, dựng hình Cycles đối chiếu
python so_sanh.py ../out-phong <thư mục tạm>/phong
```

### Ánh sáng ở lưới `dinh` được tính thế nào

- Mỗi mặt được lấy mẫu cách nhau khoảng 9 cm. `min_sang.py` tìm giá trị ở từng đỉnh sao cho phép nội suy của card đồ hoạ ra gần các mẫu nhất, có chặn trên dưới để không sinh vệt đen cạnh bóng đèn.
- Sau đó chia thêm tối đa 1.200 đỉnh ở những chỗ còn sai nhiều nhất khi nhìn từ mười mốc.
- Mặt nào bị mái đóng áp sát thì tối đen lúc nướng (mặt trên khung kính, đầu xà chạm mép mái). Các mặt đó, và mặt quay vào trong nhà của khung kính, lấy ánh sáng lúc mái đã nhấc.
- Khe hở: `va_lung.py` bắn tia từ 91 góc nhìn (các mốc, dọc đường bay, quanh nhà lúc đóng, mở, nhấc nửa chừng) để tìm mặt nào lộ lưng, ví dụ lòng cốc, chụp đèn hở đầu, vành ghế. Danh sách nằm ở `mat-lung.json`; lúc dựng, các tam giác đó được thêm một lớp quay lưng. Phòng chiếu cũng vậy: `va_lung.py phong`, 33 góc nhìn, ghi `mat-lung-phong.json`.
- `khe_ho.py ../out-nha <thư mục tạm>` dò tiếp ngay trên hình trình duyệt vẽ ra: nền tô hồng tím, mọi vật tô đen, chỗ nào lộ nền thành vệt mảnh là có khe. Dòng `SAT` là khe thật, dòng `xuyen` thường là khoảng trống giữa các thanh khung. Lúc xuất, mỗi miếng `mat` được nới mép tối đa 3 mm để hai miếng giáp nhau gối lên nhau; mép nào nới ra sẽ thò khỏi mặt ngoài của miếng bên cạnh thì giữ nguyên (phòng chiếu chỉ nới 1,2 mm, `C.noi` trong `phong.py`). Phần còn lại trong danh sách là khoảng trống thật giữa xà, song, cành cây.

### Hình so sánh ở các mốc nhấc mái

Sân, vỏ ngoài và mái nướng lúc nhà đóng kín, còn trong nhà nướng lúc mái đã nhấc, nên không có một cảnh Cycles nào giống hệt. `nha.py ve` vì vậy dựng hai hình rồi ghép: phần ngoài trời lấy từ hình mà mái vẫn đổ bóng nhưng ẩn với máy quay, phần trong nhà lấy từ hình đã bỏ mái. Đường ghép theo mặt nào nướng ở cấu hình nào.

Ngôi nhà, cũng trong `nguon/`:

```
export TAM=<thư mục tạm>
python -W ignore be_mat_nha.py ../out-nha                    # 14 ảnh bề mặt
SM=64 SD=160 THEM=1200 python -W ignore nha.py nuong xuat    # nướng 7 nhóm đèn, xuất out-nha/
cp ../xem.mau.html ../out-nha/xem.html
python khop_anh.py ../out-nha $TAM/khop giai                 # dò mức đèn theo ảnh, ghi khop-anh.json
THEM=1200 python -W ignore nha.py xuat ve                    # đưa mức đèn vào canh.json, dựng hình Cycles
python so_sanh.py ../out-nha $TAM/nha
python khop_anh.py ../out-nha $TAM/khop doi
```

`nuong` lưu kết quả thô từng nhóm đèn vào thư mục tạm (biến `TAM`), nên `xuat` chạy lại được mà không phải nướng lại. Đổi hình vài món thì chạy `nha.py bu xuat`: chỉ món nào đổi trong lưới `dinh` mới nướng lại, hết 3 tới 15 phút tuỳ số món. Chỉ đổi đèn của một nhóm thì `NHOM=den-nha CH=B nha.py nuong` nướng lại riêng nhóm đó ở một cấu hình. Thêm hay bớt đồ thì chạy `va_lung.py` trước để dò lại khe hở. Món trong lưới `mat` đổi chỗ nhưng không đổi cỡ thì thêm `MAT="tên-món"`; đổi cỡ thì bản đồ xếp lại nên phải nướng lại từ đầu. Máy 4 nhân không card đồ hoạ nướng phòng chiếu hết khoảng 14 phút, ngôi nhà khoảng 50 phút.
