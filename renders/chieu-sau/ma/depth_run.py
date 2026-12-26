# chạy Depth Anything V2 Small, lưu chiều sâu thô (float32) cho mỗi ảnh, mỗi cỡ
import sys, os, time, numpy as np, onnxruntime as ort, cv2
from PIL import Image
S=os.environ['S']; size=int(sys.argv[1]); L=sys.argv[2:]
so=ort.SessionOptions(); so.intra_op_num_threads=int(os.environ.get('T','4'))
s=ort.InferenceSession(S+'/model/dav2s.onnx',so,providers=['CPUExecutionProvider'])
name=s.get_inputs()[0].name
mean=np.array([.485,.456,.406],np.float32); std=np.array([.229,.224,.225],np.float32)
def run(rgb):
    x=((rgb.astype(np.float32)/255-mean)/std).transpose(2,0,1)[None]
    return s.run(None,{name:x})[0].squeeze()
os.makedirs(S+'/raw',exist_ok=True)
for p in L:
    t=time.time()
    im=Image.open(p).convert('RGB'); W,H=im.size; k=size/max(W,H)
    w=max(14,round(W*k/14)*14); h=max(14,round(H*k/14)*14)
    a=np.asarray(im.resize((w,h),Image.LANCZOS))
    d=run(a)
    if os.environ.get('FLIP'): d=(d+run(a[:,::-1].copy())[:,::-1])/2
    b=os.path.splitext(os.path.basename(p))[0].lower().replace(' ','-')
    np.save(f'{S}/raw/{b}.{size}.npy',d.astype(np.float32))
    print(b,(w,h),d.shape,round(float(d.min()),2),round(float(d.max()),2),f'{time.time()-t:.1f}s',flush=True)
