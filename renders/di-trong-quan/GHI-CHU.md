# Đi trong quán Hỷ Garden: ghi chú bàn giao

Một cú máy liền không cắt: sân vườn, xuyên kính vào quán, dọc bàn dài, qua cửa gỗ và hành lang vào văn phòng TRIEU HY MEDIA, rồi nâng thẳng lên xuyên sàn tầng trên. Toàn bộ là khối dựng bằng Python, ánh sáng tính bằng Cycles (Blender), không dùng công cụ AI tạo ảnh. Kích thước và màu lấy từ bốn ảnh thật `public/hy-garden/front-yard.jpg`, `coffee-workspace.jpg`, `trieu-hy-office.jpg`, `upstairs-workspace.jpg`.

**Tình trạng:** khối đã chốt (233.304 tam giác, `mesh.bin` 2,03 MB, trong đó 0,39 MB là màu dự phòng), không đổi nữa. Hình đang ra theo đợt, `views.json` ghi hình nào đã có (`ready`) và cỡ hiện tại (`size`).

- [x] Khối, vật liệu, ánh sáng, đường máy đã bắn tia kiểm tra
- [x] Đợt 1: 16 hình ngang, đã lên thẳng 2240×1400
- [x] Đợt 2: 16 hình dọc, đã lên thẳng 1080×1920
- [x] Đợt 3: 20 hình bù 1280×960
- [ ] Đợt 4: lượt dựng thứ hai cộng vào cho mịn, đè cùng tên cùng cỡ

## Tệp giao

| Tệp | Nội dung |
| --- | --- |
| `out/views/d-00.webp` … `d-15.webp` | 16 mốc khung ngang, góc ngang 76 độ |
| `out/views/m-00.webp` … `m-15.webp` | 16 mốc khung dọc, góc ngang 50 độ |
| `out/views/fill-00.webp` … `fill-19.webp` | hình bù chỗ khuất, góc ngang 88 độ |
| `out/mesh.bin`, `out/scene.json` | khối đã dựng hình |
| `out/views.json` | mắt, điểm nhìn, góc, cỡ, tiến độ từng hình; mức phơi sáng; đường máy |
| `out/check.py`, `out/check/` | phép thử khối khớp hình |
| `preview/` | 6 góc cỡ nhỏ của bản dựng đầu, chỉ để xem hướng đi, không phải hình giao |
| `nguon/` | mã dựng cảnh, vật liệu, dựng hình, xuất khối |

## Quy ước cho trang

- Mét. X sang phải, Y vào trong, Z lên. Dùng three.js thì đặt `camera.up = (0, 0, 1)` hoặc bọc cả cảnh trong một nhóm xoay −90 độ quanh X.
- `mesh.bin`: vị trí uint16 ×3 theo hộp `min`..`max` từng lưới, mỗi khối dữ liệu canh theo bội số 4 byte; chỉ số u16 hoặc u32; little endian. `matrix` xếp theo cột. Tên và bố cục trường giống `renders/ke-do-nghe/out/scene.json`.
- `p` trong `views.json`: với bộ `d` và `m` là tiến độ của mốc; với `fill` là tiến độ gần chỗ đặt máy nhất, dùng để biết nên tải hình bù nào trước, không dùng để tính trọng số.
- `kind`: `static`; `glass` là kính trong (trang không vẽ, hình đã chứa sẵn phần phản chiếu); riêng vách kính mặt tiền tầng trên (`kinh-tren`) là `static`, vì từ sân chỉ thấy trời soi trên kính, bỏ đi thì hình in lên đồ phía sau và vỡ mảng; `tv` là màn hình trong quán, kèm `corners` trên trái, trên phải, dưới phải, dưới trái.
- Vòm trời là một nút `static` tên `troi`, bán kính 70 m: đặt `far` của máy quay từ 150 m. Máy có lúc cách vật chỉ 12 cm, nên `near` 0,05 m trở xuống.
- **Vẽ cả hai mặt** (`side: DoubleSide`). Lá cây, chụp đèn, vải là mặt một lớp, và những tam giác không góc nào nhìn thấy đã được bỏ khỏi khối.
- Ảnh gốc ở góc trên trái, điểm ảnh (i, j) phủ từ i tới i+1. Máy là lỗ kim, không méo, không viền tối, không loé, không nhoè.
- Mã hoá màu như đề bài: `y = clamp((c*(2.51*c+0.03))/(c*(2.43*c+0.59)+0.14), 0, 1) ** (1/2.2)` trên từng kênh, `c` là màu tuyến tính nhân `exposure` ghi trong `views.json`.

