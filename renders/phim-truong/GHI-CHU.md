# Phim trường nhỏ cho trang tuyển cộng tác viên: ghi chú bàn giao

Một phim trường nhỏ đang chuẩn bị quay, dựng hoàn toàn bằng mã (Blender chạy từ Python, Cycles). Không dùng công cụ AI tạo ảnh, không có ảnh chụp thật, không người, không thương hiệu có thật.

**Tình trạng:** khối và đường máy đã chốt, đủ 12 góc ngang, 12 góc dọc, 12 hình bù. Khung ngang đang được đè bằng bản nét 2240×1400 cùng tên; `out/views.json` ghi cỡ hiện có (`size`), trang cứ đọc ở đó là đúng.

## Tệp giao

| Tệp | Nội dung |
| --- | --- |
| `out/views/d-00-a.webp`, `d-00-b.webp` … `d-11-a.webp` | 12 mốc khung ngang, góc ngang 66 độ |
| `out/views/m-00-a.webp` … `m-11-a.webp` | 12 mốc khung dọc 9:16, góc ngang 48 độ |
| `out/views/fill-00-a.webp` … `fill-11-a.webp` | 12 hình bù 1280×960, góc ngang 88 độ, đủ cả năm đèn |
| `out/views/…-s0.webp` … `…-s5.webp` | hình cộng thêm ở trạng thái đèn khác, để vá chỗ khuất giữa hai mốc (tuỳ chọn, xem mục riêng) |
| `out/views.json` | mắt, điểm nhìn, tiến độ, lớp, cỡ, mức phơi sáng, công thức từng đoạn |
| `out/mesh.bin`, `out/scene.json` | khối: 122 nghìn tam giác, 1,08 MB |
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
- Hình bù `a` luôn đủ cả năm đèn.

## Đi giữa hai mốc: lấy màu từ hình nào

Giữa hai mốc luôn có chỗ hai mốc hai bên không thấy (sau lưng ghế, sau máy quay, sàn sát chân). Lấy thẳng từ mốc khác thì sai đèn: đoạn 08 sang 09 hiện một mảng tối hình cái ghế trên phông. Vì mỗi góc được dựng một lần mà tách riêng sáu nhóm đèn, nên hình của mốc xa vẫn cộng lại được đúng trạng thái đèn của đoạn đang đi. Những hình đó đã cộng sẵn, đặt cạnh lớp a và b:

- `views/d-04-s3.webp` là góc `d-04` ở trạng thái ba đèn đầu đang sáng (`s0` chỉ có ánh nền, `s5` đủ cả năm). Trong `views.json` chúng nằm ở `files` và `extra` của góc đó; `layers` vẫn chỉ gồm a và b như đề. Chúng chỉ lấp chỗ khuất nên lưu nhỏ cho nhẹ máy khách: 1120×700 ở khung ngang, 720×1280 ở khung dọc, ghi ở `extraSize`; cùng khung hình với lớp a nên toạ độ lấy màu không đổi.
- `segments.d[i]` và `segments.m[i]` là công thức của đoạn từ mốc i sang mốc i+1: `use` liệt kê hình và lớp cần cộng, hai mốc hai bên đứng đầu, rồi tới hình vá theo thứ tự đáng dùng. Mọi hình trong một đoạn đều đúng một trạng thái đèn (`lamps`), nên khỏi phải tính chuyện đèn khi trộn.

Phần này không bắt buộc. Chỉ dùng a, b của hai mốc thì trang vẫn chạy, nhưng đoạn 06 sang 07 sẽ hở nhiều vì máy lướt sát lưng máy quay phim, còn đoạn 03 sang 04, 08 sang 09 và 10 lùi về 11 có chỗ hở hoặc nhoè. Theo `segments` thì đoạn nào cũng còn trống không quá 0,2% khung. Mỗi đoạn ghi nhiều nhất 10 hình, xếp theo mức đáng dùng, nên máy yếu có thể chỉ đọc 4 hình đầu.

- `trust` của mỗi góc là **bản đồ độ tin** `views/<góc>-w.webp` (xám, 270 tới 400 điểm bề ngang, cả bộ 190 KB, dùng chung cho mọi lớp của góc đó): trắng là đáng lấy màu, tối dần về mép khung và mép chỗ vật này che vật kia. Có nó thì hình này nhường hình kia dần dần; không có nó thì sàn hiện những mảng sáng mép thẳng ngay chỗ hết khung.

Cách trộn mà `out/check.py` đang dùng (hàm `lay_tu_hinh`, chép sang mã tô bóng được):

