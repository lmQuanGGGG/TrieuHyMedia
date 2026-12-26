# Phòng dựng phim: ghi chú bàn giao

Cảnh cho trang khoá học làm phim: phòng dựng phim ban đêm, một màn hình lớn trên bàn, máy đi từ cả căn phòng tới lúc màn hình phủ kín khung. Mọi khối, mọi vân gỗ gạch vải và mọi trang giấy đều sinh bằng mã trong `ma/`, dựng bằng Blender Cycles. Không dùng công cụ AI tạo ảnh, không tải vật liệu ngoài. Ảnh thật chỉ có hai chỗ, đều của công ty: sân vườn ngoài cửa (`public/hy-garden/front-yard.jpg`, làm tối và mờ nhẹ) và nét chì trên sáu tờ phân cảnh (tách nét từ ảnh hậu trường trong kho mã).

**Tình trạng: đủ bộ.** 12 góc ngang 2240×1400, 7 góc dọc 1080×1920, 12 hình bù 1280×960, mỗi góc hai lớp, tất cả đã là bản nét (9 MB cả bộ). `check.py` khớp 3/3 góc giữa mốc, 12/12 hình bù.

## Tệp giao

| Tệp | Nội dung |
| --- | --- |
| `out/mesh.bin`, `out/scene.json` | khối đã dựng hình |
| `out/views/d-00-a.webp`, `d-00-b.webp` … `d-11-b.webp` | 12 mốc ngang, mỗi mốc hai lớp ánh sáng |
| `out/views/m-00-a.webp` … `m-06-b.webp` | 7 mốc dọc |
| `out/views/fill-*-a.webp`, `fill-*-b.webp` | hình bù chỗ khuất, góc ngang 88 độ |
| `out/views.json` | mắt, điểm nhìn, cỡ, tiến độ, hai lớp của từng hình |
| `out/check.py`, `out/check/` | phép thử khối khớp hình và ba góc thử giữa mốc |
| `preview/` | năm góc cỡ nhỏ, đã cộng hai lớp với phim xám 0,35 |
| `xem/index.html` | trang xem thử: cuộn là đi hết đường máy, WebGL2 thuần, đọc thẳng `out/`. Shader trong đó là phần nên chép sang trang thật |
| `ma/` | mã dựng cảnh, vật liệu, dựng hình, xuất khối |

`views.json` ghi hình nào đã có (`ready`) và cỡ hiện tại (`size`). `p` là tiến độ cuộn của mốc; hình bù không nằm trên đường máy nên `p` là `null`.

## Cộng hai lớp và phim trên màn hình

```
sang = giai(a) / exposure[0] + phim * giai(b) / exposure[1]
mau  = cong(sang)
```

- `cong` là đường cong trong yêu cầu; `giai` là nghịch đảo của nó: `q = y^2,2`, `A = 2,51 - 2,43q`, `B = 0,03 - 0,59q`, `C = -0,14q`, `c = (-B + căn(B² - 4AC)) / (2A)`. Có sẵn trong `out/check.py` (hàm `cong`, `giai`).
- `phim` là màu trung bình của khung phim đang chiếu, tuyến tính, 0 tới 1. Lớp b ứng với màn hình trắng có độ chói đúng 1,0 (`"screen": 1.0`), nên phim vẽ lên nút `tv` cũng để nguyên thang 0 tới 1 rồi qua cùng đường cong là khớp với ánh hắt trên bàn.
- Mức sáng định sẵn là cộng thẳng như trên, không nhân thêm. Muốn cả cảnh sáng hay tối hơn thì nhân `sang` trước khi qua đường cong.
- Hai mức phơi chỉ để tệp 8 bit đủ bậc ở chỗ tối: lớp a ghi ở 1,5, lớp b ghi ở 2,0.
- Trong lớp b, mặt màn hình trắng nhưng dải 2 điểm ảnh sát mép đã được hạ về mức của khung đen (mép tính từ bốn góc `corners` nên thẳng). Nhờ vậy lúc chiếu hình lên khối, khung máy không ăn lẹm màu trắng thành một viền sáng. Lớp a vẫn có phản chiếu nhẹ trên kính đen: cộng nó vào phim thì màn hình ra chất kính.

## Chỗ đặt chữ

Đo trên hình đã cộng hai lớp với phim xám 0,35, chữ trắng:

