"""Màu lót của từng vật ở từng nhóm đèn, để tô những khe hẹp không hình nào thấy (dưới 1% khung).
    python mau_lot.py <thư-mục-npz>[,<thư-mục-npz>] <out>      # ghi ma/lot.json; xuat.py đưa vào views.json ("fallback")
Đồ vật lấy mức sáng ở phân vị 20 của mọi điểm nhìn thấy nó: khe khuất nằm trong bóng, thà tối như bóng đổ còn hơn hiện một nét sáng. Sàn,
tường, trần, phông lấy mức giữa: khe nằm giữa mặt phẳng rộng nên phải lẫn vào xung quanh. Lấy từ 24 góc mốc trước; hình bù chụp cả
lưng phông, gầm bàn nên chỉ dùng cho vật mà các mốc không thấy."""
import os, sys, json, multiprocessing as mp
import numpy as np, cv2
O = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
sys.path[:0] = [O, os.path.dirname(os.path.abspath(__file__))]
import check, dung, duong_may as DM                                                       # noqa: E402


def lam(a):
    v, f = a
    V, T, K, N = check.G['khoi']
    L = dung.doc_nhom(f)
    w = 360 if v['set'] != 'm' else 240
    h = round(w * v['size'][1] / v['size'][0])
    m = check.May(v['eye'], v['look'], v['fovX'], w, h)
    yy, xx, _, tri = check.diem_nhin(V, T, m)
    A = np.stack([cv2.resize(np.asarray(dung.cong(L, [g]), np.float32), (w, h), interpolation=cv2.INTER_AREA) for g in DM.DU], 2)      # h, w, 6, 3
    return K[tri[yy, xx]], A[yy, xx], np.full(len(yy), v['set'] != 'fill')


if __name__ == '__main__':
    check.nap()
    kho, V, N = sys.argv[1].split(','), check.G['J']['views'], check.G['khoi'][3]
    viec = [(v, f) for v in V for f in [next((os.path.join(k, v['name'] + '.npz') for k in kho if os.path.exists(os.path.join(k, v['name'] + '.npz'))), None)] if f]
    with mp.Pool(2, check.nap) as p:
        R = list(p.imap_unordered(lam, viec, 1))
    vat, mau, moc, ra = *(np.concatenate([r[k] for r in R]) for k in range(3)), {}
    chung = np.percentile(mau[::50], 35, axis=0)
    for i, d in enumerate(N):
        q = mau[(vat == i) & moc]
        q = q if len(q) > 200 else mau[vat == i]
        muc = 50 if d['name'].startswith(('san', 'tuong', 'tran', 'phong')) else 20
        ra[d['name']] = [[round(float(x), 5) for x in y] for y in (np.percentile(q, muc, axis=0) if len(q) > 40 else chung)]
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lot.json')
    json.dump(dict(order=DM.DU, nodes=ra), open(f, 'w'))
    print(f'{len(viec)} góc, {len(ra)} vật, {sum((vat == i).sum() <= 40 for i in range(len(N)))} vật không góc nào thấy rõ, {os.path.getsize(f) / 1024:.0f} KB')
