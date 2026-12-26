# Kệ đồ nghề: ghi chú bàn giao

Cảnh cho trang Dịch vụ: một kệ gỗ óc chó dài 18 m, tám trạm, mỗi trạm một món đồ nghề làm phim. Mọi khối và mọi hình vẽ trên giấy đều dựng bằng mã (thư mục `ma/`), không dùng công cụ AI tạo ảnh. Ảnh thật chỉ có hai chỗ: màn hình kiểm tra ở trạm 3 (`public/home/careers-shoot.webp`) và điện thoại ở trạm 6 (`public/cocodrama/app-player-vi.webp`).

## Tệp giao

| Tệp | Nội dung |
| --- | --- |
| `out/views/d-00.webp` … `d-18.webp` | 19 mốc dọc đường máy, góc ngang 46 độ, 2048×2304, tổng 1,6 MB |
| `out/views/fill-00.webp` … `fill-29.webp` | 30 hình bù chỗ khuất, góc ngang 60 độ, 1600×1600, tổng 2,8 MB |
| `out/mesh.bin`, `out/scene.json` | khối đã dựng hình, 154.662 tam giác (lưu 130.086, đồ lặp lại dùng chung lưới), `mesh.bin` 1,18 MB |
| `out/views.json` | mắt, điểm nhìn, cỡ từng hình và đường máy |
| `out/check.py`, `out/check/` | phép thử khối khớp hình, hình thật đối chứng, kết quả |
| `preview/tram-*.webp` | bốn trạm cỡ nhỏ để xem nhanh |
| `ma/` | mã dựng cảnh, vật liệu, dựng hình, xuất khối, trang thử |

## Kết quả kiểm tra

`check.py` trên bản giao: **18/18 chỗ KHỚP**, `check.py --bu`: 30/30 hình bù khớp. Ảnh so từng chỗ (hình thật, hình chiếu lên khối, sai khác ×4) nằm ở `out/check/so-*.webp`.

| Phép đo ở 18 chỗ giữa hai mốc | Kết quả |
| --- | --- |
| Màu hình chiếu so với hình Cycles dựng thật tại đó | lệch trung bình 1,86 trên 255, chỗ nhiều nhất 2,21 |
| Các mảng hình xê dịch | 0,12 điểm trên ảnh rộng 512 (một điểm bằng 3,5 mm ở chỗ đồ vật) |
| Đường bao đồ vật | lệch giữa 0,11 điểm, tức 0,4 mm; xa nhất 0,57 điểm, 2,0 mm |
| Phần khung hình các mốc phủ được | từ 99,16 %, thêm hình bù thì từ 99,99 % |
| Khối đã xuất so với cảnh trong Blender (`ma/kiem_khoi.py`, bắn tia ở mười chỗ) | lệch giữa không quá 0,001 mm, 99 % số tia dưới 0,02 mm |

Phép thử có đủ nhạy không: cố tình làm sai rồi chạy lại ở bốn chỗ (x = 0,5; 4,5; 8,5; 12,5). Khối đúng thì cả bốn chỗ khớp.

| Cố tình làm sai | Số chỗ `check.py` báo lỗi |
| --- | --- |
| Đồ vật dời ngang 3 mm | 3/4 |
| Đồ vật dời ngang 5 mm | 4/4 |
| Cả cảnh cao thêm 4 mm | 4/4 |
| Góc máy sai 1,2 % | 4/4 |
| Đọc `matrix` theo hàng thay vì theo cột | 4/4 |

Riêng phép đo viền thử thêm ở mười chỗ, dời cả hai chiều: lệch 3 mm báo 16/20 lần, 4 tới 5 mm báo 39/40 lần, khối đúng không báo nhầm lần nào.

Trang thử đứng đúng trạm (khung 1024×1152, góc 46 độ): cả tám trạm lệch so với hình dựng 0,2 tới 0,3 trên 255, tức nhìn y như hình.

