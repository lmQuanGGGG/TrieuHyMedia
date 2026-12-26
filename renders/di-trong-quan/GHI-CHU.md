# Đi trong quán Hỷ Garden: ghi chú bàn giao

Một cú máy liền không cắt: sân vườn, xuyên kính vào quán, dọc bàn dài, qua cửa gỗ và hành lang vào văn phòng TRIEU HY MEDIA, rồi nâng thẳng lên xuyên sàn tầng trên. Toàn bộ là khối dựng bằng Python, ánh sáng tính bằng Cycles (Blender), không dùng công cụ AI tạo ảnh. Kích thước và màu lấy từ bốn ảnh thật `public/hy-garden/front-yard.jpg`, `coffee-workspace.jpg`, `trieu-hy-office.jpg`, `upstairs-workspace.jpg`.

**Tình trạng:** xong, mọi tệp là bản cuối. Khối 258.716 tam giác, `mesh.bin` 2,28 MB, trong đó 0,42 MB là màu dự phòng. Đủ 52 hình, `views.json` ghi cỡ (`size`) từng hình.

- [x] Khối, vật liệu, ánh sáng, đường máy đã bắn tia kiểm tra
- [x] Đợt 1: 16 hình ngang, đã lên thẳng 2240×1400
- [x] Đợt 2: 16 hình dọc, đã lên thẳng 1080×1920
- [x] Đợt 3: 20 hình bù 1280×960
- [x] Đợt 4: lượt dựng thứ hai đã cộng vào cả bộ ngang và bộ dọc, đè cùng tên cùng cỡ

## Tệp giao

| Tệp | Nội dung |
| --- | --- |
| `out/views/d-00.webp` … `d-15.webp` | 16 mốc khung ngang, góc ngang 76 độ |
| `out/views/m-00.webp` … `m-15.webp` | 16 mốc khung dọc, góc ngang 50 độ |
| `out/views/fill-00.webp` … `fill-19.webp` | hình bù chỗ khuất, góc ngang 88 độ. Tấm 02 đứng sát sàn tầng trên 22 cm (p = 0,78) cho lúc máy vừa xuyên sàn. Tấm 08 và 12 đứng ngay trước cửa gỗ (p = 0,55), một tấm nhìn thẳng cho má khung và cánh cửa, một tấm cúi xuống ngưỡng cửa: lúc máy lách qua, các mốc hai bên chỉ thấy những mặt này gần như song song với tia nhìn. Tấm 19 dựng với mặt bàn văn phòng bớt bóng (`--mo go-oc-cho`): bóng đèn soi thẳng xuống máy ở tấm này không thuộc góc nhìn nào của đường máy, để nguyên thì in thành vệt trắng quanh chậu dương xỉ. Mười hai tấm (01, 04, 05, 06, 09, 10, 13, 15, 16, 17, 18, 19) đã cân màu theo hình chính quanh nó, lý do ở mục Tự quyết |
| `out/mesh.bin`, `out/scene.json` | khối đã dựng hình |
| `out/views.json` | mắt, điểm nhìn, góc, cỡ, tiến độ từng hình; mức phơi sáng; đường máy |
| `out/check.py`, `out/check/` | phép thử khối khớp hình |
| `preview/` | 6 góc cỡ nhỏ của bản dựng đầu, chỉ để xem hướng đi, không phải hình giao |
| `nguon/` | mã dựng cảnh, vật liệu, dựng hình, xuất khối |

## Quy ước cho trang

