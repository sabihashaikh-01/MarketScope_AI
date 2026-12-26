import streamlit as st

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,500&family=Manrope:wght@400;600&display=swap');
.stApp{font-family:'Manrope',sans-serif;background-color:#0C1724;
 background-image:linear-gradient(rgba(127,176,168,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(127,176,168,.06) 1px,transparent 1px);background-size:56px 56px}
.stApp h1,.stApp h2,.stApp h3{font-family:'Fraunces',Georgia,serif;font-weight:300;letter-spacing:-.02em}
.block-container{max-width:1120px;padding-top:5rem}
.hero{display:grid;grid-template-columns:1.6fr 1fr;gap:3rem;align-items:center;padding:1.5rem 0 3rem}
.hero h1{font-size:clamp(2.6rem,6vw,5rem);line-height:1.02;padding:0;margin:0 0 1.5rem}
.hero h1 i{color:#D2A960}.hero p{color:#A9B6C2;max-width:32rem;line-height:1.8}
.rose{width:100%;max-width:330px;justify-self:end;animation:turn 1.4s cubic-bezier(.2,.8,.2,1)}
@keyframes turn{from{transform:rotate(-70deg);opacity:0}}
@media(prefers-reduced-motion:reduce){.rose{animation:none}}
.route{display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid #D2A960;margin-bottom:2rem}
.route div{padding:1rem 1rem 0 0;color:#A9B6C2;position:relative}
.route div:before{content:"";position:absolute;top:-5px;width:9px;height:9px;background:#D2A960;transform:rotate(45deg)}
.route b{display:block;color:#EFE6D4;font:500 1.35rem 'Fraunces',serif}
[data-testid="stMetric"]{border-left:2px solid #D2A960;padding-left:1rem}
.stButton button,.stDownloadButton button{border-radius:0;border:1px solid #D2A960}
@media(max-width:700px){.hero{grid-template-columns:1fr}.rose{justify-self:center;max-width:220px}.route{grid-template-columns:1fr 1fr}}
</style>"""

ROSE = ('<svg class="rose" viewBox="0 0 200 200" aria-hidden="true" fill="none" stroke="#7FB0A8">'
 '<circle cx="100" cy="100" r="92"/><circle cx="100" cy="100" r="70" stroke-dasharray="1 6" stroke-width="5"/>'
 '<path d="M100 4v192M4 100h192M32 32l136 136M168 32L32 168" opacity=".3"/>'
 '<path d="M100 14L114 100H86Z" fill="#D2A960" stroke="none"/><path d="M100 186L86 100H114Z" fill="#7FB0A8" stroke="none"/>'
 '<path d="M36 130l32-22 24 10 36-42 32-12" stroke="#EFE6D4" stroke-width="2"/><circle cx="100" cy="100" r="6" fill="#0C1724" stroke="#EFE6D4"/></svg>')