### Lấy màu cho mỗi điểm

Các hàm `nhin_thay`, `lay_tu_hinh` và `mau_dinh` trong `out/check.py` là bản mẫu, chép sang mã tô bóng được. Một hình dùng được cho điểm P khi P nằm trong khung và không bị che (P bị che khi xa hơn chỗ xa nhất trong ô 3×3 của bản đồ độ sâu quá 6 mm cộng 2 phần nghìn khoảng cách), cộng thêm:

- **Cùng mặt:** mắt của hình và mắt người xem ở cùng phía mặt phẳng của P (so dấu của `dot(n, mắt − P)`, `n` lấy từ đạo hàm vị trí). Thiếu điều kiện này thì màn hình máy tính dính màu nắp lưng, trong chụp đèn dính màu ngoài, vì các món đó chỉ dày vài mm.
- **Sạch mép:** trong ô 3×3 quanh điểm ảnh đó của hình không có vật nào gần máy hơn P. Thiếu điều kiện này thì viền ghế, viền lá để lại vệt mảnh trên mặt bàn và sàn. Điểm không sạch chỉ còn trọng số 0,0001.
- **Mềm dần ở mép:** trọng số giảm về 0 trong 5% sát mép khung, và giảm theo số điểm bị che trong 16 điểm quanh đó (hai vòng, bán kính 0,7% và 1,5% bề rộng hình). Nhờ vậy chỗ chuyển từ hình này sang hình kia không thành đường ranh, nhất là trên mặt bóng như cánh cửa gỗ và sàn bê tông.

Trọng số theo tiến độ: `((nhỏ nhất + 0,004) / (|Δp| + 0,004))³`, lấy 4 hình cùng bộ gần nhất. Đứng đúng mốc thì ra y như hình; lúc cuộn, màu đổi trơn, không giật ở giữa hai mốc như khi chỉ lấy hai hình. Hình bù góp với hệ số 0,03, nên chỉ lộ ra ở chỗ hình chính không thấy. Chọn hình bù theo `p`, lấy 8 tấm gần nhất. Đừng chọn theo khoảng cách đường chim bay: đứng ở văn phòng sẽ vớ phải hình bù của tầng trên, phần trống ở p = 0,60 tăng từ 0,6% lên 2,2%. Chỗ nào vẫn trống thì hỏi các hình còn lại, cuối cùng mới chịu lấy màu của mặt bên kia (chỉ còn vài chiếc lá).

**Bộ nhớ và số ảnh nạp cùng lúc.** 4 hình chính cộng 8 hình bù, mỗi hình kèm bản đồ độ sâu, là 24 ảnh, vượt mức 16 mà nhiều máy cho một lần tô. Gộp theo cỡ vào mảng ảnh (`sampler2DArray`) thì chỉ còn 4: hình chính, hình bù và hai mảng độ sâu. Mỗi hình ngang chiếm 12,5 MB bộ nhớ đồ hoạ, hình dọc 8,3 MB, hình bù 4,9 MB, nên chỉ giữ những hình quanh `p` đang đứng. Máy yếu lấy 2 hình chính và 4 hình bù là đủ: phần trống tăng thêm chừng 0,3% khung, đã có màu dự phòng lo.

**Màu dự phòng.** Sau tất cả các hình vẫn còn chừng nửa phần trăm khung là chỗ không hình nào chụp được: khe sau lá, gầm ghế, mép tường khuất. Mỗi lưới trong `scene.json` có thêm trường `color`: chỗ bắt đầu trong `mesh.bin` của 3 byte đỏ, lục, lam cho từng đỉnh, theo đúng thứ tự đỉnh, đã mã hoá y như hình. Nạp thành một thuộc tính đỉnh nữa (`new BufferAttribute(new Uint8Array(buf, color, vertices * 3), 3, true)`), rồi luôn trộn với một trọng số nền rất nhỏ, khỏi cần rẽ nhánh:

```
màu = (tổng(trọng số × màu hình) + n × màu đỉnh) / (tổng trọng số + n)
n = 0,00005 cho mọi vật; n = 0,02 cho nút `troi`
```

