# Ảnh chiều sâu cho ảnh thật

- `anh/<tên>.webp`: xám 8 bit, cạnh dài 1024, đúng tỉ lệ ảnh gốc, WebP không mất dữ liệu, tất cả dưới 90 KB. **Trắng là gần, đen là xa.**
- `anh.json`: mỗi ảnh có `goc` (đường dẫn ảnh gốc theo danh sách được giao), `tep`, `rong`, `cao`, `coGoc` (cỡ ảnh gốc), `mu`, và `diem` (điểm lấy nét, xếp từ gần ra xa: `ten`, `x`, `y`, `sau`).
- Ba ảnh `careers-*` trên nhánh `main` nằm ở `public/`, không phải `public/home/`. `goc` ghi theo chỗ mới (`public/home/…`), `gocTrenMain` ghi chỗ đang có trên `main`.
- `soi/<tên>.webp`: ảnh gốc cạnh ảnh chiều sâu để xem nhanh.

## Dùng trong shader
- Giá trị gốc của mô hình tỉ lệ với nghịch đảo khoảng cách. Để người ở giữa và ở xa tách nhau rõ, mỗi ảnh đã nâng mũ `mu`: `d = goc^mu`. Muốn trả về dạng gốc thì lấy `d^(1/mu)`.
- Độ nhoè nên lấy theo `abs(d - sau)`; xê dịch máy lấy theo `d - sau` để điểm lấy nét đứng yên.
- Mép người là mép cứng, không có giá trị lưng chừng. Nạp ảnh với `LinearFilter`, không tạo mipmap; nếu lọc nhoè thì chỉ lấy mẫu có `d` không nhỏ hơn điểm đang xét để nền không lem lên người.

## Cách làm
Depth Anything V2 Small (Apache 2.0, bản ONNX của `onnx-community`), chạy CPU ở cạnh dài 1022 (lật gương lấy trung bình, giữ xa gần toàn cục) và 1512 (giữ chi tiết), rồi ghép tần số. Mép được kéo về viền ảnh gốc bằng guided filter theo màu cộng bộ lọc sốc. Mã ở `ma/`.

## Chỗ đã sửa tay
- `speaker`: hai bạn mờ ở tiền cảnh bên phải bị mô hình nhoè thành một vệt. Đã tách bằng mặt nạ (GrabCut) và trả tường phía sau về đúng mặt phẳng.
- `company-logo`, `small-room`: mảng trần tối và hai cánh cửa quá sát ống kính chiếm hết dải xám, đã nén phần đó lại để bảng tên và trong phòng có đủ bậc.
- `front-yard`, `upstairs-workspace`: gộp bậc xám để dưới 90 KB (lệch tối đa vài bậc trên 255).
- Đã soi các màn hình, tranh, cửa kính: đều phẳng, nội dung trên màn hình không bị hiểu thành vật thật.
- Kính lớn (`trieu-hy-office`, `upstairs-workspace`) được coi là một mặt tường, không phải khoảng không phía sau kính.

## Phim
- `phim/recap.mp4`: 1280×676, 30 hình/giây (bản gốc 120), H.264 High yuv420p hai lượt, AAC 96k, `+faststart`, 4,47 MB, 65,3 giây.
- `phim/recap-poster.webp`: khung ở giây 16,4 của phim, cùng cỡ.