- Mét. X sang phải, Y vào trong, Z lên. Dùng three.js thì đặt `camera.up = (0, 0, 1)` hoặc bọc cả cảnh trong một nhóm xoay −90 độ quanh X.
- `mesh.bin`: vị trí uint16 ×3 theo hộp `min`..`max` từng lưới, mỗi khối dữ liệu canh theo bội số 4 byte; chỉ số u16 hoặc u32; little endian. `matrix` xếp theo cột. Tên và bố cục trường giống `renders/ke-do-nghe/out/scene.json`.
- `p` trong `views.json`: với bộ `d` và `m` là tiến độ của mốc; với `fill` là tiến độ gần chỗ đặt máy nhất, dùng để chọn, xếp thứ tự và tải trước hình bù.
- `kind`: `static`; `glass` là kính trong (trang không vẽ, hình đã chứa sẵn phần phản chiếu); riêng vách kính mặt tiền tầng trên (`kinh-tren`) là `static`, vì từ sân chỉ thấy trời soi trên kính, bỏ đi thì hình in lên đồ phía sau và vỡ mảng; `tv` là màn hình trong quán, kèm `corners` trên trái, trên phải, dưới phải, dưới trái.
- Vòm trời là một nút `static` tên `troi`, bán kính 70 m: đặt `far` của máy quay từ 150 m. Máy có lúc cách vật chỉ 12 cm, nên `near` 0,05 m trở xuống.
- **Vẽ cả hai mặt** (`side: DoubleSide`). Lá cây, vải là mặt một lớp, và những tam giác không góc nào nhìn thấy đã được bỏ khỏi khối.
- Ảnh gốc ở góc trên trái, điểm ảnh (i, j) phủ từ i tới i+1. Máy là lỗ kim, không méo, không viền tối, không loé, không nhoè.
- Mã hoá màu như đề bài: `y = clamp((c*(2.51*c+0.03))/(c*(2.43*c+0.59)+0.14), 0, 1) ** (1/2.2)` trên từng kênh, `c` là màu tuyến tính nhân `exposure` ghi trong `views.json`.

### Lấy màu cho mỗi điểm

Các hàm `nhin_thay` (gồm `mep_khuat` và `mep_khung`), `lay_tu_hinh` và `mau_dinh` trong `out/check.py` là bản mẫu, chép sang mã tô bóng được. Một hình dùng được cho điểm P khi P nằm trong khung và không bị che (P bị che khi xa hơn chỗ xa nhất trong ô 3×3 của bản đồ độ sâu quá 6 mm cộng 2 phần nghìn khoảng cách), cộng thêm:

- **Cùng mặt:** mắt của hình và mắt người xem ở cùng phía mặt phẳng của P (so dấu của `dot(n, mắt − P)`, `n` lấy từ đạo hàm vị trí). Thiếu điều kiện này thì màn hình máy tính dính màu nắp lưng, trong chụp đèn dính màu ngoài, vì các món đó chỉ dày vài mm.
- **Sạch mép:** trong ô 3×3 quanh điểm ảnh đó của hình không có vật nào gần máy hơn P. Thiếu điều kiện này thì viền ghế, viền lá để lại vệt mảnh trên mặt bàn và sàn. Điểm không sạch chỉ còn trọng số 0,00001 (hằng `MEP`), thấp hơn hẳn màu dự phòng bên dưới; để ngang nhau thì viền lá in thành vệt xanh trên tường phía sau. Luật này cũng nhẹ dần khi đứng gần mốc, xem mục kế.
- **Mềm dần ở mép:** đặt `r` = quãng cách từ mắt người xem tới mắt của hình, chia 0,3 m, chặn ở 1. Trọng số là `mép khung × mép khuất ^ r`.
  - Mép khuất giảm theo số điểm bị che trong 16 điểm quanh đó (hai vòng, bán kính 0,7% và 1,5% bề rộng hình), không xuống dưới 0,02.
  - Mép khung mềm 3% bề ngang khi `r` = 0, 15% khi `r` = 1. Để hẹp thì chỗ hết khung lộ thành đường thẳng trên sàn gỗ, sàn bê tông và cánh cửa, vì bóng đèn soi trong hai hình không cùng chỗ.
  - Đứng đúng mốc thì `r` = 0: điểm nào hình thấy cũng đúng, kể cả sát mép vật, nên hiện y như hình. Vẫn giữ mép khuất mềm ở đây thì quanh lá, quanh lưng ghế hiện một viền mờ lấy từ hình khác.
