#!/bin/sh
# Dựng lại toàn bộ từ đầu. Khung nào đã có tệp EXR thì bỏ qua, nên dừng giữa chừng rồi chạy lại là đi tiếp.
#   MQ_TAM = thư mục tệp trung gian (vài GB, không commit)    PY = python có bpy, numpy, pillow, scipy, numba, opencv-python-headless, OpenEXR
#   sh dung_het.sh [hoa_tiet|toan_canh|ngang|doc|nghi|clap|lup]...      không ghi gì thì chạy hết
set -e
cd "$(dirname "$0")"
PY=${PY:-python}; T=${MQ_TAM:-../tam}; export MQ_TAM=$T; mkdir -p "$T"
MAU=${MAU:-40}
viec=${*:-hoa_tiet toan_canh ngang doc nghi clap lup}

for v in $viec; do case $v in
hoa_tiet)
  $PY hoa_tiet.py go giay thang_net thang_khau vach_chuan mat_truoc phong cua_so vach ;;
toan_canh)
  [ -f "$T/toan_canh.exr" ] || $PY dung.py --khung 0 --mau 64 --ra "$T/bo" --toan-canh "$T/toan_canh.exr" ;;
ngang)      # dựng thưa trước, dày sau: xem được nhịp sớm
  $PY dung.py --kieu ngang --khung 0,8,16,24,32,40,48,52,56,64,72,81,88,95,0-95 --mau "$MAU" --ra "$T/ngang"
  $PY ghep.py --kieu ngang --vao "$T/ngang" --ra ../out/ngang --khung 0-95 --toan-canh "$T/toan_canh.exr" ;;
doc)
  $PY dung.py --kieu doc --khung 0,8,16,24,32,40,46,56,64,71,78,83,0-83 --mau "$MAU" --ra "$T/doc"
  $PY ghep.py --kieu doc --vao "$T/doc" --ra ../out/doc --khung 0-83 --toan-canh "$T/toan_canh.exr" ;;
nghi)
  $PY dung.py --kieu ngang --khung 0,52 --rong 2560 --cao 1600 --mau 96 --nguong 0.01 --ra "$T/nghi_ngang"
  $PY dung.py --kieu doc --khung 0,46 --rong 1170 --cao 2080 --mau 96 --nguong 0.01 --ra "$T/nghi_doc"
  $PY ghep.py --kieu ngang --vao "$T/nghi_ngang" --ra "$T/nghi_w" --khung 0,52 --toan-canh "$T/toan_canh.exr" --ten "ngang-{:03d}.webp" --cl 86
  $PY ghep.py --kieu doc --vao "$T/nghi_doc" --ra "$T/nghi_w" --khung 0,46 --toan-canh "$T/toan_canh.exr" --ten "doc-{:03d}.webp" --cl 86
  cp "$T/nghi_w/ngang-000.webp" ../out/nghi-ngang-1.webp; cp "$T/nghi_w/ngang-052.webp" ../out/nghi-ngang-2.webp
  cp "$T/nghi_w/doc-000.webp" ../out/nghi-doc-1.webp; cp "$T/nghi_w/doc-046.webp" ../out/nghi-doc-2.webp ;;
clap)
  $PY clap.py --ra "$T/clap" --mau 96
  $PY clap.py --ghep "$T/clap" ;;
lup)
  $PY lup.py --ra "$T/lup" --mau 256
  $PY lup.py --ghep "$T/lup" ;;
esac; done
$PY khung_json.py