Trang thử ở khung ngang 1280×720, góc 60 độ, so với hình Cycles dựng riêng ở tám chỗ giữa hai trạm (x = 1,5; 3,5; … 15,5): lệch trung bình 2,0 trên 255, chỗ nhiều nhất 2,4 (x = 9,5); điểm lệch quá 48 không tới 0,3 % khung. Phần lệch còn lại chủ yếu là phản chiếu trên mặt gỗ và phim lọc.

Cho máy đi qua 40 chỗ trang thay bộ hình đang dùng: trung bình 0,02 % số điểm của khung đổi quá 6 trên 255 ở ngay chỗ thay, nhìn không thấy nháy.

## Quy ước

- Mét. X sang phải, Y vào trong, Z lên. Khối giữ nguyên hệ trục này, không xoay sang Y-up. Dùng three.js thì đặt `camera.up = (0, 0, 1)` hoặc bọc cả cảnh trong một nhóm xoay −90 độ quanh X.
- `mesh.bin`: vị trí uint16 ×3 theo hộp `min`..`max` của từng lưới, mỗi khối dữ liệu canh theo bội số 4 byte; chỉ số u16 hoặc u32; little endian. `matrix` xếp theo cột.
- `scene.json` có thêm hai trường ngoài yêu cầu: `name` và `station` (0 tới 7, chỉ vật thuộc trạm mới có). Không cần thì bỏ qua.
- Ảnh gốc ở góc trên trái, điểm ảnh (i, j) phủ từ i tới i+1. Máy là lỗ kim hoàn hảo, không méo ống kính.
- `kind`: `glass` là ly và ba tấm phim lọc (hình đã chứa sẵn cả phần nhìn xuyên qua, cứ chiếu như mặt đục); `tv` là màn hình kiểm tra và điện thoại. Không có vật `sky`: máy không nhìn thấy cửa sổ hay trời.
- Muốn chiếu phim thật lên hai màn hình thì thay màu đúng hai vật `tv`. Toạ độ ảnh lấy thẳng từ toạ độ của lưới trước khi nhân `matrix`: u = (x − min.x)/(max.x − min.x), v = (y − min.y)/(max.y − min.y), v hướng lên. Màn hình kiểm tra 224×126 mm (16:9), điện thoại 72,4×157,4 mm, đã bo góc sẵn. Trong hình, ảnh sáng như nhìn qua mặt kính dưới nắng: màu thấy = 0,78 × màu gốc + 0,10 (thang sRGB từ 0 tới 1); nhân cộng như vậy thì phim chiếu lên khớp với hình đã dựng.
- Khoảng tường trống cho chữ: bên trái món đồ, X = 2k−0,95 .. 2k−0,05, và phía trên Z = 1,62. Đo trên hình nét ở cả tám trạm, tính cả chỗ có nắng lẫn chỗ có bóng: chữ xanh rêu #123A32 tương phản 5,9 tới 8,3 lần, xanh đêm #0E2338 7,5 tới 10,6 lần, đều đọc tốt ở mọi cỡ chữ. Cam #C6572B chỉ 2,1 tới 2,9 và đỏ #B23F35 2,7 tới 3,8: hợp cho nét trang trí, đừng dùng cho chữ nhỏ. Chữ màu giấy #F4F1EA chìm hẳn vào tường.
- Lá cây, nơ và ruy băng là mặt một lớp: vẽ cả hai mặt, đừng loại mặt sau.

## Đặt máy

Mỗi hình phủ góc ngang 46 độ, góc dọc 51 độ.

- Góc dọc của khung không được quá 51 độ, tức tan(góc ngang / 2) ≤ 0,4775 × rộng / cao. Quá mức đó thì phần tường sát trần và sàn không có hình nào phủ.
- Điện thoại dựng đứng (390×844): góc ngang tối đa 24,8 độ. Giữ 46 độ thì một phần tư khung bị trống. Cho máy đứng ở x = 2k + 0,44 thì món đồ vào giữa khung, chữ nằm ở 42 % phía trên. Đã xem cả tám trạm ở khung này.
- Khung ngang 16:9: nên lấy góc ngang 55 tới 65 độ, máy đứng ở x = 2k. Giữ 46 độ thì khung chỉ cao 1,1 m, cắt mất chân đồ vật và mép kệ.
- Khung rộng hơn 46 độ vẫn đi trọn đường từ x = −1,6 tới 15,8: `d-00` và `d-18` chỉ phủ tường từ X = −2,58 tới 16,78, phần lố ra ở hai đầu, kể cả vách bên, lấy từ hình bù. Đã xem ở góc 60 và 76 độ. Trang nào không dùng hình bù thì phải cho máy dừng trong khoảng x từ −2,58 + 2,3·tan(góc/2) tới 16,78 − 2,3·tan(góc/2): khung 60 độ là −1,25 tới 15,45. Dù khung nào thì máy cũng không ra ngoài −1,6 .. 15,8: khung điện thoại hẹp nên công thức trên cho đi quá, mà vách bên trái nằm ngay X = −2.