- Khung ngang, 38% bên trái: từ mép trên xuống tới nửa khung (mốc 01 tới 09) nền là nan gỗ và gạch tối, tương phản trung bình 8 tới 14 : 1, không cần lớp phủ. Từ khoảng 65% chiều cao trở xuống là mặt bàn với kịch bản và phân cảnh trắng: đặt chữ ở đó thì phải có lớp phủ tối, hoặc tránh. Mốc 07 và 08 giấy lên cao hơn, chữ nên dừng ở nửa khung.
- Khung dọc, 40% bên dưới: thảm và cạnh bàn, trung bình 5 tới 12 : 1. Dải 60 tới 75% chiều cao có giấy, núm xoay sáng ở mốc 02, 05, 06 nên cần một lớp phủ tối nhẹ; từ 80% trở xuống thì yên hẳn.
- Phim sáng hay tối gần như không đổi độ sáng ở vùng chữ, trừ mốc 10 và 11 là lúc màn hình đã lấn hết khung.

## Chiếu hình lên khối

`xem/index.html` là bản chạy được của toàn bộ cách chiếu, đã đo với hình Cycles dựng thật ở ba góc giữa mốc. Mở bằng cách đứng ở gốc kho mã rồi chạy lệnh dưới, vào `http://localhost:8000/renders/phong-dung-phim/xem/` (thêm `?bo=m` để xem khung dọc):

```bash
python3 -m http.server 8000
```

Phần đáng chép là hai hàm `xet()` và `them()` trong shader. `out/check.py` dùng đúng luật ấy. Có năm điều làm nên khác biệt:

1. **Trộn hai mốc kề nhau theo tiến độ cuộn.** Đang ở giữa mốc `i` và `i+1` với `s = (p - p_i) / (p_{i+1} - p_i)` thì trọng số là `1 - s` và `s`; điểm nào cả hai không thấy (trung bình 0,6% khung hình) thì lấy các mốc khác, cuối cùng mới tới hình bù. Đứng đúng mốc sẽ ra đúng hình đã dựng, và lúc đổi cặp màu không nhảy (đo tại mọi mốc: 0% điểm ảnh lệch quá 12/255). Nếu chọn hai hình gần nhất theo khoảng cách thì dọc đường ngang có 12 lần đổi cặp, mỗi lần tới 2% điểm ảnh nhảy quá 12/255, dễ thành chớp nhẹ trên mặt bóng.
2. **So độ sâu với đúng mặt phẳng của điểm đang xét**, đừng nới một khoảng cố định. Giấy chỉ nằm cao hơn mặt bàn 1 tới 6 mm, nới 4 mm thì chỗ bàn khuất dưới giấy vẫn bị tính là thấy và ăn màu trắng của giấy, thành hàng chấm dọc mép. Pháp tuyến lấy từ `dFdx`, `dFdy` của vị trí; trên một mặt phẳng thì 1/z biến thiên đều theo điểm ảnh nên biết được độ sâu đúng ở từng điểm quanh đó. Nới 3 mm cộng 0,5 mm mỗi mét là vừa.
3. **Dời chỗ lấy màu ở đường bao.** Màu ngay tại đường bao đã lẫn hai vật. Đọc độ sâu ở điểm giữa và bốn điểm chéo, điểm nào không cùng mặt phẳng thì dời chỗ lấy màu ra xa nó, nhiều nhất 2,5 điểm ảnh. Không làm thì khi máy đi sẽ hiện một nét ma chạy quanh loa, tai nghe, núm xoay.
4. **Giảm dần trọng số ở dải 10% sát mép khung của hình nguồn**, nếu không mặt bàn bóng sẽ hiện một vệt thẳng nơi hình nguồn hết.
5. **Vị trí phải nội suy kiểu `centroid`** khi bật khử răng cưa, nếu không điểm ở mép văng ra ngoài tam giác và lấy nhầm màu.

Số đo trên trình duyệt, khung 1120×700, ba góc giữa mốc. "Thô" là phần điểm ảnh lệch gắt so với xung quanh, chính là chấm và răng cưa mắt nhìn thấy:

| Cách | Lệch màu trên 255 | Thô |
| --- | --- | --- |
| Nới 4 mm, lấy ô 3×3 | 3,3 / 3,2 / 4,4 | 2,1 / 1,7 / 1,9% |
| Luật trên, hình nguyên cỡ | 3,0 / 2,9 / 4,0 | 1,1 / 0,8 / 1,2% |
| Luật trên, hình nguyên cỡ, vẽ gấp đôi rồi thu | 2,9 / 2,9 / 4,0 | 1,0 / 0,7 / 1,1% |
| Luật trên, hình nạp ở bề ngang 1600 | 3,1 / 3,0 / 4,1 | 1,4 / 1,0 / 1,3% |
| Luật trên, hình nạp ở bề ngang 1120 | 3,3 / 3,2 / 4,3 | 2,0 / 1,6 / 1,7% |

