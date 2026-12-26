# Bộ hình Blender cho trang chủ (nhánh riêng, chỉ ghi trong `renders/may-quay/`)

Ba bộ: **vào ống kính** (`out/ngang`, `out/doc`, bốn hình nét `out/nghi-*.webp`, toạ độ `out/khung.json`), **cờ-lắp** (`out/clap`), **kính lúp soi phim** (`out/lup*`).
Tất cả dựng bằng Cycles chạy từ Python, không dùng công cụ AI tạo ảnh, không dịch vụ trả phí, không thương hiệu có thật.

## Dùng trên trang

- **Khung ngang** 1600×1000, 96 khung; **khung dọc** 900×1600, 84 khung. Mốc nằm trong `khung.json` → `ngang.moc`, `doc.moc`.
- Dung lượng: bộ ngang 3,7 MB, bộ dọc 2,5 MB, cờ-lắp 0,8 MB, bốn hình nét 0,43 MB, kính lúp 0,13 MB.
- Từ khung dừng trở đi (ngang 052, dọc 046) lỗ khẩu độ có alpha 0: đặt `public/home/team-briefing.jpg` ngay sau hình là thấy đội qua lỗ. Các khung trước đó đặc hoàn toàn.
- Bản dọc tỉ lệ 9:16. Màn cao hơn 9:16 mà phủ kín thì bị cắt đều hai bên; ở khung dừng vòng trước rộng 82% bề ngang nên vẫn lọt trọn trên máy 390×844, máy hẹp hơn nữa mới chạm mép.
- Mỗi khung giải mã ra chừng 6 MB bộ nhớ: trang nên tải đủ tệp nhưng chỉ giải mã sẵn một cửa sổ 20 đến 30 khung quanh chỗ đang xem, nhất là trên điện thoại.
- Tám khung ngay trước khung dừng, chấm ở tâm lá khẩu sáng dần tới đúng màu phần ảnh đội nằm sau lỗ, nên lúc chuyển từ khung đặc sang khung thủng không bị nháy. Màu đó tính theo ảnh phủ kín khung, canh giữa (`object-fit: cover; object-position: center`), đặt sẵn từ khung 052. Đổi sang ảnh khác thì chạy lại `ghep.py` cho các khung 044 tới 051 (dọc 038 tới 045), không phải dựng lại.
- `khung.json`: `lo` là lỗ khẩu độ, `vong` là vòng trước 114 mm, đều theo phần trăm khung. `bi_che: true` là lúc nhìn quá nghiêng, lỗ chưa thấy được, toạ độ chỉ là chỗ ước lượng. Đổi ra điểm ảnh khi hình phủ kín màn W×H: `s = Math.max(W / rong, H / cao)`, `x = W / 2 + (lo.x / 100 - 0.5) * rong * s`, bán kính `lo.r_ngang / 100 * rong * s`.
- `nghi-ngang-1/2.webp` cùng khung 000 và 052, `nghi-doc-1/2.webp` cùng khung 000 và 046, dựng lại ở cỡ lớn (không phóng từ khung nhỏ); đặt chồng lên khi người xem dừng cuộn. Hình 2 cũng thủng lỗ.
- **Cờ-lắp**: `o.json` ghi từng ô theo phần trăm hình, đứng yên ở cả 16 khung. Chữ nên màu phấn (#F4F1EA độ đậm 85 đến 92%), không cần đổ bóng.
- **Kính lúp**: `lup-bong.webp` đặt dưới, `lup.webp` đặt trên, cùng khung nên chồng khít. Phần phóng to nằm giữa hai lớp, cắt tròn theo `lup.json` (tâm 30,05% / 30,05%, bán kính 22,5% bề ngang hình).

## Dựng lại

```bash
pip install bpy numpy pillow scipy opencv-python-headless numba OpenEXR fonttools brotli
```

```bash
cd renders/may-quay/nguon && sh dung_het.sh
```

- `MQ_TAM`: thư mục tệp trung gian (mặc định `renders/may-quay/tam`, không commit, chừng vài GB). `MQ_CHU`: thư mục phông Barlow cho thang số khắc (giấy phép OFL); chưa có thì `dung_het.sh` tự tải từ npm.
- Khung nào có EXR rồi thì bỏ qua, nên dừng giữa chừng chạy lại là đi tiếp. Máy 4 nhân không card đồ hoạ mất khoảng 4 giờ rưỡi cho tất cả: mỗi khung chừng 67 giây (bộ ngang 1 giờ 50, bộ dọc 1 giờ 35), hình nét 20 phút, cờ-lắp 20 phút, kính lúp 7 phút, còn lại là hoạ tiết và ghép. Đã thử từ thư mục trống: hoạ tiết trùng từng điểm ảnh, khung 060 dựng lại lệch bản giao 0,26/255.

## Cách dựng

- `hoa_tiet.py` vẽ mọi hoạ tiết bằng numpy: gỗ óc chó (cắt mô phỏng vòng năm), thang số khắc, hai tờ phân cảnh (12 khuôn hình lọc nét chì từ 12 ảnh thật khác nhau của công ty).
- `canh.py`: phòng là khối hộp khớp phối cảnh ảnh `trieu-hy-office.jpg` (điểm tụ 752,492; tiêu cự ~850 px; trần 3 m), ảnh thật chiếu lên làm phát sáng nên gần xa lệch đúng khi máy đi. Nắng chiều qua khung song, cửa sổ phía người xem lấy từ ảnh đội.
- `may_quay.py`: máy quay tự nghĩ, đúng cỡ đời thật (vòng trước 114 mm, mặt kính 96 mm, thanh 15 mm, răng mô-đun 0,8, 11 lá khẩu).
- `phan_chieu.py`: phản chiếu mặt kính dò tia chính xác qua bốn mặt cầu, tách khỏi lượt chính nên không có hạt và tan dần được ở đoạn đẩy vào.
- `duong_may.py`: đường máy; `dung.py`: lượt chính (EXR); `ghep.py`: ghép, chỉnh màu, ghi WebP; `khung_json.py`: toạ độ lỗ khẩu độ và vòng trước; `mau.py`: một đường cong màu phim cho cả bộ.
- `kiem.py`: tự kiểm đủ tệp, cỡ, dung lượng, lỗ trong suốt đúng chỗ, vùng chữ êm, không cháy, không chớp; `xem_truoc.py`: làm lại `preview/`.
- `clap.py`, `lup.py`: cờ-lắp và kính lúp, mỗi tệp tự lo hình khối, hoạ tiết, ánh sáng, ghép.

## Quyết định đã tự chọn

- **Lỗ khẩu độ thủng thật ngay trong lượt chính** (tấm khoét sau lá khẩu + kính trong suốt), nên mép lỗ, độ mờ và khúc xạ của alpha khớp tuyệt đối với hình; không cần lượt mặt nạ riêng. Alpha sau đó được làm sạch ở bước ghép: trong lỗ đúng 0, ngoài lỗ đúng 255, chỉ dải mép giữ chuyển tiếp mượt.
- **Mép lỗ ở khung dừng hơi mềm** (ngang 3,5 px, dọc 7 px): lúc đó nét đang ở vòng trước, lá khẩu nằm sâu phía trong; nét kéo dần vào lá khẩu ở đoạn đẩy vào nên mép sắc lại, như người kéo nét thật.
- **Khẩu mở vừa quá bốn góc 1,6%**, để lá khẩu còn chuyển động tới sát khung cuối; chỉ hai khung cuối trống hẳn.
- Từ khung dừng trở đi máy ngắm đồng trục với ống kính, chỉ tiến chậm (không lắc ngang) để lỗ luôn ở đúng tâm.
- **Bản dọc**: vòng trước ở khung dừng rộng 82% bề ngang (46% bề cao); lấy 62% bề cao như bản ngang thì vòng tràn ra ngoài khung hẹp. Lỗ khép ở cuối đoạn đẩy vào là 7% bề cao (12,4% bề ngang) để lỗ trông to bằng bản ngang.
- **Nắng tách ba lớp** (đồ vật, mặt bàn, ánh loáng mặt bàn): nhìn ngược nắng ở đoạn vòng ra mà mặt bàn không cháy trắng.
- Hông máy quay có một nguồn hắt riêng từ phía vách kính để thấy rõ khe tản nhiệt, phím, cổng; không rọi vào ống kính.
- **Lá khẩu chìm khi nhìn chéo**, hiện dần khi nhìn thẳng, và chỉ sáng hẳn lúc đẩy vào. Để hiện sớm thì thấu kính uốn mép lá thành vòng sáng lơ lửng, trông như đèn vòng.
- Vận tốc máy vào ga và ra ga mềm, đoạn giữa đều: hai khung liền nhau không lệch quá 1,8 độ (ngang), 2 độ (dọc).
- Hạt khử cố định một kiểu cho mọi khung, phông nền là ánh sáng chiếu trực tiếp nên không chớp khi tua chậm.
- **Cờ-lắp** chiếm chừng 74% bề ngang hình để thanh gõ mở 24 độ vẫn nằm trọn trong khung; bảng 320×206 mm. Thanh gõ rơi nhanh dần như thật, không đều tay. Thanh dưới vát góc ở bản lề, chừa chỗ cho đuôi thanh trên xoay xuống như bảng thật.
- **Kính lúp** nghiêng 45 độ, tay cầm xuống góc dưới phải; bóng tính như kính nhấc khỏi mặt phim 10 mm nên bóng mềm và lệch ra ngoài vành. Mặt kính dưới gần phẳng, vệt sáng thứ hai nép sát vành, giữa kính trống hẳn cho hình đang soi.
