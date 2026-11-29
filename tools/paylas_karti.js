const {chromium} = require('playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch();
  const R = '/home/user/eskidenizli/static/img/';
  const fr = fs.readFileSync('/home/user/eskidenizli/assets/fonts/fonts.css','utf8').replace(/url\((['"]?)\/?(fonts\/)?([^)'"]+)\1\)/g,(m,q,_,f)=>{const pth='/home/user/eskidenizli/assets/fonts/'+f.split('/').pop(); return fs.existsSync(pth)?`url(data:font/woff2;base64,${fs.readFileSync(pth).toString('base64')})`:m;});
  const d = (f, t) => `data:${t};base64,` + fs.readFileSync(R + f).toString('base64');
  const p = await b.newPage({viewport: {width: 1200, height: 630}});
  await p.setContent(`<style>${fr}</style><body style="margin:0;width:1200px;height:630px;position:relative;overflow:hidden;font-family:Archivo,sans-serif">
    <img src="${d('giris-catalcesme.jpg', 'image/jpeg')}" style="width:1200px;height:630px;object-fit:cover;object-position:center;display:block">
    <div style="position:absolute;inset:auto 0 0 0;height:300px;background:linear-gradient(transparent,rgba(15,27,43,.88))"></div>
    <img src="${d('logo.svg', 'image/svg+xml')}" style="position:absolute;right:56px;bottom:48px;width:200px;height:200px;filter:drop-shadow(0 8px 22px rgba(0,0,0,.45))">
    <div style="position:absolute;right:290px;bottom:92px;text-align:right;color:#fff;font-weight:800;font-size:58px;letter-spacing:-.015em;line-height:1">Denizli’nin ortak hafızası.</div>
    <div style="position:absolute;right:292px;bottom:52px;color:#9FE3DD;font-weight:600;font-size:26px">eskidenizli.com</div></body>`);
  await p.waitForTimeout(500);
  await p.screenshot({path: R + 'paylas-eski-denizli.jpg', type: 'jpeg', quality: 86});
  await b.close();
})();
