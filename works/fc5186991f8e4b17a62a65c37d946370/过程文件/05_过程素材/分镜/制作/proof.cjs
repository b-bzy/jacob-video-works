const {chromium}=require(process.env.HOME+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'),fs=require('fs'),path=require('path');
process.chdir(path.join(__dirname,'..'));
(async()=>{const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking']});try{
let page=await browser.newPage({viewport:{width:1280,height:100}});let files=fs.readdirSync('线稿').filter(x=>x.endsWith('svg'));
for(let all of [0,1]){
let list=all?files:files.filter((x,i)=>x.slice(0,3)!==files[i+1]?.slice(0,3));
await page.setContent('<style>*{box-sizing:border-box}body{margin:0;background:#eeeae1;display:grid;grid-template-columns:repeat(4,1fr);gap:4px}div{position:relative}b{font:16px system-ui;color:#774537;position:absolute;top:3px;left:3px}svg{display:block;width:100%;height:auto}</style>'+list.map(x=>'<div><b>'+x.slice(0,all?5:3)+'</b>'+fs.readFileSync('线稿/'+x,'utf8')+'</div>').join(''))
await page.screenshot({path:all?'制作/全部画格.png':'线稿总览.png',fullPage:true})}
}finally{await browser.close()}})()
