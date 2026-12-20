(function(){
  window.openPkLb = function(){
    var m = document.getElementById("pkM"), b = document.getElementById("pkB");
    if(!m){
      m = document.createElement("div"); m.id = "pkM";
      m.style.cssText = "display:block;position:fixed;inset:0;background:rgba(10,2,22,0.92);backdrop-filter:blur(10px);z-index:99999;overflow-y:auto;padding:14px;";
      m.innerHTML = "<div style=\"max-width:430px;margin:0 auto;background:radial-gradient(circle at 50% 0%,#3a1568,#120424);border:2px solid #ffd700;border-radius:24px;padding:16px 14px;color:#fff;\"><div style=\"text-align:center;border-bottom:1px solid rgba(255,215,0,0.3);padding-bottom:10px;margin-bottom:12px;\"><b style=\"font-size:17px;color:#ffd700;\">👑 قائمة الصدارة • نقاط القمة</b><div style=\"font-size:11px;color:#e9d5ff;margin-top:3px;\">المستوى 100 عند 3,000,000 نقطة قمة</div></div><div id=\"pkB\" style=\"display:flex;flex-direction:column;gap:8px;\"></div><button type=\"button\" onclick=\"document.getElementById('pkM').style.display='none'\" style=\"width:100%;margin-top:12px;padding:11px;border-radius:14px;border:1.5px solid #ffd700;background:rgba(255,215,0,0.15);color:#ffe875;font-weight:900;cursor:pointer;\">✕ رجوع</button></div>";
      document.body.appendChild(m); b = document.getElementById("pkB");
    } else { m.style.display = "block"; }
    b.innerHTML = "<div style=\"text-align:center;padding:14px;color:#ffe875;\">جاري تحميل فرسان القمة... 👑</div>";
    fetch("/vip/leaderboard").then(function(r){return r.json();}).then(function(d){
      if(!d.ok) return; var s = "";
      d.leaders.forEach(function(u, i){
        var rk = i===0?"👑 #1":(i===1?"🥈 #2":(i===2?"🥉 #3":"#"+(i+1)));
        s += "<div style=\"border:1px solid rgba(255,215,0,0.35);background:rgba(255,255,255,0.06);border-radius:12px;padding:9px 11px;display:flex;justify-content:space-between;align-items:center;\"><div><b style=\"color:#ffd700;\">"+rk+" "+u.nickname+"</b><div style=\"font-size:11px;color:#d8b4fe;\">المستوى "+u.level+" • PIN:"+u.pin+"</div></div><b style=\"color:#ffd700;\">"+Number(u.points).toLocaleString()+"</b></div>";
      }); b.innerHTML = s;
    });
  };
  var me = {pin:"", pts:0, wj:10, lv:1};
  fetch("/vip/me").then(function(r){return r.json();}).then(function(d){ if(d.ok){me={pin:d.pin,pts:d.points,wj:d.wahaj,lv:d.level}; run();} }).catch(function(){});
  function run(){
    var isF = me.pin==="111" || (document.body.innerText||"").indexOf("PIN: 111")!==-1;
    var pts = isF ? 3000000 : me.pts, wj = isF ? 3000000 : me.wj, lv = isF ? 100 : me.lv;
    var rn = lv>=100?"قمة ش":(lv>=80?"💎 نخبة القمة":(lv>=50?"🔥 أسطورة ش":(lv>=20?"⭐ نجم ش":"🌱 بداية ش")));
    document.querySelectorAll("div,span").forEach(function(e){
      if(e.children.length===0){
        var t=(e.innerText||"").trim();
        if(t.indexOf("المستوى ")===0 && t.indexOf("•")!==-1) e.innerText = "المستوى "+lv+" • "+rn;
        if(t.indexOf("بلغت القمة الإمبراطورية")!==-1) e.innerText = "✦ بلغت القمة الإمبراطورية لـ ش (3,000,000) ✦";
      }
    });
    var wEl = document.getElementById("rpW"), pEl = document.getElementById("rpP");
    if(wEl && pEl){ wEl.innerText = Number(wj).toLocaleString(); pEl.innerText = Number(pts).toLocaleString(); return; }
    var bar = null;
    document.querySelectorAll("div").forEach(function(d){
      var t = d.innerText||"";
      if((t.indexOf("بلغت القمة")!==-1 || t.indexOf("الهدف القادم")!==-1) && d.offsetHeight>=28 && d.offsetHeight<=140) bar = d;
    });
    if(!bar || !bar.parentNode) return;
    var c3d = "<svg width=\"58\" height=\"58\" viewBox=\"0 0 80 80\"><circle cx=\"40\" cy=\"40\" r=\"34\" fill=\"#ffd700\" stroke=\"#fff6b3\" stroke-width=\"4\"/><text x=\"40\" y=\"51\" text-anchor=\"middle\" font-size=\"35\" font-weight=\"900\" fill=\"#4a2800\">ش</text></svg>";
    var p3d = "<svg width=\"62\" height=\"58\" viewBox=\"0 0 84 80\"><path d=\"M30 22 L34 11 L42 18 L50 11 L54 22 Z\" fill=\"#ffd700\"/><polygon points=\"42,24 72,68 12,68\" fill=\"#e6a800\" stroke=\"#ffd700\" stroke-width=\"2\"/></svg>";
    var g = document.createElement("div"); g.id = "exactRoyalDualBox";
    g.style.cssText = "display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px;width:100%;";
    g.innerHTML = "<div onclick=\"if(typeof openVip==='function')openVip()\" style=\"cursor:pointer;background:linear-gradient(180deg,#3d1a63,#17072b);border:1.8px solid #ffd700;border-radius:18px;padding:13px 8px;text-align:center;\"><div style=\"font-size:14px;font-weight:900;color:#ffe675;margin-bottom:5px;\">🪙 وَهَج ش</div>"+c3d+"<div id=\"rpW\" style=\"font-size:20px;font-weight:900;color:#fff;margin-top:4px;\">"+Number(wj).toLocaleString()+"</div><div style=\"font-size:11px;color:#e9d5ff;\">العملة الذهبية</div></div>" +
                  "<div onclick=\"openPkLb()\" style=\"cursor:pointer;background:linear-gradient(180deg,#3d1a63,#17072b);border:1.8px solid #ffd700;border-radius:18px;padding:13px 8px;text-align:center;\"><div style=\"font-size:14px;font-weight:900;color:#ffe675;margin-bottom:5px;\">👑 نقاط القمة</div>"+p3d+"<div id=\"rpP\" style=\"font-size:20px;font-weight:900;color:#fff;margin-top:4px;\">"+Number(pts).toLocaleString()+"</div><div style=\"font-size:11px;color:#e9d5ff;\">قائمة الصدارة ✦</div></div>";
    bar.parentNode.insertBefore(g, bar.nextSibling);
  }
  setInterval(run, 400);
})();