1. Với mỗi điểm trên khối, xét từng hình trong `use`. Hình dùng được khi đủ cả ba:
   - điểm nằm trong khung của hình;
   - không bị che: gần hơn chỗ **xa** nhất trong ô 3×3 của bộ đệm sâu, nới thêm `0,004 + 0,0015 z` mét, để mép vật không bị coi là khuất;
   - hình và máy đang nhìn đứng **cùng một phía** của mặt đó: `dot(N, P - mắt_hình) * dot(N, P - mắt_đang_nhìn) > 0`. Phông giấy, lá cây, lá cờ đều mỏng hơn 4 mm nên bộ đệm sâu không phân biệt được hai mặt; thiếu điều này thì tấm chụp sau phông tô mặt lưng tối của giấy lên mặt trước.
2. `nặng = tin * (net * (1 - 0,45 * min(1, góc/60)))² / (góc + 0,3)`.
   - `góc` là số độ lệch giữa hướng máy đang nhìn điểm đó và hướng hình đã chụp nó.
   - `net = max(0,12, smoothstep(0,2, 0,7, x))`, `x` là số điểm hình ứng với một điểm màn hình (đo theo diện tích, có tính mặt nằm nghiêng).
   - `tin = max(exp(-9 * (1 - t)) * min(1, 8 * t), 0,000001, 1 - góc/0,7)`, `t` là giá trị 0 tới 1 trong bản đồ độ tin. Dùng hàm mũ vì hai hình thường nặng chênh nhau mấy lần: nhân thẳng `t` thì hình nặng hơn thắng tới sát mép rồi đổi cái rụp, còn hàm mũ cho dải nhường rộng như nhau dù chênh bao nhiêu.
   - Đứng đúng mốc thì góc bằng 0 nên hình của mốc thắng hẳn, trang hiện y như hình.
3. Chỗ lấy màu lùi khỏi mép vật che. Xét 8 điểm quanh nó, cách 0,25% bề rộng hình; điểm nào trong bộ đệm sâu gần máy hơn quá `0,02 + 0,004 z²` thì phía đó có vật che. Dời chỗ lấy màu đi 1,5 lần trung bình cộng những hướng còn thoáng. Không dời thì màu viền ghế lem thành một nét cam lơ lửng trên phông.
4. Gọi `w0` là độ nặng lớn nhất ở điểm đó. Mỗi hình góp `max(0, nặng - 0,02 * w0)`, rồi chia cho tổng (màu tuyến tính). Hình nào nhẹ dần thì góp dần về 0 nên màu không nhảy bậc. Đã thử "lấy hai hình nặng nhất": chỗ ba hình nặng ngang nhau, vệt đèn trên sàn hiện thành mảng sáng mép cứng.
5. Điểm không hình nào thấy (khe hẹp, dưới 0,2% khung nếu dùng `segments`): tô `fallback.nodes[tên vật]`, cộng những nhóm đèn đang sáng theo thứ tự `fallback.order` (màu tuyến tính, đã nhân mức phơi sáng). Đã đo ở năm chỗ: lấy bừa hình gần nhất mà bỏ qua chuyện bị che thì có chỗ để lại bóng ma cái ghế trên phông, còn màu lót thì khe trông như bóng đổ.

## Mốc máy thật

Nối mốc bằng đường **đơn điệu** (như PCHIP) cho cả mắt lẫn điểm nhìn, hàm `don_dieu` trong `ma/kiem_duong.py`: giữa hai mốc máy không bao giờ vọt ra ngoài hai mốc đó. Catmull-Rom cũng không chạm vật nào nhưng quay lố, đoạn 05 sang 06 lộ một dải tường rộng 6% khung mà không mốc nào thấy. Bản JavaScript cho trang, mỗi trục gọi một lần:

```js
// P: 12 tiến độ, Q: 12 giá trị của một trục, t: tiến độ đang cuộn tới
function donDieu(P, Q, t) {
  const n = P.length, h = [], d = [], m = Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) { h[i] = P[i + 1] - P[i]; d[i] = (Q[i + 1] - Q[i]) / h[i]; }
  for (let i = 1; i < n - 1; i++) if (d[i - 1] * d[i] > 0) {
    const a = 2 * h[i] + h[i - 1], b = h[i] + 2 * h[i - 1];
    m[i] = (a + b) / (a / d[i - 1] + b / d[i]);
  }
  m[0] = d[0]; m[n - 1] = d[n - 2];
  let k = 0; while (k < n - 2 && t > P[k + 1]) k++;
  const s = Math.min(1, Math.max(0, (t - P[k]) / h[k])), s2 = s * s, s3 = s2 * s;
  return (2 * s3 - 3 * s2 + 1) * Q[k] + (s3 - 2 * s2 + s) * h[k] * m[k] + (3 * s2 - 2 * s3) * Q[k + 1] + (s3 - s2) * h[k] * m[k + 1];
}
```

Khoảng cách gần vật nhất dọc đường này: khung ngang 36 cm (lúc 10 lùi về 11), khung dọc 48 cm, đều là cạnh máy quay phim. Nối thẳng hay nối Catmull-Rom cũng đã thử, không chỗ nào dưới 36 cm. Toạ độ chính xác nằm trong `views.json`.

Mốc khác với đề:

| Mốc | Đề | Thật | Vì sao |
| --- | --- | --- | --- |
| 02 | nhìn (−3,3; 1,9; 0,95) | nhìn (−3,65; 1,85; 0,95) | để 38% bên trái là tường và sàn tối |
| 04 | nhìn (0,45; 0,8; 1,18) | nhìn (1,15; 0,8; 1,12) | máy quay sang nửa phải, bên trái là phông tối |
| 06 | (1,6; −1,5; 1,5) nhìn (3,2; 0,4; 0,85) | (1,7; −1,75; 1,5) nhìn (3,0; 0,6; 0,85) | đứng trong bán kính máy quay |
| 07 | (0,6; −1,7; 1,5) | (0,3; −2,35; 1,5) | đường 06 sang 07 trong đề đi xuyên máy quay |

Khung dọc: máy lùi hơn khung ngang và chúi xuống, vật chính nằm quanh 31% chiều cao tính từ trên, phần dưới là sàn. Dựng thẳng cỡ cuối 1080×1920, bỏ bước 900×1600 cho khỏi dựng hai lần.

## Tự quyết

- **Một mức phơi sáng** `E` và một bộ cường độ nhóm đèn `KHUECH` (trong `ma/dung.py`) dùng chung cho mọi hình, mọi lớp.
- **Ánh nền**: hai cửa sổ cao, một nguồn mềm vô hình dọc tường trái giả ánh trời dội, đèn an toàn ấm ở cửa kho sau lưng máy.
- **Đèn 2** gồm đầu đèn thật rọi cả vùng và một nguồn cùng chỗ, cùng hướng chỉ ăn vào máy quay: viền sáng rõ mà vệt sáng trên sàn không gắt, vì chỗ đó trang đặt chữ.
- **Đèn 4** có lưới tổ ong nên sáng gom vào ghế, ít tràn ra sàn.
- **Khối giao** rút gọn từ 590 nghìn tam giác xuống 122 nghìn với sai lệch cho phép 0,7 mm (đồ trên trần 1,1 mm). Đồ lặp lại (lá cây, ghế cong) dùng chung lưới.
- **Chỉ có trong hình**: dấu chữ T, băng keo cũ, chữ và vạch trên máy quay, thẻ nhớ, tua thảm (cao 5 mm so với sàn, dày hơn 4 mm một chút nhưng nằm sát mặt).
- **12 hình bù** chọn bằng máy (`ma/chon_bu.py`): ba tấm đặt sẵn ở sau phông (nhìn dọc khe giữa phông và tường, để vá dải tường lộ dần ở mép phông), sau xe, gầm bàn như đề; chín tấm còn lại lần lượt lấy chỗ làm màn hình tốt lên nhiều nhất dọc cả hai đường máy. Sáu tấm chúc xuống sàn, vì khung dọc nhìn sàn sát chân rất nhiều; hai tấm chụp lưng máy quay phim, chỗ đường máy lướt qua gần nhất (tấm 11 đứng ở (1,15; −2,0; 1,55), sát chỗ máy đi qua lúc 06 sang 07); một tấm nhìn góc trò chuyện và tường trái.
- Sàn mài và kim loại bóng đổi vệt sáng theo góc nhìn, hình chiếu không thể theo kịp hoàn toàn. Độ nhám sàn được giữ cao để vệt đổi chậm.

## Chạy lại

```bash
python3 -m venv ve && ve/bin/pip install bpy numpy pillow scipy opencv-python-headless pyoidn OpenEXR fonttools brotli
```

```bash
export TEX=/tmp/tex EXR=/tmp
```

Chữ khắc trên máy quay phim dùng phông Barlow (giấy phép OFL), lấy từ gói npm `@fontsource/barlow`; `MQ_CHU` trỏ tới chỗ giải nén:

```bash
npm pack @fontsource/barlow && mkdir -p /tmp/barlow && tar xzf fontsource-barlow-*.tgz -C /tmp/barlow
```

```bash
ve/bin/python ma/hoa_tiet.py && MQ_CHU=/tmp/barlow ve/bin/python ma/mq_hoa_tiet.py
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

Chọn lại chỗ đặt hình bù; dựng chúng xong thì tính công thức từng đoạn, rồi cộng những hình vá từ các nhóm đèn đã giữ:

```bash
ve/bin/python ma/chon_bu.py out
```

```bash
ve/bin/python ma/chon_bu.py out --giu-bu
```

```bash
ve/bin/python ma/them.py <thư-mục> out/views
```

Tính lại bản đồ độ tin sau khi đổi khối hoặc đổi mốc, và màu lót từng vật sau khi dựng lại hình:

```bash
ve/bin/python ma/do_tin.py out
```

```bash
ve/bin/python ma/mau_lot.py <thư-mục> out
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
ve/bin/python ma/dung_that.py 0.15 0.50 0.93 m0.585
```

```bash
python out/check.py
```
