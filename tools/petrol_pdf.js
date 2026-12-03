const WW=process.argv[2],HH=process.argv[3],OUT=process.argv[4];
const {chromium}=require('playwright');const fs=require('fs');
const F='node_modules/@fontsource/archivo/files/';
const names={Regular:400,Medium:500,SemiBold:600,Bold:700};
let css='';for(const [n,w] of Object.entries(names))for(const s of ['latin','latin-ext'])
 css+=`@font-face{font-family:"Archivo-${n}";src:url(data:font/woff2;base64,${fs.readFileSync(F+`archivo-${s}-${w}-normal.woff2`).toString('base64')});unicode-range:${s=='latin'?'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC':'U+0100-02AF,U+1E00-1EFF,U+20A0-20AB,U+20AD-20CF'}}`;
(async()=>{const b=await chromium.launch();const p=await b.newPage();
const svg=fs.readFileSync('/home/user/punkt/letaki/petrol_a4.svg','utf8').replace(/^<\?xml.*\n/,'').replace(/width="[\d.]+" height="[\d.]+">/,`width="${WW}" height="${HH}">`);
await p.setContent(`<style>${css}@page{size:${WW} ${HH};margin:0}html,body{margin:0;padding:0}svg{display:block}</style>${svg}`);
await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:OUT,width:WW,height:HH,printBackground:true,margin:{top:0,right:0,bottom:0,left:0},preferCSSPageSize:true});await b.close()})();