## Cách lấy màu cho mỗi điểm

`ma/xem/index.html` là trang thử WebGL2 chạy thẳng trên các tệp trong `out/`, mã tô bóng ở đó chép dùng được ngay; `check.py` tính y như vậy.

1. Xét bốn hình `d`: hai mốc bên trái và hai mốc bên phải chỗ máy đang đứng.
2. Một hình chỉ được góp màu khi bề mặt quay về phía nó (pháp tuyến tính từ `dFdx`, `dFdy`) và độ sâu của nó quanh đó trùng với chính bề mặt ấy. So ở chín điểm ảnh với mặt phẳng tiếp xúc, lệch dưới 2,5 mm + 0,05 %: 1/độ sâu của mặt phẳng là hàm bậc nhất trên ảnh nên nhìn xiên tới đâu cũng so được. Bỏ phép xét mặt thì lòng loa lấy nhầm màu mặt ngoài, vì tôn chỉ dày 1 mm.
   Bản đồ sâu của mỗi hình phải vẽ thêm các vật trên kệ (nút có `station`) và ke sắt (tên bắt đầu bằng `ke-sat`) bốn lần, lệch nửa điểm về bốn góc và lùi ra sau bằng `polygonOffset(1, 1800)`. Cuống lá, dây, mép giấy mảnh hơn một điểm nên hay lọt giữa hai tâm điểm; bỏ bước này thì tường phía sau dính vệt màu của chúng.
   Khung vẽ có khử răng cưa thì truyền vị trí của điểm bằng `centroid`: điểm ảnh ở mép vật có tâm nằm ngoài mặt vật, lấy màu ở tâm thì trúng chỗ không có gì, mép dưới của kệ nháy theo từng lần thay hình. Pháp tuyến thì vẫn tính từ vị trí ở tâm.
