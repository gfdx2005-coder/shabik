const SH_TIERS = [
    {lv:1, name:"بداية المسيرة", min:0, c1:"#cbd5e1", c2:"#64748b", glow:"rgba(203,213,225,0.3)"},
    {lv:2, name:"رتبة الفارس", min:500, c1:"#d97706", c2:"#78350f", glow:"rgba(217,119,6,0.4)"},
    {lv:3, name:"رتبة النشاط", min:1500, c1:"#f8fafc", c2:"#94a3b8", glow:"rgba(56,189,248,0.45)"},
    {lv:4, name:"رتبة الوفاء", min:3500, c1:"#fcd34d", c2:"#b45309", glow:"rgba(252,211,77,0.5)"},
    {lv:5, name:"رتبة التميز", min:7000, c1:"#fda4af", c2:"#be123c", glow:"rgba(244,63,94,0.55)"},
    {lv:6, name:"رتبة النخبة", min:12000, c1:"#fde047", c2:"#ca8a04", glow:"rgba(250,204,21,0.6)"},
    {lv:7, name:"رتبة الشرف", min:20000, c1:"#e2e8f0", c2:"#eab308", glow:"rgba(234,179,8,0.65)"},
    {lv:8, name:"رتبة المجد", min:35000, c1:"#38bdf8", c2:"#f59e0b", glow:"rgba(56,189,248,0.75)"},
    {lv:9, name:"رتبة السيادة", min:60000, c1:"#ffd700", c2:"#b45309", glow:"rgba(255,215,0,0.85)"},
    {lv:10, name:"قمة ش", min:100000, c1:"#ffd700", c2:"#0284c7", glow:"rgba(255,215,0,1)"}
];

function renderShRank(pts) {
    const box = document.getElementById('shRankOrbitBox');
    if(!box) return;
    let cur = SH_TIERS[0];
    for(let t of SH_TIERS) { if(pts >= t.min) cur = t; }
    let orbitHtml = '';
    const prevCount = cur.lv === 10 ? 10 : (cur.lv - 1);
    for(let i = 0; i < prevCount; i++) {
        const ang = (360 / prevCount) * i;
        const t = SH_TIERS[i];
        orbitHtml += `<div style="position:absolute; top:50%; left:50%; width:22px; height:22px; margin:-11px; transform:rotate(${ang}deg) translate(46px) rotate(-${ang}deg);">
            <div class="sh-sat" style="width:22px; height:22px; border-radius:50%; background:radial-gradient(circle,${t.c1},${t.c2}); border:1.5px solid #ffd700; color:#090d16; font-size:11px; font-weight:bold; display:flex; align-items:center; justify-content:center; box-shadow:0 0 8px ${t.glow};">ش</div>
        </div>`;
    }
    const wings = cur.lv >= 8 ? `<div style="position:absolute; inset:-6px; border-radius:50%; border:2px dashed #ffd700; opacity:0.65; animation:shSpin 18s linear infinite;"></div>` : '';
    const crown = cur.lv >= 9 ? `<div style="position:absolute; top:-16px; left:50%; transform:translateX(-50%); font-size:16px; filter:drop-shadow(0 0 6px #ffd700);">👑</div>` : '';
    const gems = cur.lv >= 8 ? `<div style="font-size:8px; letter-spacing:2px; color:#38bdf8; margin-bottom:-4px;">💎💎💎</div>` : '';
    box.innerHTML = `
    <div style="position:relative; width:114px; height:114px; display:flex; align-items:center; justify-content:center;">
        ${wings}
        <div class="sh-orbit-ring" style="position:absolute; inset:0;">${orbitHtml}</div>
        <div style="position:relative; width:64px; height:64px; border-radius:50%; background:radial-gradient(circle at 30% 30%, #271f14, #090807); border:2px solid ${cur.c1}; box-shadow:0 0 20px ${cur.glow}, inset 0 0 12px ${cur.glow}; display:flex; flex-direction:column; align-items:center; justify-content:center; z-index:2;">
            ${crown}${gems}
            <span style="font-size:26px; font-weight:900; background:linear-gradient(180deg,#fff,${cur.c1},${cur.c2}); -webkit-background-clip:text; -webkit-text-fill-color:transparent; line-height:1.1;">ش</span>
        </div>
        <div style="position:absolute; bottom:2px; background:linear-gradient(90deg,#1a140b,#3b2b12,#1a140b); border:1px solid #ffd700; color:#ffd700; font-size:9px; font-weight:bold; padding:1px 10px; border-radius:10px; z-index:3; white-space:nowrap; box-shadow:0 2px 8px rgba(0,0,0,0.8);">${cur.name}</div>
    </div>`;
}
