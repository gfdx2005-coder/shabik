function getShTier(pts){
  pts = parseInt(pts || 0, 10) || 0;
  if(pts >= 3000000) return {idx:"7", title:"👑 قمة ش • المستوى 200 👑", sub:"الحد الأقصى 👑 • أعلى رتبة ملكية في منصة ش 💎", pct:100, brd:"#ffd700", pill:"linear-gradient(180deg,rgba(153,27,27,.6),rgba(32,10,44,.96))", bar:"linear-gradient(90deg,#7f1d1d,#dc2626,#ffd700,#dc2626,#7f1d1d)"};
  if(pts >= 1000000) return {idx:"6", title:"♦️ عميد ش • المستوى " + Math.min(199, Math.floor(pts/15000)) + " ♦️", sub:"تم فتح الماسة الحمراء ♦️ • خطوة أخيرة نحو قمة المستوى 200 👑", pct:Math.min(99,Math.max(8,Math.floor((pts/3000000)*100))), brd:"#f59e0b", pill:"linear-gradient(180deg,rgba(180,83,9,.45),rgba(24,10,40,.96))", bar:"linear-gradient(90deg,#991b1b,#f59e0b,#fde047)"};
  if(pts >= 500000)  return {idx:"5", title:"💎 نخبة ش • المستوى " + Math.min(99, Math.floor(pts/10000)) + " 💎", sub:"تم فتح 3 ماسات 💎 • الطريق نحو الماسة الحمراء الملكية 🔥", pct:Math.min(99,Math.max(8,Math.floor((pts/1000000)*100))), brd:"#ffd700", pill:"linear-gradient(180deg,rgba(202,138,4,.4),rgba(24,10,40,.96))", bar:"linear-gradient(90deg,#b88214,#ffd700,#fef08a)"};
  if(pts >= 150000)  return {idx:"4", title:"✨ متألق ش • المستوى " + Math.min(59, Math.floor(pts/5000)) + " ✨", sub:"باقي نصف الطريق للمستوى 60 وفتح الماسة الثالثة 💎", pct:Math.min(99,Math.max(8,Math.floor((pts/500000)*100))), brd:"#eab308", pill:"linear-gradient(180deg,rgba(161,98,7,.38),rgba(24,10,40,.96))", bar:"linear-gradient(90deg,#b88214,#fbbf24,#fde68a)"};
  if(pts >= 50000)   return {idx:"3", title:"⭐ نجم ش • المستوى " + Math.min(29, Math.floor(pts/5000)) + " ⭐", sub:"تم فتح الماسة الأولى 💎 • الطريق نحو الماسة الثانية", pct:Math.min(99,Math.max(8,Math.floor((pts/150000)*100))), brd:"#60a5fa", pill:"linear-gradient(180deg,rgba(30,58,138,.5),rgba(18,12,38,.96))", bar:"linear-gradient(90deg,#2563eb,#60a5fa,#e0f2fe)"};
  if(pts >= 10000)   return {idx:"2", title:"👑 بداية ش • المستوى " + Math.min(9, Math.max(5, Math.floor(pts/2000))) + " 👑", sub:"اقتربت من المستوى 10 وفتح الماسة الأولى 💎", pct:Math.min(99,Math.max(8,Math.floor((pts/50000)*100))), brd:"#d97706", pill:"linear-gradient(180deg,rgba(120,53,15,.45),rgba(24,12,36,.96))", bar:"linear-gradient(90deg,#92400e,#d97706,#fcd34d)"};
  return {idx:"1", title:"✨ عضو ش • المستوى " + Math.min(4, Math.max(1, Math.floor(pts/2500)+1)) + " ✨", sub:"الانطلاقة الأولى نحو بداية ش 👑", pct:Math.min(99,Math.max(6,Math.floor((pts/10000)*100))), brd:"#cbd5e1", pill:"linear-gradient(180deg,rgba(71,85,105,.45),rgba(20,12,36,.96))", bar:"linear-gradient(90deg,#64748b,#cbd5e1,#f8fafc)"};
}

function renderShRank(pts){
  var t = getShTier(pts);
  var html =
    "<div class='sh-hdr-slot'></div>" +
    "<div style='display:flex;justify-content:center;align-items:center'>" +
      "<img src='/api/social/rank_img/" + t.idx + "?v=77' onerror=\"this.src='/static/ranks/r" + t.idx + ".png'\" style='width:225px;height:225px;object-fit:contain;filter:drop-shadow(0 0 18px " + t.brd + "66)'>" +
    "</div>" +
    "<div style='margin-top:-2px;text-align:center'>" +
      "<div style='display:inline-block;padding:8px 28px;border-radius:16px;border:2px solid " + t.brd + ";background:" + t.pill + ";color:#ffe875;font-weight:900;font-size:15px;box-shadow:0 0 22px " + t.brd + "66,inset 0 0 10px " + t.brd + "33'>" + t.title + "</div>" +
    "</div>" +
    "<div style='margin:14px 6px 4px;text-align:center'>" +
      "<div style='width:100%;height:11px;border-radius:999px;background:rgba(255,255,255,.08);border:1.5px solid " + t.brd + "99;overflow:hidden;padding:1px'>" +
        "<div style='width:" + t.pct + "%;height:100%;border-radius:999px;background:" + t.bar + ";box-shadow:0 0 12px " + t.brd + "'></div>" +
      "</div>" +
      "<div style='font-size:12px;color:#f3e8ff;font-weight:800;margin-top:8px'>" + t.sub + "</div>" +
    "</div>";

  var host = document.getElementById("shRankBox") || document.getElementById("rankCard") || document.getElementById("userRankBox");
  if(!host){
    document.querySelectorAll("div").forEach(function(bx){
      if(!host && (bx.innerText||"").trim() === "ش" && bx.offsetWidth > 220 && bx.offsetHeight >= 45 && bx.offsetHeight <= 240){
        host = bx;
      }
    });
  }
  if(host){
    host.style.height = "auto";
    host.style.minHeight = "auto";
    host.style.display = "block";
    host.style.padding = "12px";
    host.innerHTML = html;
    Promise.all([
      fetch("/api/social/my_shield").then(function(r){return r.json();}),
      fetch("/api/social/threads").then(function(r){return r.json();})
    ]).then(function(res){
      var d=res[0], tr=res[1];
      if(!d.ok) return;
      var av=(tr.ok && tr.me && tr.me.avatar) ? tr.me.avatar : "";
      var hdr=host.querySelector(".sh-hdr-slot");
      if(hdr){
        hdr.innerHTML="<div style='display:flex;justify-content:space-between;align-items:center;padding:2px 6px 10px;border-bottom:1px solid rgba(255,215,0,.22);margin-bottom:8px'><div style='text-align:right'><b style='color:#ffd700;font-size:20px;display:block'>"+(d.nickname||"عضو ش")+"</b><span style='color:#4ade80;font-size:12px;font-weight:800'>● متصل الآن • 🏆 الترتيب #"+(d.rank||1)+"</span></div>"+(av?"<img src='"+av+"' style='width:62px;height:62px;border-radius:50%;object-fit:cover;border:2px solid #ffd700'>":"<div style='width:62px;height:62px;border-radius:50%;background:#260d42;border:2px solid #ffd700;display:flex;align-items:center;justify-content:center;color:#ffd700;font-weight:900;font-size:26px'>ش</div>")+"</div>";
      }
    });
  }
}
function renderShRankCard(){ return ""; }
function getShMiniOrbit(){ return ""; }
function ShMiniOrbit(){ return ""; }