3. Điểm sát mép vật khác chỉ trùng một phần trong chín điểm: lấy màu lùi về phía trùng 1,25 lần độ lệch và nhân trọng số với (số điểm trùng / 9)⁴. Bỏ bước này thì viền vật phía trước in thành nét mảnh lên tường phía sau. Hơn năm trong chín điểm là vật đứng trước trên 2 cm thì điểm đó chỉ lộ qua một khe hẹp, màu trong hình đã lẫn màu vật kia: bỏ hình này, để hình khác. Khung vẽ nhỏ (dưới chừng 800 điểm ngang ở góc 60 độ) thì một điểm khung phủ hơn một điểm bản đồ sâu: bước xét chín điểm phải nới ra bấy nhiêu, không thì màu của vật loang ra tường thành nét mờ.
4. Trọng số của một hình là f/(d + 0,02), d là khoảng cách ngang từ máy tới mốc (mét). f nhạt dần về 0 trước khi hình rời bộ, bỏ f thì khung nháy khi máy đi ngang mốc: hình `d` lấy f = mượt(2 − 2d/R), R là khoảng cách từ hình đó tới mốc thứ hai kế nó về phía máy; hình bù lấy f = mượt((d' − d)/0,3), d' là khoảng cách của hình bù kế tiếp sắp vào thay. Trọng số còn giảm trong 20 % sát hai mép trái phải của hình, để không lộ đường nối trên mặt gỗ bóng, và giảm khi nhìn quá xiên.
   Riêng hình `d` còn nhạt dần khi điểm nằm gần mép vật che trong hình đó, để chỗ hình này nhường hình kia không thành mép cứng trên mặt gỗ: nhân thêm h², h từ 0,1 (ngay mép) tới 1 (cách mép chừng 26 điểm bản đồ sâu). h là mặt nạ mép tính sẵn một lần cho mỗi hình từ bản đồ sâu, xem `FE` trong trang thử. Máy đứng cách mốc dưới 0,3 m thì phần nhạt này tắt dần, đứng ngay mốc là tắt hẳn, để tại trạm khung vẫn y như hình.
5. Tổng trọng số n của bốn hình `d` (chưa tính phần nhạt mép) dưới 0,1 thì hình bù pha dần vào, cùng cách tính, hệ số 0,02·(1 − 10n), nhân thêm cos² của góc giữa hướng nhìn của hình bù và hướng máy đang nhìn điểm đó (cos lấy ít nhất 0,1): hình chụp từ bên hông chỉ được dùng khi không có hình nào đứng gần hướng nhìn hơn. Điểm thấp hơn 0,92 m (dưới kệ, sàn) xét hai hình bù chụp từ dưới kệ (`eye` có z < 0,9) có `look` gần chỗ máy nhất; điểm cao hơn xét năm hình bù nhìn đồ vật (`eye` có z > 0,9) có `look` gần nhất.
   Hình bù chụp từ hướng khác nên phản chiếu trên mặt gỗ bóng và màu nhìn xuyên qua kính cũng khác, dán thẳng vào thì thành mảng tối mép cứng sau lưng đồ vật. Vì vậy ở mặt nằm ngửa (pháp tuyến có z từ 0,5, chỉnh đủ mức từ 0,8) và vật `glass`, màu của nó được cộng độ chênh với hình `d`, đo ở chỗ gần nhất cả hai cùng thấy: từ chỗ điểm đang tô chiếu tới trong cả bốn hình `d`, dò ra tám hướng, mỗi hướng dừng ở điểm đầu tiên nằm trên cùng mặt phẳng, rồi lấy trung bình độ chênh ở các điểm ấy theo 1/(r² + 64), r tính bằng điểm bản đồ sâu.
   Trên gỗ, màu hình bù ở mỗi điểm dò lấy trung bình năm điểm cách nhau 6 mm theo Y, cắt ngang thớ. Hình `d` nhìn mặt kệ rất xiên nên một điểm của nó đã gộp cả dải thớ rộng chừng ấy; lấy một điểm thì lúc trúng thớ sáng lúc trúng thớ tối, chỉnh ra thành sọc. Tường mờ nhìn từ đâu cũng một màu, để nguyên: chỉnh vào chỉ thêm lấm tấm.
6. Các lượt trên chỉ nhận góc nhìn không quá xiên (cos từ 0,15) và trùng từ 3 điểm, không nhận khe hẹp. Chỗ vẫn gần như trống (n dưới 0,001) thì làm lại cả hai với mức nới: cos từ 0,01, trùng 1 điểm, nhận cả khe hẹp, hệ số 0,0001.
7. Còn vài điểm lẻ không hình nào thấy: lấy trung bình màu của các điểm dò theo cách ở bước 5. Dò không ra điểm nào thì lấy màu tại chỗ chiếu tới trong hình `d` đứng gần điểm đó nhất. Trang thử mở với `hong=1` thì tô hồng các điểm này; `check.py` không tính chúng.

Để vẽ nhanh, trang thử vẽ độ sâu của cả cảnh trước một lượt (tắt ghi màu, lùi ra sau bằng `polygonOffset(1, 4)`) rồi mới tô màu, nên chỉ mặt nằm trước nhất phải tô. Xấp kịch bản và quạt màu có cả chục tờ chồng nhau: bỏ bước này thì hình vẫn y hệt nhưng ở trạm 2 chậm gấp năm lần. Bốn bước đầu đọc kết cấu nhiều nhất 44 lần cho mỗi điểm ảnh (bốn hình, mỗi hình chín điểm độ sâu, một điểm mặt nạ, một điểm màu). Các bước từ 5 trở đi nặng hơn nhiều nhưng chỉ trung bình 0,6 % số điểm của khung ngang phải chạy, nhiều nhất 1,5 %.

Trang thử dùng 11 ảnh màu, một mảng bản đồ sâu và một mảng mặt nạ mép, tức 13 chỗ kết cấu, dưới mức 16 mà WebGL2 bảo đảm. Bản đồ sâu cỡ 1024×1152 là đủ cho hình 2048×2304. Mỗi hình nét chiếm khoảng 25 MB bộ nhớ đồ hoạ, nên chỉ giữ các hình quanh chỗ máy đang đứng và nạp trước hình kế tiếp. Máy yếu thì thu hình về 1024×1152 lúc nạp, chỉ còn khoảng 6 MB mỗi hình; cần nhẹ nữa thì bỏ phần chỉnh màu hình bù ở bước 5, khung chỉ khác ở vài mảng gỗ nhỏ sau lưng đồ vật và ở mép tấm phim lọc.

## Tự quyết

- Nét mảnh dưới 4 mm chỉ có trong hình: chữ, vạch khắc và gờ khía trên ống ngắm, khoen đồng hồ, khoen chìa khoá, đèn báo trên màn hình, rãnh cắm phim lọc. Dây da ống ngắm và ruy băng đồng hồ là dây dẹt bản rộng nên có trong khối.
- Phim lọc màu làm thành tấm cứng dày 3 mm cắm trên đế gỗ, để mép có bề dày bắt sáng thay vì tờ phim mỏng.
- Đường cong màu Khronos PBR Neutral, phơi sáng −0,42, giống nhau ở mọi hình. Đã thử mười hai cách; cách này giữ tường ấm như giấy mà màu công ty không bị xỉn. Màu sơn, giấy mẫu được hạ sáng 0,62 lần để khi có nắng thì nhìn ra đúng mã màu công ty.
- Hai ảnh trên màn hình được đảo ngược đường cong màu trước khi dựng nên giữ đúng màu gốc. Ảnh trên điện thoại chêm thêm dải đen phía trên cho đúng tỉ lệ màn hình, vì ảnh chụp đã bị cắt mất dải đồng hồ.
- Nắng: phương vị 47 độ từ trái, cao 33 độ, bóng song cửa thiết kế riêng cho từng trạm. Một số trạm có thêm bóng cành cây ngoài cửa nên sáng mỗi nơi một khác.
- Tấm chắn nắng và dải trời phía sau máy không xuất khối, máy quay không thấy.
- 30 hình bù (`ma/bu.json`): 14 hình nhìn đồ vật và 8 hình chụp ngược từ dưới kệ do `ma/chon_bu.py` chọn. Mã tìm chỗ không mốc nào thấy, ưu tiên những chỗ sẽ lộ ra ngay trên đường máy đi, rồi lần lượt chọn vị trí che được nhiều nhất. Tám hình còn lại đặt tay: `fill-22` nhìn vào lòng loa; bốn hình `fill-25` tới `fill-28` đứng trên đường máy, nhìn những chỗ chỉ hở ra khi món đồ còn ở rìa khung (tường sát mép trái khung bảng lịch, tường cuối kệ, mặt kệ ngay dưới loa, bên phải chồng kịch bản cùng mặt trước kệ sau chân kẹp trạm 3); `fill-29` chụp phần tường dưới kệ ở đầu phải; `fill-23` và `fill-24` đứng trên đường máy, đúng chỗ điện thoại dừng ở trạm 3 và trạm 7, để mẩu mặt kệ khuất sau cột màn hình và lá cây trong kẽ lá phản chiếu nắng đúng như chung quanh.
- Tia sáng dội lần hai dùng màu phẳng của từng vật liệu thay cho vân chi tiết, nhanh gần gấp đôi; đo ở trạm 5 thì chỉ lệch trung bình 0,5 trên 255. Đặt `CHAM=1` nếu muốn tính đủ.
- Vết trét tay trên tường là một ảnh cao độ phủ trọn 19 m, không lặp lại chỗ nào.
- Mọi món đều đã đo bằng mã là chạm mặt kệ hoặc tựa vào tường, vật bên cạnh, hở không quá 0,2 mm, nên phóng to không thấy đồ lơ lửng.
- Chữ trên kịch bản, bảng lịch quay, thẻ mẫu màu là nét ghép ngẫu nhiên xếp theo khuôn chữ đánh máy: nhìn từ xa ra trang in thật, phóng to không đọc được chữ nào. Bảng lịch có số cảnh, số vai theo hàng, tên bối cảnh xoay dọc; mỗi dải một nội dung, không dải nào lặp.
- Tờ phân cảnh vẽ chì sinh từ ảnh thật của công ty: tách nét theo ảnh và theo ảnh chiều sâu của `renders/chieu-sau/`, rồi rung nét như vẽ tay.
- `check.py` đo ba thứ ở mỗi chỗ giữa hai mốc, so hình chiếu lên khối với hình Cycles dựng thật tại đó: màu; xê dịch của các mảng hình; và viền, tức đường bao từng vật tính từ khối có nằm đúng chỗ hình thật đổi màu hay không. Chỉ đo màu thì không đủ: đồ vật dời 5 tới 10 mm vẫn cho màu gần như cũ.

## Hạn chế còn lại

- Trang thử mới chạy trên trình duyệt không có card đồ hoạ. Hình ra đúng, nhưng chưa đo được tốc độ, chưa biết mã tô bóng mất bao lâu để dịch, và chưa thử trên điện thoại hay máy tính thật. Nên dịch xong mã và vẽ thử một khung rồi mới cho máy chạy.
- Phản chiếu trên mặt gỗ bóng và men đổi theo góc nhìn. Giữa hai trạm, trang trộn hình hai bên nên phản chiếu ở đó hơi nhoè hơn hình thật.
- Phần nhìn xuyên qua ly và phim lọc nằm sẵn trong hình, nên khi máy đi thì nó trượt nhẹ theo mặt kính.
- Vẫn còn vài điểm không hình nào thấy: trong góc ke sắt, sau chân kẹp trạm 3, trong kẽ lá. Quét cả đường từng 0,1 m, ở góc 46 lẫn 60 độ, thì khung nhiều nhất hở 61 điểm trên 921.600, trang mượn màu ngay cạnh nên nhìn thường không thấy.

## Chạy lại

Cần Python 3.11, `pip install bpy==4.5.* numpy pillow scipy opencv-python-headless`. Trên máy 4 nhân, chạy hai tiến trình cùng lúc với `--luong 2`; thêm `--bo-qua` thì chạy lại chỉ làm phần còn thiếu. Khi hai tiến trình cùng chạy, mỗi hình nét mất 13 tới 20 phút, cả bộ 19 hình gần ba tiếng.

```bash
export TEX=/tmp/ke-tex
```

```bash
python ma/hinh_ve.py $TEX
```

```bash
python ma/dung.py --ra out/views --so 0 1 2 3 --co 2048 2304 --mau 36 --nguong .04 --it 8 --luong 2 --bo-qua
```

```bash
python ma/dung.py --ra out/views --bu 0 1 2 3 --co 1600 1600 --mau 22 --nguong .04 --it 8 --luong 2 --bo-qua
```

```bash
python ma/xuat.py out
```

So khối đã xuất với cảnh trong Blender bằng cách bắn tia:

```bash
python ma/kiem_khoi.py out
```

Dựng hình thật ở chỗ giữa hai mốc rồi so với hình chiếu lên khối:

```bash
python ma/dung.py --ra out/check --dau that- --mat 0.5 1.5 2.5 --co 512 576 --mau 40
```

```bash
python out/check.py
```

Xem cú lia bằng tay trên trình duyệt: chạy lệnh dưới trong thư mục `renders/ke-do-nghe`, mở `http://localhost:8080/ma/xem/`, rồi lăn chuột, kéo ngang hoặc bấm phím mũi tên để sang trạm kế:

```bash
python3 -m http.server 8080
```

Chụp vài khung ở giữa trạm bằng trang thử WebGL2 (cần Node và Playwright):

```bash
node ma/xem/chay.cjs out /tmp 0.5 1.5 13.5
```