Điểm nào hình thấy rõ thì không đổi. Điểm chỉ thấy sát mép vật khác thì hết vệt viền (viền lá in lên trời là lỗi dễ thấy nhất). Điểm không hình nào thấy thì ra màu tường, màu lá thay vì vệt đen. Hai số trên đo từ sáu góc dựng thật, là mức cho sai số thấp nhất. Trang nào không cần thì bỏ qua trường này, phần vị trí và chỉ số vẫn y như kệ đồ nghề.

### Chữ đè lên hình

Ở các mốc dừng, góc dưới trái khung ngang (rộng 36%, cao 34%) và 40% dưới khung dọc là sàn, thảm hoặc mặt bàn. Tương phản trung bình với chữ trắng từ 4,4 tới 7,6; riêng mốc 06 ngang nằm trên sàn gạch bông có ô trắng nên chỉ 4,0 (ô sáng nhất 1,6). Nên lót dưới chữ một lớp chuyển tối nhẹ từ góc, nhất là ở mốc 06; hình không tối sẵn chỗ này, vì tối sẵn thì lộ vệt khi chiếu sang mốc bên cạnh.

## Đường máy

`views.json` có mục `path`: `keys` và `keys_m` là 16 mốc của hai khung, `samples.d` và `samples.m` là 201 điểm `[p, mắt x y z, nhìn x y z]` đã nối sẵn bằng đường cong đơn điệu từng trục (PCHIP): đi qua đúng mọi mốc, trơn, không vọt quá mốc. Lấy thẳng `samples` rồi nội suy tuyến tính là đi đúng đường đã bắn tia kiểm tra.

Đã đo khoảng cách tới mọi vật ở 601 điểm mỗi đường (`nguon/kiem_duong.py`): không vật nào trong bán kính 12 cm, trừ mặt kính sau mốc 04 và sàn tầng trên giữa mốc 12 và 13 như đề bài.

Mốc khung ngang khác đề bài:

- 02: mắt (0; −6,05; 1,62) thay vì (−0,05; −6,4; 1,62). Ở chỗ cũ nệm ghế sofa lọt đúng vào góc chữ dưới bên trái.
- 12: mắt x 3,72 thay vì 3,45, và 13: mắt x 3,60 thay vì 3,30. Lùi khỏi vách kính X=3,40 cho đủ 12 cm khi máy nâng lên.

Khung dọc cùng 16 tiến độ, tự lùi 0,6 tới 1,2 m ở chỗ lùi được, máy chúc xuống 6 tới 12 độ để chủ thể nằm ở 60% trên. Mốc 02 không lùi: lùi thì ghế và bàn ngoài sân rơi vào vùng chữ. Lúc xuyên kính, máy đi giữa hai nan cửa ở X≈−2,02.

## Tự quyết

