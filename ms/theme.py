CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@600;800&family=Karla:wght@400;500;700&display=swap');
.stApp{background:#F3F7F2;color:#14332E}
.stApp p,.stApp label,.stApp input,.stApp button{font-family:'Karla',sans-serif}
.stApp h1,.stApp h2,.stApp h3{font-family:'Syne',sans-serif;font-weight:800;color:#14332E;letter-spacing:-.03em}
.stApp h2,.stApp h3{border-bottom:3px solid #F2B134;display:inline-block}
header[data-testid="stHeader"]{background:#F3F7F2;border-bottom:2px solid #14332E}
.block-container{max-width:1120px;padding-top:5rem}
.hero{display:grid;grid-template-columns:1.5fr 1fr;gap:2rem;align-items:center;background:#fff;border:2px solid #14332E;border-radius:4px 80px 4px 4px;box-shadow:10px 10px 0 #14332E;padding:3rem;margin-bottom:3rem}
.stApp .hero h1{font-size:clamp(2.3rem,5vw,4.3rem);line-height:1.02;margin:0 0 1rem;padding:0}
.hero h1 i{font-style:normal;background:linear-gradient(transparent 62%,#F2B134 62%)}
.hero p{font-size:1.15rem;line-height:1.7;max-width:31rem}
.rose{width:100%;max-width:310px;justify-self:end}
.route{display:grid;grid-template-columns:repeat(4,1fr);gap:1rem;margin-bottom:2.5rem}
.route div{border:2px solid #14332E;border-top-width:14px;border-radius:14px 14px 3px 3px;background:#fff;padding:1rem}
.route div:nth-child(2){background:#FDF0CC}.route div:nth-child(3){background:#DCEFE6}.route div:nth-child(4){background:#FBE0D6}
.route b{display:block;font:800 1.3rem 'Syne',sans-serif}
.stButton button,.stDownloadButton button{border:2px solid #14332E;border-radius:40px;background:#fff;box-shadow:4px 4px 0 #14332E;transition:transform .12s,box-shadow .12s}
.stButton button:hover,.stDownloadButton button:hover{transform:translate(2px,2px);box-shadow:2px 2px 0 #14332E}
.stButton button[kind="primary"]{background:#C4431F;color:#fff}.stButton button[kind="primary"] p{color:#fff}
[data-testid="stMetric"]{background:#fff;border:2px solid #14332E;border-radius:4px 28px 4px 4px;padding:1rem}
.foot{margin-top:4rem;border-top:2px solid #14332E;padding-top:1rem;text-align:center;font-size:.9rem}
@media(max-width:700px){.hero{grid-template-columns:1fr;padding:1.5rem}.rose{justify-self:center;max-width:210px}.route{grid-template-columns:1fr 1fr}}
@media(prefers-reduced-motion:reduce){.stButton button{transition:none}}
@media(prefers-reduced-motion:no-preference){
 .hero{animation:rise .8s cubic-bezier(.2,.8,.2,1) both}
 .route div{animation:rise .6s cubic-bezier(.2,.8,.2,1) both}
 .route div:nth-child(1){animation-delay:.3s}.route div:nth-child(2){animation-delay:.45s}
 .route div:nth-child(3){animation-delay:.6s}.route div:nth-child(4){animation-delay:.75s}
 .rose{animation:pop 1s .25s cubic-bezier(.3,1.5,.5,1) both}
}
@keyframes rise{from{opacity:0;transform:translateY(32px)}}
@keyframes pop{from{opacity:0;transform:scale(.6) rotate(-25deg)}}
</style>"""

ROSE = ('<svg class="rose" viewBox="0 0 200 200" aria-hidden="true" fill="none" stroke="#14332E" stroke-width="2">'
 '<path fill="#DCEFE6" d="M28 60C50 10 130 6 168 46s30 108-20 132-116 8-132-30 -6-60 12-88Z"/>'
 '<path d="M48 70c18-34 76-38 100-10s18 72-18 88-78 4-88-22-4-38 6-56Z"/><path d="M70 82c14-18 46-20 60-4s10 42-12 50-44 2-50-14-4-20 2-32Z"/>'
 '<circle cx="104" cy="98" r="34" fill="#fff" stroke-width="5"/><path d="M128 123l40 42" stroke-width="12" stroke-linecap="round"/>'
 '<path d="M84 110l14-14 11 8 19-23" stroke="#C4431F" stroke-width="5"/><circle cx="128" cy="81" r="6" fill="#F2B134"/></svg>')