- **Độ rõ:** nhân thêm `min(r_hình / (0,7 × r_mắt), 1)²`, trong đó `r = |dot(n, q)| / |q|³`, `q` là véc tơ từ P tới mắt (của hình, hoặc của người xem). `r` tỉ lệ với số điểm ảnh mà mẩu mặt quanh P chiếm trong khung. Hình nào nhìn mặt đó xiên hơn hay xa hơn người xem quá nhiều thì nhường chỗ. Riêng hình bù nhìn gần thẳng vào mặt thì giữ ít nhất 0,1 (`bang_ro`): vừa lên khỏi sàn tầng trên, mắt cách sàn vài cm, không hình nào rõ bằng, thà vân gỗ mờ đi còn hơn một mảng màu trơn. Thiếu hệ số này thì lúc lách qua cửa, má khung cửa lấy màu từ hình chỉ thấy nó xiên 5 độ và ra mảng trắng nhoè.

Trọng số theo tiến độ: `((nhỏ nhất + 0,004) / (|Δp| + 0,004))³`, lấy 4 hình cùng bộ gần nhất, hình thứ ba và thứ tư nhân thêm 0,3 vì chỉ đỡ phía sau hai hình hai bên. Đứng đúng mốc thì ra y như hình; lúc cuộn, màu đổi trơn, không giật ở giữa hai mốc như khi chỉ lấy hai hình. Hình bù góp với hệ số 0,4 chia cho bình phương thứ tự gần (1, 4, 9…), và chỉ ở những điểm mà tổng trọng số của hình chính dưới 0,5, nên chỉ lộ ra ở chỗ hình chính không thấy hoặc thấy quá yếu. Chọn hình bù theo `p`, lấy 8 tấm gần nhất. Đừng chọn theo khoảng cách đường chim bay: đứng ở văn phòng sẽ vớ phải hình bù của tầng trên, chỗ trống nhiều lên hẳn. Chỗ nào vẫn trống thì hỏi các hình còn lại, cuối cùng mới chịu lấy màu của mặt bên kia (chỉ còn vài chiếc lá).

**Tính sẵn mép khuất.** `mep_khuat` đọc 25 điểm độ sâu cho mỗi hình; 12 hình mỗi điểm ảnh thì quá nặng cho điện thoại. Nó chỉ tuỳ hình, không tuỳ người xem, nên tính một lần lúc nạp: vẽ khối từ máy của hình để có bản đồ độ sâu, rồi vẽ thêm một lượt, ghi `mep_khuat` của mặt hiện ra ở từng điểm ảnh vào một ảnh một kênh 8 bit. Lúc vẽ khung hình, mỗi hình chỉ còn đọc ba điểm: độ sâu, mép khuất, màu. Khi đó P bị che nếu xa hơn độ sâu ở đúng điểm ảnh ấy quá 6 mm + 2 phần nghìn khoảng cách + 0,75 × `nghieng` (biến trong `mep_khuat`, cho mặt xiên). Ảnh 8 bit không ghi nổi `MEP`, nên quy ước giá trị 0 nghĩa là 0,00001. Đo ở 51 góc dựng thật, cách này trung bình chỉ lệch thêm 0,02/255 so với tính đủ. Độ sâu nên giữ 24 hoặc 32 bit; 16 bit thì sai số lớn hơn dung sai ở xa.

**Bộ nhớ và số ảnh nạp cùng lúc.** 4 hình chính cộng 8 hình bù, mỗi hình kèm độ sâu và mép khuất, là 36 ảnh, vượt mức 16 mà nhiều máy cho một lần tô. Gộp theo cỡ vào mảng ảnh (`sampler2DArray`) thì chỉ còn 6: màu, độ sâu, mép khuất, mỗi thứ hai mảng cho hình chính và hình bù. Mỗi hình ngang chiếm 12,5 MB bộ nhớ đồ hoạ, hình dọc 8,3 MB, hình bù 4,9 MB, nên chỉ giữ những hình quanh `p` đang đứng. Máy yếu thì bớt hình chính trước, giữ hình bù. Phần khung không hình nào thấy, trung bình dọc cả đường:

| Hình nạp | Khung ngang | Khung dọc |
| --- | --- | --- |
| 4 chính, 8 bù (nên dùng) | 0,7% | 0,5% |
| 2 chính, 8 bù | 0,9% | 0,6% |
| 4 chính, 4 bù | 1,3% | 0,9% |
| 2 chính, 4 bù | 1,9% | 1,2% |

Nạp đủ 8 hình bù thì chỗ trống đông nhất chỉ 2,6% khung, ở p = 0,05 khung ngang: những khe li ti giữa tán lá ngoài sân, màu dự phòng lo phần này. Chỉ nạp 4 hình bù thì quanh p = 0,60 có lúc trống tới 9%.

**Màu dự phòng.** Sau tất cả các hình vẫn còn chừng nửa phần trăm khung là chỗ không hình nào chụp được: khe sau lá, gầm ghế, mép tường khuất. Mỗi lưới trong `scene.json` có thêm trường `color`: chỗ bắt đầu trong `mesh.bin` của 3 byte đỏ, lục, lam cho từng đỉnh, theo đúng thứ tự đỉnh, đã mã hoá y như hình. Nạp thành một thuộc tính đỉnh nữa (`new BufferAttribute(new Uint8Array(buf, color, vertices * 3), 3, true)`), rồi luôn trộn với một trọng số nền rất nhỏ, khỏi cần rẽ nhánh:

```
màu = (tổng(trọng số × màu hình) + n × màu đỉnh) / (tổng trọng số + n)
n = trường `nen` của nút trong scene.json, không có thì 0,0001
```

Điểm nào hình thấy rõ thì không đổi. Điểm chỉ thấy sát mép vật khác thì hết vệt viền (viền lá in lên trời là lỗi dễ thấy nhất). Điểm không hình nào thấy thì ra màu tường, màu lá thay vì vệt đen. Vòm trời mang `nen` 0,02 vì chỉ là dải màu trơn. Các chụp đèn mang `nen` 0,2: thành đèn dày hơn 1 mm nên bản đồ độ sâu hay nhìn nhầm mặt đen ngoài với lòng trắng, mà lòng đèn thì trơn một màu, màu đỉnh đủ dùng. Mức 0,0001, hệ số 0,4 của hình bù và các con số ở phần trên chọn bằng cách đo với 51 góc dựng thật rải dọc hai đường; xê dịch gấp đôi hay một nửa thì kết quả gần như không đổi. Mặt sàn, thảm, tường, trần rộng đã chia nhỏ (sàn và thảm 20 tới 25 cm, tường khoảng 50 cm) để màu ở đỉnh bám được bóng đổ quanh chân ghế và các ô màu của thảm. Trang nào không cần thì bỏ qua trường này, phần vị trí và chỉ số vẫn y như kệ đồ nghề.

### Lúc xuyên sàn tầng trên

Bản sàn dày 10 cm, từ Z = 3,20 (trần văn phòng) tới Z = 3,30 (mặt sàn trên). Mắt nằm trong lớp này từ p = 0,767 tới 0,771. Ở đó không có hình nào, khối chỉ còn hai mặt phẳng trơn, và ngay sau đó mặt phẳng `near` cắt mất phần sàn sát máy. Nên hạ sáng cả khung theo độ cao mắt, như máy quay đi xuyên một lớp sàn thật:

```
sáng = smoothstep(0, 1, (|z mắt − 3,25| − 0,05) / 0,07)     nhân vào màu cuối, chỉ khi p từ 0,74 tới 0,80
```

Tối hẳn khi mắt nằm trong lớp sàn, sáng đủ khi cách trần hoặc sàn quá 7 cm. Cả đoạn dài 1% tiến độ (p từ 0,765 tới 0,774), cuộn qua thấy như một cái chớp.

### Kết quả phép thử khớp

`python out/check.py --hinh` dựng lại khung người xem thấy ở sáu góc nằm giữa hai mốc rồi so với hình Cycles dựng thật ở đúng góc đó. Hình so nằm trong `out/check/so-*.webp`: dựng thật, chiếu lên khối, phần lệch (càng đậm càng lệch). Kết quả với bộ tệp đang giao, tính trên cả khung kể cả chỗ dùng màu dự phòng: khớp 6/6, xê dịch giữa 0,09 điểm ảnh.