Phần lệch màu còn lại là vệt bóng của đèn trên mặt bàn, nó đổi theo chỗ đứng nên trộn hai góc không thể ra đúng góc thứ ba; nó mềm và chuyển đều nên không lộ.

- **Bản đồ sâu** vẽ một lần lúc nạp, từ chính `mesh.bin`, cùng cỡ với hình nguồn. Nửa cỡ thì mép dày lên gấp đôi.
- **Bộ nhớ.** Nạp cả bộ `d` nguyên cỡ kèm mipmap là khoảng 400 MB bộ nhớ đồ hoạ, bản đồ sâu thêm 150 MB, hình bù 160 MB. Trang thật nên chỉ giữ ba, bốn mốc quanh chỗ đang cuộn ở nguyên cỡ và nạp hình bù nửa cỡ; hoặc nạp cả bộ ở bề ngang 1120, khoảng 100 MB. Thử nhanh bằng `?co=1120`.
- **Kẽ nối li ti** giữa hai món có thể không hình nào thấy (trung bình 0,005% khung hình). Hàm `ke()` lấy màu ngay trước nó trong mốc kề, nhờ vậy dọc cả hai đường máy không còn điểm đen nào.
- Hình bù chỉ nên dùng ở điểm không có hình `d` (hoặc `m`) nào thấy.
- **Mốc cuối theo tỉ lệ khung.** Đứng đúng mốc 11 thì khung 16:9 trở lên bị màn hình phủ kín; khung 16:10 còn hở 4 mm viền nhôm ở mép trên và mép dưới. Muốn kín ở mọi tỉ lệ rộng trên cao `r` thì cho mắt tiến thêm ở đoạn cuối, tới `Y = 0,72 - min(1; 0,5625 r) / (2 tan 31°)`: ở 16:10 là −0,029, tức thêm 1 cm.
- **Chỗ hơi mềm.** Lúc máy tiến nhanh ở khung dọc (tiến độ 0,05 tới 0,18), phần sát mép khung phải lấy từ mốc đứng xa nên trên màn hình 2x chỉ nét chừng một nửa. Cứ để đoạn này trôi nhanh, đừng cho chữ hay điểm dừng nào giữ máy ở giữa hai mốc. Khung ngang không có đoạn nào như vậy.

## Quy ước

- Mét. X sang phải, Y vào trong, Z lên. Khối giữ nguyên hệ trục này, không xoay sang Y-up. Dùng three.js thì đặt `camera.up = (0, 0, 1)` hoặc bọc cả cảnh trong một nhóm xoay −90 độ quanh X.
- `mesh.bin`: vị trí uint16 ×3 theo hộp `min`..`max` của từng lưới, mỗi khối dữ liệu canh theo bội số 4 byte; chỉ số u16 hoặc u32; little endian. `matrix` xếp theo cột.
- `kind`: `static`, `glass` (kính cửa, không vẽ), `tv` (mặt màn hình, `corners` là bốn góc theo mét: trên trái, trên phải, dưới phải, dưới trái).
- Nút `num` là núm xoay, gốc toạ độ nằm giữa đáy núm, trục xoay là Z của nút: muốn núm quay theo cuộn thì xoay quanh trục ấy. Mặt núm là nhôm phay vòng đồng tâm nên quay vẫn hợp ánh sáng, chỉ có hõm ngón tay là đi theo.
- Ảnh gốc ở góc trên trái, điểm ảnh (i, j) phủ từ i tới i+1. Máy là lỗ kim, không méo, không tối góc, không xoá phông, không nhoè.
- Lá cây và giấy là mặt một lớp: vẽ cả hai mặt, đừng loại mặt sau.

## Tự quyết

