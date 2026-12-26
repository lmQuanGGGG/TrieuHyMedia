# Nhà mở mái và phòng chiếu — ghi chú

Thư mục này dựng hai cảnh bằng Blender (Cycles, chạy từ Python) rồi xuất thành khối nhẹ để trang tự vẽ bằng WebGL2.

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
