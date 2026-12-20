(function(){
  var meData = {pin: "", points: 0, wahaj: 10, level: 1, loaded: false};

  function fetchMe(){
    fetch("/vip/me").then(function(r){ return r.json(); }).then(function(d){
      if(d && d.ok){
        meData = {pin: d.pin, points: d.points, wahaj: d.wahaj, level: d.level, loaded: true};
        applyRoyalUI();
      }
    }).catch(function(){});
  }

  window.openPkLb = function(){
    var m = document.getElementById("pkM");
    var b = document.getElementById("pkB");
    if(!m || !b) return;
    m.style.display = "block";
    b.innerHTML = "<div style='text-align:center;padding:14px;color:#ffe875;'>جاري تحميل فرسان القمة... 👑</div>";
    fetch("/vip/leaderboard").then(function(r){ return r.json(); }).then(function(d){
      if(!d.ok || !d.leaders) return;
      var s = "";
      d.leaders.forEach(function(u, i){
        var rk = i === 0 ? "👑 #1" : (i === 1 ? "🥈 #2" : (i === 2 ? "🥉 #3" : "#" + (i + 1)));
        var st = i === 0 ? "border:1.8px solid #ffd700;background:linear-gradient(90deg,rgba(255,215,0,0.22),rgba(58,22,102,0.9));" : "border:1px solid rgba(255,215,0,0.35);background:rgba(255,255,255,0.06);";
        s += "<div style='" + st + "border-radius:12px;padding:9px 11px;display:flex;justify-content:space-between;align-items:center;'>" +
               "<div><b style='color:#ffd700;'>" + rk + " " + u.nickname + "</b><div style='font-size:11px;color:#d8b4fe;'>المستوى " + u.level + " • PIN:" + u.pin + "</div></div>" +
               "<b style='color:#ffd700;'>" + Number(u.points).toLocaleString() + "</b>" +
             "</div>";
      });
      b.innerHTML = s;
    });
  };

  function applyRoyalUI(){
    var isF = (meData.pin === "111") || (document.body.innerText || "").indexOf("PIN: 111") !== -1;
    var pts = isF ? 3000000 : meData.points;
    var wj = isF ? 3000000 : meData.wahaj;
    var lv = isF ? 100 : meData.level;
    var rn = lv >= 100 ? "قمة ش" : (lv >= 80 ? "💎 نخبة القمة" : (lv >= 50 ? "🔥 أسطورة ش" : (lv >= 20 ? "⭐ نجم ش" : "🌱 بداية ش")));

    // 1. تحديث شارة المستوى وشريط التقدم
    document.querySelectorAll("div, span").forEach(function(e){
      if(e.children.length === 0){
        var t = (e.innerText || "").trim();
        if(t.indexOf("المستوى ") === 0 && t.indexOf("•") !== -1){
          e.innerText = "المستوى " + lv + " • " + rn;
        }
        if(t.indexOf("بلغت القمة الإمبراطورية") !== -1){
          e.innerText = "✦ بلغت القمة الإمبراطورية لـ ش (3,000,000) ✦";
        }
      }
    });

    // 2. تحديث أيقونة صف ذكرياتي الخاصة إلى الماسة البنفسجية الملكية في كل الحسابات
    document.querySelectorAll("div, button, a").forEach(function(r){
      var rt = r.innerText || "";
      if(rt.indexOf("ذكرياتي الخاصة") !== -1 && rt.indexOf("محفظة") === -1 && r.offsetHeight > 35 && r.offsetHeight < 95 && !r.dataset.ms){
        r.querySelectorAll("div, span, img").forEach(function(ic){
          if(ic !== r && ic.offsetWidth >= 26 && ic.offsetWidth <= 54 && Math.abs(ic.offsetWidth - ic.offsetHeight) <= 6){
            r.dataset.ms = "1";
            var bx = document.createElement("div");
            bx.style.cssText = "width:38px;height:38px;border-radius:50%;background:radial-gradient(circle at 30% 30%,#3b1768,#160829);border:1.5px solid #ffd700;display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0;";
            bx.innerHTML = "💎";
            ic.parentNode.replaceChild(bx, ic);
          }
        });
      }
    });

    // 3. تحديث الأرقام إن كانت البطاقتان موجودتين أو إنشاؤهما تحت شريط المستوى
    var wEl = document.getElementById("rpWahajVal");
    var pEl = document.getElementById("rpPeakVal");
    if(wEl && pEl){
      wEl.innerText = Number(wj).toLocaleString();
      pEl.innerText = Number(pts).toLocaleString();
      return;
    }

    var anc = null;
    document.querySelectorAll("div").forEach(function(d){
      var t = d.innerText || "";
      if((t.indexOf("بلغت القمة") !== -1 || t.indexOf("الهدف القادم:") !== -1 || t.indexOf("رصيدك:") !== -1) && d.offsetHeight >= 28 && d.offsetHeight <= 130){
        if(d.parentNode && (d.parentNode.innerText || "").indexOf("المستوى") !== -1){
          anc = d;
        }
      }
    });
    if(!anc || !anc.parentNode) return;

    var c3d = "<svg width='60' height='60' viewBox='0 0 80 80'><circle cx='40' cy='40' r='34' fill='#ffd700' stroke='#fff6b3' stroke-width='4'/><circle cx='40' cy='40' r='26' fill='none' stroke='#7a4b00' stroke-width='1.5' stroke-dasharray='5 3'/><text x='40' y='51' text-anchor='middle' font-size='35' font-weight='900' fill='#4a2800' font-family='Tahoma'>ش</text></svg>";
    var p3d = "<svg width='64' height='60' viewBox='0 0 84 80'><path d='M30 22 L34 11 L42 18 L50 11 L54 22 Z' fill='#ffd700' stroke='#fff8cc' stroke-width='1.8'/><polygon points='42,24 72,68 12,68' fill='#e6a800' stroke='#ffd700' stroke-width='2'/><polygon points='42,24 51,38 42,34 33,38' fill='#fff8cc'/></svg>";

    var g = document.createElement("div");
    g.id = "exactRoyalDualBox";
    g.style.cssText = "display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px;width:100%;";
    g.innerHTML =
      "<div onclick='if(typeof openVip==="function")openVip()' style='cursor:pointer;background:linear-gradient(180deg,#3d1a63,#17072b);border:1.8px solid #ffd700;border-radius:18px;padding:13px 8px;text-align:center;box-shadow:0 8px 22px rgba(0,0,0,0.5);'>" +
        "<div style='font-size:14px;font-weight:900;color:#ffe675;margin-bottom:5px;'>🪙 وَهَج ش</div>" +
        "<div>" + c3d + "</div>" +
        "<div id='rpWahajVal' style='font-size:20px;font-weight:900;color:#fff;margin-top:4px;'>" + Number(wj).toLocaleString() + "</div>" +
        "<div style='font-size:11px;color:#e9d5ff;'>العملة الذهبية</div>" +
      "</div>" +
      "<div onclick='openPkLb()' style='cursor:pointer;background:linear-gradient(180deg,#3d1a63,#17072b);border:1.8px solid #ffd700;border-radius:18px;padding:13px 8px;text-align:center;box-shadow:0 8px 22px rgba(0,0,0,0.5);'>" +
        "<div style='font-size:14px;font-weight:900;color:#ffe675;margin-bottom:5px;'>👑 نقاط القمة</div>" +
        "<div>" + p3d + "</div>" +
        "<div id='rpPeakVal' style='font-size:20px;font-weight:900;color:#fff;margin-top:4px;'>" + Number(pts).toLocaleString() + "</div>" +
        "<div style='font-size:11px;color:#e9d5ff;'>قائمة الصدارة ✦</div>" +
      "</div>";
    anc.parentNode.insertBefore(g, anc.nextSibling);
  }

  setInterval(applyRoyalUI, 450);
  document.addEventListener("DOMContentLoaded", function(){
    fetchMe();
    applyRoyalUI();
  });
})();
