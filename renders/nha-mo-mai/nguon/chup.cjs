// Chụp xem.html bằng Chromium không đầu (SwiftShader). Dùng: node chup.cjs <thư mục out-*> <viec.json>
// "to":3 = vẽ to gấp ba, mỗi điểm một mẫu, để thu lại sau: SwiftShader tính sai chiều sâu từng mẫu khi khử răng cưa 4 mẫu, mặt nằm sau lộ thành vệt chấm
// viec.json: {"w":960,"h":600,"to":1,"nho":0,"nenLa":0,"viec":[{"ra":"/duong/hinh.png","moc":"anh-cafe" | "cam":{mat,nhin,gocNgang},"he":{...},"nhac":{...},"an":[...],"kieu":0}]}
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{
 const goc=path.resolve(process.argv[2]),V=JSON.parse(fs.readFileSync(process.argv[3]));
 const KD={'.html':'text/html; charset=utf-8','.json':'application/json','.webp':'image/webp','.bin':'application/octet-stream'};
 const sv=http.createServer((q,r)=>{const f=path.join(goc,decodeURIComponent(new URL(q.url,'http://x').pathname));if(!f.startsWith(goc)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':KD[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0);
 await new Promise(r=>sv.once('listening',r));
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:V.w||960,height:V.h||600},deviceScaleFactor:V.to||1});const loi=[];p.on('console',m=>{if(m.type()==='error')loi.push(m.text())});p.on('pageerror',e=>loi.push(String(e)));
 if(V.nenLa)await p.addInitScript(()=>{const c=WebGL2RenderingContext.prototype.clearColor;WebGL2RenderingContext.prototype.clearColor=function(){c.call(this,1,0,1,1)}});   // nen hong tim de do khe ho
 await p.goto(`http://127.0.0.1:${sv.address().port}/xem.html${V.bang?'':'?chup='+(V.to||1)}${V.nho?'&nho':''}`);await p.waitForFunction('window.xem&&(xem.san||xem.loi)',null,{timeout:120000});
 const l=await p.evaluate('xem.loi');if(l){console.log('LOI',l,loi);process.exit(1)}
 for(const v of V.viec){if(v.w)await p.setViewportSize({width:v.w,height:v.h});
  await p.evaluate(v=>{xem.kieu=v.kieu||0;if(v.cam)xem.dat(v.cam);else if(v.moc)xem.datMoc(v.moc);if(v.he)xem.datHe(v.he);if(v.nhac)xem.datNhac(v.nhac);xem.an(v.an||[]);if(v.gio!=null)xem.datGio(v.gio);xem.veHinh()},v);await p.waitForTimeout(120);await p.screenshot({path:v.ra});}
 console.log('chup',V.viec.length,'hinh',loi.length?loi:'');await b.close();sv.close();
})().catch(e=>{console.error(e);process.exit(1)});
