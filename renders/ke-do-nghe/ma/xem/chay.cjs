// Mở trang thử WebGL2, chụp khung ở các chỗ x cho trước: node chay.cjs <thư-mục-out> <nơi ghi hình> x…
// x:dy:dz thì máy lệch khỏi đường. Biến môi trường W, H, FOV đổi cỡ khung và góc ngang; HONG=1 tô hồng chỗ không hình nào thấy.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [,,O,RA,...X]=process.argv;
(async()=>{
 const sv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);const f=u.startsWith('/out/')?path.join(O,u.slice(5)):path.join(__dirname,u==='/'?'index.html':u);
  fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);r.end();return}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html':f.endsWith('.webp')?'image/webp':'application/octet-stream'});r.end(b)})}).listen(0);
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const w=+(process.env.W||720),h=+(process.env.H||810);
 const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1});p.on('pageerror',e=>console.log('LỖI',e));p.on('console',m=>m.type()==='error'&&console.log('console',m.text()));
 await p.goto(`http://127.0.0.1:${sv.address().port}/?w=${w}&h=${h}&fov=${process.env.FOV||46}&hong=${process.env.HONG||0}`);await p.waitForFunction('window.san===true',null,{timeout:20000});
 for(const x of X){const [a,dy,dz]=x.split(':').map(Number);const t=Date.now();const e=await p.evaluate(([a,b,c])=>khung(a,b,c),[a,dy||0,dz||0]);
  const u=await p.evaluate(()=>document.getElementById('c').toDataURL('image/png'));fs.writeFileSync(path.join(RA,`gl${x.replace(/:/g,'_')}.png`),Buffer.from(u.split(',')[1],'base64'));console.log(x,'lỗi GL',e,Date.now()-t,'ms')}
 await b.close();sv.close()})();
