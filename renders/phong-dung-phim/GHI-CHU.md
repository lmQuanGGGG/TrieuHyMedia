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

## Quy ước

- Mét. X sang phải, Y vào trong, Z lên. Khối giữ nguyên hệ trục này, không xoay sang Y-up. Dùng three.js thì đặt `camera.up = (0, 0, 1)` hoặc bọc cả cảnh trong một nhóm xoay −90 độ quanh X.
- `mesh.bin`: vị trí uint16 ×3 theo hộp `min`..`max` của từng lưới, mỗi khối dữ liệu canh theo bội số 4 byte; chỉ số u16 hoặc u32; little endian. `matrix` xếp theo cột.
- `kind`: `static`, `glass` (kính cửa, không vẽ), `tv` (mặt màn hình, `corners` là bốn góc theo mét: trên trái, trên phải, dưới phải, dưới trái).
- Nút `num` là núm xoay, gốc toạ độ nằm giữa đáy núm, trục xoay là Z của nút: muốn núm quay theo cuộn thì xoay quanh trục ấy. Mặt núm là nhôm phay vòng đồng tâm nên quay vẫn hợp ánh sáng, chỉ có hõm ngón tay là đi theo.
- Ảnh gốc ở góc trên trái, điểm ảnh (i, j) phủ từ i tới i+1. Máy là lỗ kim, không méo, không tối góc, không xoá phông, không nhoè.
- **Nên trộn hai mốc kề nhau theo tiến độ cuộn.** Đang ở giữa mốc `i` và `i+1` với `s = (p - p_i) / (p_{i+1} - p_i)` thì trọng số là `1 - s` và `s`; điểm nào cả hai không thấy (trung bình 0,6% khung hình) thì lấy hai mốc gần nhất khác, cuối cùng mới tới hình bù. Đứng đúng mốc sẽ ra y hệt hình đã dựng, và lúc đổi cặp màu không nhảy (đo tại mọi mốc: 0% điểm ảnh lệch quá 12/255). Còn nếu cứ chọn hai hình gần nhất theo khoảng cách thì dọc đường ngang có 12 lần đổi cặp, mỗi lần tới 2% điểm ảnh nhảy quá 12/255, dễ thành chớp nhẹ trên mặt bóng. Nếu vẫn muốn theo khoảng cách thì nhân mỗi trọng số với `1 - d/d3`, `d3` là khoảng cách tới hình thứ ba nhìn thấy điểm ấy.
- `check.py` lấy màu từ hai hình gần nhất nhìn thấy điểm, trọng số tỉ lệ nghịch với khoảng cách; ở chính giữa hai mốc thì hai cách trộn cho kết quả như nhau. So độ sâu thì nới 4 mm và lấy chỗ xa nhất trong ô 3×3 điểm quanh đó để mép vật không bị coi là khuất.
- **Bỏ màu dính mép.** Điểm nền nằm ngay cạnh mép một vật gần hơn thì điểm ảnh ở đó đã lẫn màu của vật ấy; lấy nguyên thì khi máy đi sẽ hiện một nét mảnh như bóng ma chạy quanh loa, tai nghe, núm xoay, và quầng quanh bóng đèn ngoài vườn. Cách chữa: trong ô 3×3 điểm quanh nó của bộ đệm sâu, nếu chỗ gần nhất gần hơn điểm đang xét quá `0,02 + 0,01 z` mét thì nhân trọng số với 0,002 và không tính là một trong hai hình. Vết ma biến mất, lệch màu giảm chừng 5%.
- Hình bù chỉ nên dùng ở điểm không có hình `d` (hoặc `m`) nào thấy.
- Lá cây và giấy là mặt một lớp: vẽ cả hai mặt, đừng loại mặt sau.

## Tự quyết

- **Đèn bàn** cao 1,2 m tính từ sàn tới chao để rọi trọn xấp kịch bản và không che màn hình; giấy kịch bản pha xám hơn giấy phân cảnh vì nằm ngay dưới chao, nhờ vậy vẫn đọc ra dòng chữ máy đánh.
- **Ghế** đặt ở X −1,86, Y −0,66, xoay lưng về phía máy: ở góc đầu nó đứng thành khối tối bên trái, từ mốc 02 trở đi không vướng đường máy.
- **Đèn trần** là bốn đầu rọi trên hai thanh ray, rất yếu, cùng một mảng sáng dịu phía sau máy: đêm nhưng vẫn nhìn rõ từng món. Mảng sáng này không được soi vào mặt kính màn hình và kính cửa (light linking), nếu không kính sẽ hiện một hình chữ nhật trắng.
- **Chữ trên giấy**: kịch bản là lời thoại tự viết, chữ máy đánh; bảng lắp dựng ghi nhãn tiếng Việt, số viết phấn. Không tên hiệu nào trên đồ vật. Mọi chữ, vạch khắc, gờ khía, đường chỉ may, ren lưới dưới 4 mm chỉ có trong hình.
- **Gạch và sàn**: hình dựng từng viên gạch có mạch lõm, từng thanh sàn vát mép; khối xuất là mặt phẳng thay thế nằm giữa mặt gạch và đáy mạch, lệch xa nhất 3,6 mm. Tường, sàn, trần chờm qua cạnh nhau 2 cm (phần chờm luôn khuất), nên lúc vẽ lại khối không lọt chấm li ti nào ở góc phòng: đếm 50 khung dọc hai đường máy ra 0 điểm.
- **Khối giản lược**: mỗi món được rút gọn tới mức thưa nhất mà mặt vẫn lệch dưới 0,3 mm (đồ trên bàn), 0,8 mm (ghế), 2 mm (bóng đèn ngoài vườn), đo hai chiều với lưới gốc. Vì vậy cả phòng chỉ khoảng 80 nghìn tam giác, `mesh.bin` 0,7 MB.
- **Vườn** là tấm ảnh đặt xa 5 m và hai dây bóng đèn thật treo ở giữa, nên khi máy đi vẫn thấy có chiều sâu. Phòng kính phía xa trong ảnh giữ nguyên đèn và bàn ghế, chỉ xoá bảng tên trên tường và tắt màn hình treo ở đó để không tên hiệu nào lọt vào cảnh.
- **Hình bù** chọn bằng máy (`ma/chon_bu.py`): đi dọc hai đường máy, gom mọi điểm trên khối mà không mốc nào thấy, rồi lần lượt chọn chỗ đặt máy che được nhiều nhất. Ba tấm luôn có: 00 và 02 chúc xuống mặt bàn, 01 đứng ngoài cửa nhìn trọn khu vườn, vì nan cửa che mất những dải vườn hẹp mà không mốc nào nhìn qua được. Riêng tấm 03 chọn lại (`--thay 3`) để nhìn tường gạch thẳng hơn: nhìn quá xiên thì mạch gạch lõm in lên mặt phẳng bị lệch vài điểm ảnh. Không có hình bù thì dọc đường còn hở trung bình 0,15% khung hình (nhiều nhất 0,7%); có hình bù thì còn 0,003% (nhiều nhất 0,05%).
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