| Góc | Chỗ đứng | Hình phủ | Xê dịch giữa (điểm ảnh) | Lệch màu giữa (/255) | Điểm lệch hơn 24/255 |
| --- | --- | --- | --- | --- | --- |
| ngang p = 0,130 | sân vườn | 98,4% | 0,08 | 3,1 | 3,1% |
| ngang p = 0,425 | góc cà phê | 99,3% | 0,10 | 2,5 | 4,3% |
| ngang p = 0,645 | cửa văn phòng | 99,7% | 0,10 | 2,5 | 1,6% |
| ngang p = 0,930 | tầng trên | 99,4% | 0,06 | 2,0 | 1,3% |
| dọc p = 0,200 | sân vườn | 99,9% | 0,07 | 2,8 | 1,0% |
| dọc p = 0,360 | góc cà phê | 99,8% | 0,17 | 2,7 | 2,3% |

Đo rộng hơn, lệch trung bình trên cả khung (/255):

| Chỗ đứng | Số góc | Khung ngang | Khung dọc |
| --- | --- | --- | --- |
| đúng mốc (sai số do nén và thu nhỏ hình) | 32 | 1,8 | 1,6 |
| sát 5 mốc dừng, cách 0,008 tới 0,015 tiến độ | 18 | 4,6 | 3,8 |
| giữa hai mốc, rải dọc cả đường, kể cả sáu góc trên | 33 | 5,1 | 5,3 |

Lệch nhiều nhất là lúc lách qua cửa gỗ (p từ 0,55 tới 0,60), 8 tới 9/255, vì máy đi sát khung cửa và vệt đèn trên gỗ, trên sàn bê tông chạy theo mắt.

