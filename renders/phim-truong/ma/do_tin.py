"""Bản đồ độ tin của từng góc máy: chỗ nào trong hình đáng lấy màu. Đi giữa hai mốc, hình này nhường hình kia dần dần chứ không
đổi cái rụp ở mép khung hay ở mép vật che, nên sàn không hiện mảng sáng có mép thẳng.
Trắng = chắc chắn; đen = sát mép khung, hoặc sát chỗ vật này che vật kia (màu hai vật lem vào nhau).
    python do_tin.py <out> [góc ...]   # đọc mesh.bin, scene.json, views.json; ghi views/<góc>-w.webp, một phần ba tới một phần tư cỡ hình"""
import os, sys, multiprocessing as mp
import numpy as np, cv2
from PIL import Image
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
sys.path.insert(0, OUT)
import check                                                                              # noqa: E402

VIEN, LEM, DOC = .22, .0025, .04                                                          # theo bề rộng khung: dải nhường ở mép khung, dải đen quanh mép che, dốc tới trắng


def do_tin(z):
    """z: độ sâu từng điểm hình. Trả t từ 0 tới 1, tăng đều; trang dùng tin = exp(-9 * (1 - t)) * min(1, 8 * t): hai hình chênh nhau mấy
    lần thì dải nhường vẫn rộng như nhau, còn nhân thẳng t thì hình nặng hơn thắng tới sát mép rồi mới đổi cái rụp."""
    h, w = z.shape
    o3, o5 = np.ones((3, 3), np.uint8), np.ones((5, 5), np.uint8)
    nguong = .02 + .012 * z
    mep = (z > cv2.erode(z, o5) + nguong) | (z < cv2.dilate(z, o3) - nguong)              # hai bên của mép che
    xa = cv2.distanceTransform((~mep).astype(np.uint8), cv2.DIST_L2, 5) if mep.any() else np.full((h, w), 1e3)
    yy, xx = np.mgrid[:h, :w]
    khung = np.minimum.reduce([xx + .5, w - xx - .5, yy + .5, h - yy - .5])
    return np.minimum(np.clip((xa - LEM * w) / (DOC * w), 0, 1), np.clip(khung / (VIEN * w), 0, 1))


def lam(v):
    V, T = check.G['khoi'][:2]
    m = check.may_hinh(v)
    z = np.minimum(1 / np.maximum(check.to_sau(V, T, m)[0], 1e-6), 60).astype(np.float32)
    w = {'d': 400, 'm': 270, 'fill': 320}[v['set']]
    a = cv2.resize(do_tin(z).astype(np.float32), (w, round(w * v['size'][1] / v['size'][0])), interpolation=cv2.INTER_AREA)
    f = os.path.join(OUT, 'views', v['name'] + '-w.webp')
    Image.fromarray((a * 255).round().astype(np.uint8)).save(f + '.tam', 'WEBP', quality=92, method=6)
    os.replace(f + '.tam', f)
    return v['name'], os.path.getsize(f), float(a.mean())


if __name__ == '__main__':
    check.nap()
    J = [v for v in check.G['J']['views'] if not sys.argv[2:] or v['name'] in sys.argv[2:]]
    with mp.Pool(min(3, os.cpu_count() or 1), check.nap) as p:
        R = list(p.imap_unordered(lam, J, 1))
    print(f'{len(R)} bản đồ độ tin, {sum(r[1] for r in R) / 1024:.0f} KB, độ tin trung bình {np.mean([r[2] for r in R]):.2f}')