- **Đồ dời so với ảnh thật:** vài ghế quanh bàn dài, một ghế mây tầng trên được dời 20 tới 40 cm, một ghế mây bên trái tầng trên bỏ hẳn, để đường máy thông và góc chữ ở các mốc dừng là mặt phẳng yên.
- **Khối giao nhẹ hơn khối dựng:** giảm lưới tới khi lệch tối đa 2,4 tới 3,6 mm (đo hai chiều), rồi bỏ những tam giác không lọt vào khung nào. Phép thử bỏ khuất đứng ở mọi hình và 101 chỗ dọc mỗi đường, xê dịch 15 cm, khung rộng hơn hình thật (đủ cho màn 4:3 và điện thoại 9:20). Máy của trang nhích theo chuột trong 15 cm thì vẫn đủ khối.
- **Nét mảnh chỉ có trong hình:** chữ, logo, dây tóc bóng đèn, viền và đường may, phím máy tính, sợi mây đan (khối giao là một tấm phẳng đúng chỗ).
- **Giàn gỗ sau chừa ô cho cây:** kèo trái đặt giữa hai thân cây, mái để trống hai ô, nên ba thân cây vươn lên khuất sau giàn như `front-yard.jpg`.
- **Lá cây trong hình mịn hơn lá trong khối:** cây ngoài sân, cây góc phòng và dây leo dựng hình bằng lá mép bầu, phiến cong; khối giao giữ đúng chiếc lá ấy ở dạng gập thô, lệch nhiều nhất 3,3 mm.
- **Cây đứng góc tường ngả về phía thoáng**, lá trong chậu gác lên miệng chậu: mã tự xoay và dựng từng tàu lá tới khi không còn cắt qua tường, tủ hay thành chậu (`ne`, `gac_vanh`, `vat_vanh` trong `nguon/cay.py`).
- **Ánh sáng:** khoảng 18:30, trời xanh thẫm, mọi đèn bật, 2700 tới 3000 K. Đèn trong quán hơi trắng hơn văn phòng và tầng trên, vì gạch bông và tường ở `coffee-workspace.jpg` gần trung tính. Trong nhà có thêm vài đèn tấm mềm áp trần, không thấy trong hình, để chỗ tối vẫn nhìn rõ. Kính và màn hình bỏ qua chấm phản chiếu của bóng đèn, vì chấm đó dính vào trần và tường khi chiếu hình lên khối; phản chiếu của căn phòng trên kính vẫn có.
- **Hình ngoài sân ấm hơn mắt thường một chút**, theo đúng `front-yard.jpg`.
- **Nệm ngoài sân** dùng vải lanh be riêng (`vai-san`), không dùng chung vải ghế kem trong quán: dưới đèn sân vải kem ngả vàng chanh, còn trong `front-yard.jpg` nệm là màu be.
- **Đèn cây góc cầu thang tầng trên** không rọi vào dầm thang, để dầm thang giữ khối đen như `upstairs-workspace.jpg`; vầng sáng ấm vẫn đổ xuống tường và hai ghế xanh.
- **Logo COCO và khung hình ứng dụng** trên màn hình lấy từ ảnh có sẵn trong `public/`. Chữ trên bìa sách, áp phích, bảng phân cảnh vẽ bằng mã.
- **Hình bù chọn bằng máy** (`nguon/chon_bu.py`): đứng ở 61 chỗ dọc mỗi đường, gom những mặt không hình nào thấy (tính cả màn cao hơn hình: máy tính bảng 4:3, điện thoại 9:20), rồi lần lượt chọn chỗ đặt máy gỡ được nhiều nhất. Đo lại phần riêng của từng tấm, tấm nào gần như không gánh gì thì đổi chỗ (`--thay`).

## Chạy lại

Cần Python 3.13, `pip install bpy numpy pillow scipy opencv-python-headless`. Máy 4 nhân thì chạy hai tiến trình cùng lúc với `--luong 2`; hai tiến trình tự chia việc với nhau qua tệp khoá `.dang` trong kho (tiến trình bị ngắt giữa chừng thì xoá tệp khoá của nó rồi chạy lại). Mỗi tiến trình ở cỡ 2240×1400 ăn tới 4,4 GB bộ nhớ, máy 16 GB đừng chạy quá ba.

```bash
export TEX=/tmp/tex
```

```bash
cd renders/di-trong-quan/nguon && python ve_be_mat.py $TEX && python hinh_in.py $TEX
```

```bash
python kiem_duong.py d && python kiem_duong.py m
```

Rà lỗi khối mà mắt dễ bỏ qua (mặt ngược bị tính thành đen, cây ngoài sân đâm xuyên tường, mặt trùng), chạy sau `xuat.py /tmp/tho`:

```bash
python soat_khoi.py /tmp/tho
```

```bash
python xuat.py /tmp/tho && python chon_bu.py /tmp/tho 20 && python tia_khuat.py /tmp/tho ../out
```

Dựng hình. `--kho` giữ kết quả từng lượt; chạy lại với `--hat` khác thì các lượt được cộng dồn, hình mịn dần:

```bash
python dung.py --ra ../out/views --kho /tmp/kho --bo d --so 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 --co 2240 1400 --mau 28 --hat 1 --luong 2
```

```bash
python xuat.py ../out --chi-views && python mau_du_phong.py ../out && python ../out/check.py --hinh
```

Sửa nhỏ thì không phải dựng lại cả bộ. `va.py` dựng lại một ô rồi ghép vào kho; `ghi_lai.py` mã hoá lại từ kho ra cỡ tuỳ ý:

```bash
python va.py /tmp/kho 1 14 2 d-11:735,445,1435,830 && python ghi_lai.py /tmp/kho ../out/views 2240 1400 d-11
```

Chỉ đổi màu vài đèn thì ghi màu cũ vào `cu` của đèn đó (xem `den.py`), rồi dựng riêng phần chênh. Ánh sáng cộng được, nên hình cũ cộng phần chênh đúng bằng hình dưới đèn mới (thử ở mốc 06: lệch dưới 1/255), nhanh gấp bốn:

```bash
python dung.py --ra ../out/views --kho /tmp/kho --bo d --so 6 --mau 4 --hat 1 --luong 2 --chenh
```