Phần lệch còn lại là bản chất của cách chiếu hình: vệt sáng soi trên mặt bàn, sàn bóng và kính không chạy theo mắt mà chuyển dần từ hình này sang hình kia. Dễ thấy nhất là ô cửa kính bên phải quán quanh p = 0,43: bóng màn hình soi trong kính hiện ở chỗ hơi khác.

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
- **Khối giao nhẹ hơn khối dựng:** giảm lưới tới khi lệch tối đa 2,4 tới 3,6 mm (đo hai chiều), riêng chụp đèn 0,5 mm vì thành mỏng, rồi bỏ những tam giác không lọt vào khung nào. Phép thử bỏ khuất đứng ở mọi hình và 101 chỗ dọc mỗi đường, xê dịch 15 cm, khung rộng hơn hình thật (đủ cho màn 4:3 và điện thoại 9:20). Máy của trang nhích theo chuột trong 15 cm thì vẫn đủ khối.
- **Nét mảnh chỉ có trong hình:** chữ, logo, dây tóc bóng đèn, viền và đường may, phím máy tính, sợi mây đan (khối giao là một tấm phẳng đúng chỗ).
- **Giàn gỗ sau chừa ô cho cây:** kèo trái đặt giữa hai thân cây, mái để trống hai ô, nên ba thân cây vươn lên khuất sau giàn như `front-yard.jpg`.
- **Lá cây trong hình mịn hơn lá trong khối:** cây ngoài sân, cây góc phòng và dây leo dựng hình bằng lá mép bầu, phiến cong; khối giao giữ đúng chiếc lá ấy ở dạng gập thô, lệch nhiều nhất 3,3 mm.
- **Cây đứng góc tường ngả về phía thoáng**, lá trong chậu gác lên miệng chậu: mã tự xoay và dựng từng tàu lá tới khi không còn cắt qua tường, tủ hay thành chậu (`ne`, `gac_vanh`, `vat_vanh` trong `nguon/cay.py`).
- **Ánh sáng:** khoảng 18:30, trời xanh thẫm, mọi đèn bật, 2700 tới 3000 K. Đèn trong quán hơi trắng hơn văn phòng và tầng trên, vì gạch bông và tường ở `coffee-workspace.jpg` gần trung tính. Trong nhà có thêm vài đèn tấm mềm áp trần, không thấy trong hình, để chỗ tối vẫn nhìn rõ. Kính và màn hình bỏ qua chấm phản chiếu của bóng đèn, vì chấm đó dính vào trần và tường khi chiếu hình lên khối; phản chiếu của căn phòng trên kính vẫn có.
- **Hình ngoài sân ấm hơn mắt thường một chút**, theo đúng `front-yard.jpg`.
- **Sàn bê tông hành lang** mài mờ hơn sàn gạch: đèn văn phòng soi thành vệt mềm, không thành hai đốm trắng. Vệt gắt thì khi cuộn thấy hai cặp đốm chồng nhau, vì mỗi hình ghi đốm ở một chỗ.
- **Nệm ngoài sân** dùng vải lanh be riêng (`vai-san`), không dùng chung vải ghế kem trong quán: dưới đèn sân vải kem ngả vàng chanh, còn trong `front-yard.jpg` nệm là màu be.
- **Đèn cây góc cầu thang tầng trên** không rọi vào dầm thang, để dầm thang giữ khối đen như `upstairs-workspace.jpg`; vầng sáng ấm vẫn đổ xuống tường và hai ghế xanh.
- **Logo COCO và khung hình ứng dụng** trên màn hình lấy từ ảnh có sẵn trong `public/`. Chữ trên bìa sách, áp phích, bảng phân cảnh vẽ bằng mã.
- **Hình bù cân màu theo hình chính** (`nguon/can_mau.py`): cùng một mặt bàn nhìn từ góc khác thì vệt đèn nằm chỗ khác, nên mảng bàn vừa lộ ra sau chậu cây lấy từ hình bù hiện thành bóng ma hình lá. Mã đo phần lệch màu ở chỗ cả hai hình cùng thấy, làm mượt trên từng mặt phẳng rồi cộng vào hình bù; vân và bóng đổ giữ nguyên. Đo từng tấm ở 51 góc dựng thật, chỉ cân 12 tấm có lợi. Ba tấm 02, 08, 12 đứng ngay trên đường máy nên vốn đã đúng ánh sáng, cân thì hỏng.
- **Hình bù chọn bằng máy** (`nguon/chon_bu.py`): đứng ở 61 chỗ dọc mỗi đường, gom những mặt không hình nào thấy (tính cả màn cao hơn hình: máy tính bảng 4:3, điện thoại 9:20), rồi lần lượt chọn chỗ đặt máy gỡ được nhiều nhất. Đo lại phần riêng của từng tấm, tấm nào gần như không gánh gì thì đổi chỗ (`--thay`). Bốn tấm 02, 08, 12, 19 đặt bằng tay sau khi đo với các góc dựng thật dọc hai đường, đúng những chỗ còn lệch nhiều.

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
python xuat.py ../out --chi-views && python can_mau.py /tmp/kho ../out fill-01 fill-04 fill-05:.86 fill-06 fill-09 fill-10 fill-13 fill-15:.39:trong fill-16:.39 fill-17 fill-18:.39 fill-19
```

```bash
python mau_du_phong.py ../out && python ../out/check.py --hinh
```

Sửa nhỏ thì không phải dựng lại cả bộ. `va.py` dựng lại một ô rồi ghép vào kho; `ghi_lai.py` mã hoá lại từ kho ra cỡ tuỳ ý:

```bash
python va.py /tmp/kho 1 14 2 d-11:735,445,1435,830 && python ghi_lai.py /tmp/kho ../out/views 2240 1400 d-11
```

Chỉ đổi màu vài đèn thì ghi màu cũ vào `cu` của đèn đó (xem `den.py`), rồi dựng riêng phần chênh. Ánh sáng cộng được, nên hình cũ cộng phần chênh đúng bằng hình dưới đèn mới (thử ở mốc 06: lệch dưới 1/255), nhanh gấp bốn:

```bash
python dung.py --ra ../out/views --kho /tmp/kho --bo d --so 6 --mau 4 --hat 1 --luong 2 --chenh
```