- **Đèn bàn** cao 1,2 m tính từ sàn tới chao để rọi trọn xấp kịch bản và không che màn hình; giấy kịch bản pha xám hơn giấy phân cảnh vì nằm ngay dưới chao, nhờ vậy vẫn đọc ra dòng chữ máy đánh.
- **Ghế** đặt ở X −1,86, Y −0,66, xoay lưng về phía máy: ở góc đầu nó đứng thành khối tối bên trái, từ mốc 02 trở đi không vướng đường máy.
- **Đèn trần** là bốn đầu rọi trên hai thanh ray, rất yếu, cùng một mảng sáng dịu phía sau máy: đêm nhưng vẫn nhìn rõ từng món. Mảng sáng này không được soi vào mặt kính màn hình và kính cửa (light linking), nếu không kính sẽ hiện một hình chữ nhật trắng.
- **Chữ trên giấy**: kịch bản là lời thoại tự viết, chữ máy đánh; bảng lắp dựng ghi nhãn tiếng Việt, số viết phấn. Không tên hiệu nào trên đồ vật. Mọi chữ, vạch khắc, gờ khía, đường chỉ may, ren lưới dưới 4 mm chỉ có trong hình.
- **Gạch và sàn**: hình dựng từng viên gạch có mạch lõm, từng thanh sàn vát mép; khối xuất là mặt phẳng thay thế nằm giữa mặt gạch và đáy mạch, lệch xa nhất 3,6 mm. Tường, sàn, trần chờm qua cạnh nhau 2 cm (phần chờm luôn khuất), nên lúc vẽ lại khối không lọt chấm li ti nào ở góc phòng: đếm 50 khung dọc hai đường máy ra 0 điểm.
- **Khối giản lược**: mỗi món được rút gọn tới mức thưa nhất mà mặt vẫn lệch dưới 0,3 mm (đồ trên bàn), 0,8 mm (ghế), 2 mm (bóng đèn ngoài vườn), đo hai chiều với lưới gốc. Vì vậy cả phòng chỉ khoảng 80 nghìn tam giác, `mesh.bin` 0,7 MB.
- **Vườn** là tấm ảnh đặt xa 5 m và hai dây bóng đèn thật treo ở giữa, nên khi máy đi vẫn thấy có chiều sâu. Phòng kính phía xa trong ảnh giữ nguyên đèn và bàn ghế, chỉ xoá bảng tên trên tường và tắt màn hình treo ở đó để không tên hiệu nào lọt vào cảnh.
- **Hình bù** chọn bằng máy (`ma/chon_bu.py`): đi dọc hai đường máy, gom mọi điểm trên khối mà không mốc nào thấy, rồi lần lượt chọn chỗ đặt máy che được nhiều nhất. Ba tấm luôn có: 00 và 02 chúc xuống mặt bàn, 01 đứng ngoài cửa nhìn trọn khu vườn, vì nan cửa che mất những dải vườn hẹp mà không mốc nào nhìn qua được. Riêng tấm 03 chọn lại (`--thay 3`) để nhìn tường gạch thẳng hơn: nhìn quá xiên thì mạch gạch lõm in lên mặt phẳng bị lệch vài điểm ảnh. Không có hình bù thì dọc đường còn hở trung bình 0,17% khung hình (nhiều nhất 0,7%); có hình bù thì còn 0,005% (nhiều nhất 0,1%).
- **Khử hạt** bằng OIDN chạy ngoài Blender, từng lớp đèn một, có lớp màu nền và pháp tuyến đã lọc trước. Bỏ bước lọc trước thì thảm và thớ gỗ bị vuốt nhoè.
- Nhóm đèn tách riêng lúc dựng (đèn bàn, đèn kệ, đèn ray, vườn, sáng dịu, màn hình). Mức góp vào lớp a chỉnh ở đầu `ma/ghep.py`, không phải dựng lại hình.

## Chạy lại

Cần Python 3.11. Máy bốn nhân chạy hai tiến trình cùng lúc với `--luong 2`; thêm `--giu` thì chạy lại chỉ làm phần còn thiếu.

Nét chì trên tờ phân cảnh lấy từ ảnh trong `public/`, kèm ảnh chiều sâu của chúng ở nhánh kệ đồ nghề (`renders/chieu-sau/`). Không có nhánh ấy thì mã vẫn chạy, chỉ là viền ở chỗ vật gần vật xa ít đậm hơn.

```bash
pip install "bpy==4.5.*" numpy pillow scipy opencv-python-headless OpenEXR pyoidn
```

```bash
export TEX=/tmp/phong-tex
```

```bash
python ma/hinh_ve.py $TEX
```

```bash
python ma/xuat.py out
```

```bash
python ma/dung.py --ra /tmp/phong-exr --bo d --co 2240 1400 --mau 40 --giu
```

```bash
python ma/dung.py --ra /tmp/phong-exr --bo m --co 1080 1920 --mau 40 --giu
```

```bash
python ma/dung.py --ra /tmp/phong-exr --bo fill --co 1280 960 --mau 32 --giu
```

```bash
python ma/ghep.py /tmp/phong-exr/[dmf]*.exr --ra out/views
```

```bash
python ma/xuat.py out --chi-views
```

So khối đã xuất với cảnh trong Blender bằng cách bắn tia:

```bash
python ma/kiem_khoi.py out
```

Ba góc giữa mốc, rồi so hình chiếu lên khối với hình thật:

```bash
python ma/dung.py --ra /tmp/phong-exr --bo that --co 1120 700 --mau 48
```

```bash
python ma/ghep.py /tmp/phong-exr/that-*.exr --ra out/check
```

```bash
python out/check.py
```
