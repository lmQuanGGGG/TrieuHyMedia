#!/bin/sh
# Dựng lại toàn bộ từ đầu. Khung nào đã có tệp EXR thì bỏ qua, nên dừng giữa chừng rồi chạy lại là đi tiếp.
#   MQ_TAM = thư mục tệp trung gian (vài GB, không commit)    PY = python có bpy, numpy, pillow, scipy, numba, opencv-python-headless, OpenEXR
#   sh dung_het.sh [hoa_tiet|toan_canh|ngang|doc|nghi|clap|lup]...      không ghi gì thì chạy hết
set -e
cd "$(dirname "$0")"
PY=${PY:-python}; T=${MQ_TAM:-../tam}; export MQ_TAM=$T; mkdir -p "$T"
viec=${*:-hoa_tiet toan_canh ngang doc nghi clap lup}
$PY khung_json.py          # toạ độ lỗ khẩu độ tính thẳng từ hình học ống kính, bước ghép cần tệp này

for v in $viec; do case $v in
hoa_tiet)
  $PY hoa_tiet.py go giay thang_net thang_khau vach_chuan mat_truoc phong cua_so vach ;;
toan_canh)
  [ -f "$T/toan_canh.exr" ] || $PY dung.py --khung 0 --mau 64 --ra "$T/bo" --toan-canh "$T/toan_canh.exr" ;;
ngang)      # vài khung mốc trước để soi sớm; đoạn trôi chậm lấy nhiều mẫu, đoạn cận lá khẩu ít mẫu (đã đo: 12 mẫu và 24 mẫu chỉ lệch 2,3/255 sau khử hạt)
  for x in "81,88,95,72 16" "20,30,46 32" "0-14,52-64 48" "15-51 32" "65-95 16"; do set -- $x
    $PY dung.py --kieu ngang --khung "$1" --mau "$2" --ra "$T/ngang"; done
  $PY ghep.py --kieu ngang --vao "$T/ngang" --ra ../out/ngang --khung 0-95 --toan-canh "$T/toan_canh.exr" ;;
doc)
  for x in "71,77,83,64 16" "20,30,40 32" "0-12,46-56 48" "13-45 32" "57-83 16"; do set -- $x
    $PY dung.py --kieu doc --khung "$1" --mau "$2" --ra "$T/doc"; done
  $PY ghep.py --kieu doc --vao "$T/doc" --ra ../out/doc --khung 0-83 --toan-canh "$T/toan_canh.exr" ;;
nghi)
  $PY dung.py --kieu ngang --khung 0,52 --rong 2560 --cao 1600 --mau 96 --nguong 0.01 --ra "$T/nghi_ngang"
  $PY dung.py --kieu doc --khung 0,46 --rong 1170 --cao 2080 --mau 96 --nguong 0.01 --ra "$T/nghi_doc"
  $PY ghep.py --kieu ngang --vao "$T/nghi_ngang" --ra "$T/nghi_w" --khung 0,52 --toan-canh "$T/toan_canh.exr" --ten "ngang-{:03d}.webp" --cl 91
  $PY ghep.py --kieu doc --vao "$T/nghi_doc" --ra "$T/nghi_w" --khung 0,46 --toan-canh "$T/toan_canh.exr" --ten "doc-{:03d}.webp" --cl 91
  cp "$T/nghi_w/ngang-000.webp" ../out/nghi-ngang-1.webp; cp "$T/nghi_w/ngang-052.webp" ../out/nghi-ngang-2.webp
  cp "$T/nghi_w/doc-000.webp" ../out/nghi-doc-1.webp; cp "$T/nghi_w/doc-046.webp" ../out/nghi-doc-2.webp ;;
clap)
  $PY clap.py --ra "$T/clap" --mau 96
  $PY clap.py --ghep "$T/clap" ;;
lup)
  $PY lup.py --ra "$T/lup" --mau 256
  $PY lup.py --ghep "$T/lup" ;;
esac; done
$PY xem_truoc.py
$PY kiem.py
