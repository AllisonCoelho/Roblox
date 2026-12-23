// node video.js pagina.html pasta_saida fps largura altura
const {chromium}=require('playwright');const [,,pg,out,fps,w,h]=process.argv;
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:+w,height:+h}});p.on('console',m=>console.log('pg:',m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+pg);const dur=await p.evaluate(()=>window.DURACAO);const n=Math.round(dur*fps);
for(let i=0;i<n;i++){await p.evaluate(t=>quadro(t),i/fps);await p.screenshot({path:`${out}/q${String(i).padStart(4,'0')}.png`});if(i%30==0)console.log('quadro',i,'/',n)}
await b.close()})();
