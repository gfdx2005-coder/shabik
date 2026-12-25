(function(){
  window.openPkLb = function(){
    var m = document.getElementById("pkM"), b = document.getElementById("pkB");
    if(!m){
      m = document.createElement("div"); m.id = "pkM";
      m.style.cssText = "display:block;position:fixed;inset:0;background:rgba(10,2,22,0.92);backdrop-filter:blur(10px);z-index:99999;overflow-y:auto;padding:14px;";
      m.innerHTML = "<div style=\"max-width:430px;margin:0 auto;background:radial-gradient(circle at 50% 0%,#3a1568,#120424);border:2px solid #ffd700;border-radius:24px;padding:16px 14px;color:#fff;\"><div style=\"text-align:center;border-bottom:1px solid rgba(255,215,0,0.3);padding-bottom:10px;margin-bottom:12px;\"><b style=\"font-size:17px;color:#ffd700;\">👑 قائمة الصدارة • نقاط القمة</b><div style=\"font-size:11px;color:#e9d5ff;margin-top:3px;\">المستوى 200 عند 3,000,000 نقطة قمة</div></div><div id=\"pkB\" style=\"display:flex;flex-direction:column;gap:8px;\"></div><button type=\"button\" onclick=\"document.getElementById('pkM').style.display='none'\" style=\"width:100%;margin-top:12px;padding:11px;border-radius:14px;border:1.5px solid #ffd700;background:rgba(255,215,0,0.15);color:#ffe875;font-weight:900;cursor:pointer;\">✕ رجوع</button></div>";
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
        if(t.indexOf("بلغت القمة الإمبراطورية")!==-1) e.innerText = "✦ الحد الأقصى 👑 • أعلى رتبة ملكية في منصة ش 💎 ✦";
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

(function(){
  function hub(){
    var m=document.getElementById("shHub");if(m)return m;
    m=document.createElement("div");m.id="shHub";m.onclick=function(e){if(e.target===m)m.style.display="none";};
    m.style.cssText="display:none;position:fixed;inset:0;background:rgba(10,2,22,.92);backdrop-filter:blur(10px);z-index:99999;overflow-y:auto;padding:14px";
    m.innerHTML="<div style='max-width:430px;margin:0 auto;background:radial-gradient(circle at 50% 0%,#3a1568,#120424);border:2px solid #ffd700;border-radius:24px;padding:16px 14px;color:#fff'><div style='text-align:center;border-bottom:1px solid rgba(255,215,0,.3);padding-bottom:10px;margin-bottom:12px'><b id='shHubT' style='font-size:17px;color:#ffd700'></b></div><div id='shHubB'></div><button type='button' onclick='document.getElementById("shHub").style.display="none"' style='width:100%;margin-top:14px;padding:11px;border-radius:14px;border:1.5px solid #ffd700;background:rgba(255,215,0,.15);color:#ffe875;font-weight:900'>✕ رجوع</button></div>";
    document.body.appendChild(m);return m;
  }
  window.openPm=function(pin){
    var m=hub();document.getElementById("shHubT").innerText="✉️ الرسائل الخاصة • بريد ش";m.style.display="block";
    document.getElementById("shHubB").innerHTML="<div style='background:rgba(255,255,255,.06);border:1px solid rgba(255,215,0,.4);border-radius:14px;padding:10px;margin-bottom:10px'><input id='pmTo' value='"+(pin||"")+"' placeholder='رقم PIN أو اسم المستلم...' style='width:100%;padding:10px;border-radius:10px;background:#120424;border:1px solid #ffd700;color:#fff;margin-bottom:7px;text-align:right'><textarea id='pmBd' rows='2' placeholder='اكتب رسالتك لتصل للطرف الثاني فوراً...' style='width:100%;padding:10px;border-radius:10px;background:#120424;border:1px solid #ffd700;color:#fff;margin-bottom:7px;text-align:right'></textarea><button type='button' onclick='sndPm()' style='width:100%;padding:10px;border-radius:10px;border:none;background:linear-gradient(135deg,#b88214,#ffe46b,#c98b0e);color:#260f00;font-weight:900'>إرسال الرسالة الآن ✉️✦</button></div><div id='pmLst' style='display:flex;flex-direction:column;gap:8px'></div>";
    ldPm();
  };
  window.sndPm=function(){
    var to=(document.getElementById("pmTo").value||"").trim(),bd=(document.getElementById("pmBd").value||"").trim();
    if(!to||!bd){alert("أدخل المستلم ونص الرسالة");return;}
    fetch("/vip/pm/send",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({to:to,body:bd})}).then(r=>r.json()).then(d=>{alert(d.msg||"");if(d.ok){document.getElementById("pmBd").value="";ldPm();}});
  };
  function ldPm(){
    fetch("/vip/pm/inbox").then(r=>r.json()).then(d=>{
      var b=document.getElementById("pmLst"),bg=document.getElementById("pmBg");if(bg)bg.innerText="0";
      if(!b||!d.ok)return;if(!d.msgs||!d.msgs.length){b.innerHTML="<div style='text-align:center;color:#cbd5e1;font-size:12px;padding:10px'>لا توجد رسائل بعد — أرسل أول رسالة برقم PIN!</div>";return;}
      var s="<div style='color:#ffd700;font-weight:900;font-size:13px'>📥 المحادثات:</div>";
      d.msgs.forEach(function(m){var tg=m.incoming?"<span style='color:#4ade80'>من: "+m.from_nick+" ("+m.from_pin+")</span>":"<span style='color:#38bdf8'>إلى: "+m.to_nick+" ("+m.to_pin+")</span>";var rp=m.incoming?m.from_pin:m.to_pin;s+="<div style='background:rgba(255,255,255,.06);border:1px solid rgba(255,215,0,.3);border-radius:11px;padding:9px'><div style='display:flex;justify-content:space-between;font-size:11px'>"+tg+"<span>"+m.time+"</span></div><div style='margin:4px 0;font-size:13px'>"+m.body+"</div><button type='button' onclick='document.getElementById("pmTo").value=""+rp+"";document.getElementById("pmBd").focus()' style='background:rgba(255,215,0,.18);border:1px solid #ffd700;color:#ffe875;border-radius:7px;padding:2px 9px;font-size:11px'>↩ رد</button></div>";});
      b.innerHTML=s;
    });
  }
  window.openUsrs=function(ti){
    var m=hub();document.getElementById("shHubT").innerText=ti;m.style.display="block";
    document.getElementById("shHubB").innerHTML="<input oninput='srchUsrs(this.value)' placeholder='ابحث بالاسم أو PIN...' style='width:100%;padding:10px;border-radius:11px;background:#120424;border:1.5px solid #ffd700;color:#fff;margin-bottom:9px;text-align:right'><div id='uLst' style='display:flex;flex-direction:column;gap:7px'></div>";
    srchUsrs("");
  };
  window.srchUsrs=function(q){
    fetch("/vip/users/search?q="+encodeURIComponent(q||"")).then(r=>r.json()).then(d=>{
      var b=document.getElementById("uLst");if(!b||!d.ok)return;var s="";
      (d.users||[]).forEach(function(u){s+="<div style='display:flex;justify-content:space-between;align-items:center;background:rgba(255,255,255,.06);border:1px solid rgba(255,215,0,.3);border-radius:11px;padding:8px 11px'><div><b>"+u.nickname+"</b><div style='font-size:11px;color:#d8b4fe'>PIN: "+u.pin+" • متصل 🟢</div></div><button type='button' onclick='openPm(""+u.pin+"")' style='background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;border:none;border-radius:9px;padding:5px 11px;font-weight:900;font-size:12px'>✉️ مراسلة</button></div>";});
      b.innerHTML=s||"لا توجد نتائج";
    });
  };
  function goTab(lb){var ok=false;document.querySelectorAll("div,button,a,span").forEach(function(e){if(!ok&&(e.innerText||"").indexOf(lb)!==-1&&e.offsetHeight>22&&e.offsetHeight<85){if(e.getBoundingClientRect().bottom>window.innerHeight-90){ok=true;e.click();}}});}
  function wire(){
    document.querySelectorAll("button,div,a").forEach(function(e){if((e.innerText||"").trim()==="إرسال رسالة"&&!e.dataset.pw){e.dataset.pw="1";e.style.cursor="pointer";e.onclick=function(ev){ev.stopPropagation();openPm("");};}});
    var wr=null;document.querySelectorAll("div,button,a").forEach(function(r){var t=r.innerText||"";if(t.indexOf("محفظة وَهَج ش")!==-1&&t.indexOf("ذكرياتي")===-1&&r.offsetHeight>38&&r.offsetHeight<95)wr=r;});
    if(wr&&wr.parentNode&&!document.getElementById("pmRow")){
      var pr=document.createElement("div");pr.id="pmRow";pr.style.cssText="display:flex;align-items:center;justify-content:space-between;padding:13px 14px;border-bottom:1px solid rgba(255,215,0,.16);cursor:pointer";pr.onclick=function(){openPm("");};
      pr.innerHTML="<span style='color:#cbd5e1;font-size:18px;font-weight:900'>‹</span><div style='display:flex;align-items:center;gap:12px'><b style='color:#fff;font-size:15px'>الرسائل الخاصة (<span id='pmBg' style='color:#ffd700'>0</span>)</b><div style='width:38px;height:38px;border-radius:50%;background:radial-gradient(circle at 30% 30%,#3b1768,#160829);border:1.5px solid #ffd700;display:flex;align-items:center;justify-content:center;font-size:18px'>✉️</div></div>";
      wr.parentNode.insertBefore(pr,wr);
      fetch("/vip/pm/unread").then(r=>r.json()).then(d=>{var b=document.getElementById("pmBg");if(b&&d.ok)b.innerText=d.unread||0;}).catch(function(){});
    }
    document.querySelectorAll("div,button,a").forEach(function(r){
      if(r.dataset.aw||r.offsetHeight<38||r.offsetHeight>95)return;var t=(r.innerText||"").trim();
      if(t.indexOf("محفظة وَهَج ش")!==-1&&t.indexOf("ذكرياتي")===-1){r.dataset.aw="1";r.addEventListener("click",function(){if(typeof openVip==="function")openVip();});}
      else if(t.indexOf("ذكرياتي الخاصة")!==-1&&t.indexOf("محفظة")===-1){r.dataset.aw="1";r.addEventListener("click",function(){var m=hub();document.getElementById("shHubT").innerText="💎 ذكرياتي الخاصة • ألبوم ش";document.getElementById("shHubB").innerHTML="<div style='text-align:center;padding:16px;color:#e9d5ff'>مساحتك الخاصة لحفظ أجمل ذكرياتك وصورك السرية بكل أمان 💎✨</div>";m.style.display="block";});}
      else if(t.indexOf("التنبيهات وآخر الزوار")!==-1){r.dataset.aw="1";r.addEventListener("click",function(){var m=hub();document.getElementById("shHubT").innerText="🔔 التنبيهات وآخر الزوار";document.getElementById("shHubB").innerHTML="<div style='text-align:center;padding:16px;color:#e9d5ff'>حسابك متألق الآن! ستظهر هنا تنبيهات الزوار والتفاعلات الفورية 🔔✨</div>";m.style.display="block";});}
      else if(t.indexOf("غرف الشات")!==-1){r.dataset.aw="1";r.addEventListener("click",function(){goTab("شات");});}
      else if(t.indexOf("إضافة صديق والأصدقاء")!==-1){r.dataset.aw="1";r.addEventListener("click",function(){openUsrs("➕ إضافة صديق والأصدقاء");});}
      else if(t.indexOf("دعوة الأصدقاء")!==-1){r.dataset.aw="1";r.addEventListener("click",function(){var u=window.location.origin;if(navigator.clipboard)navigator.clipboard.writeText(u);alert("تم نسخ رابط دعوة منصة ش بنجاح! شاركه الآن:
"+u);});}
      else if(t.indexOf("بحث عن أصدقاء جدد")!==-1){r.dataset.aw="1";r.addEventListener("click",function(){openUsrs("🔍 بحث عن أصدقاء جدد");});}
      else if(t.indexOf("من بالجوار؟")!==-1){r.dataset.aw="1";r.addEventListener("click",function(){openUsrs("📍 من بالجوار؟ • المتصلون الآن");});}
      else if(t.indexOf("قائمة الصدارة")!==-1){r.dataset.aw="1";r.addEventListener("click",function(){if(typeof openPkLb==="function")openPkLb();});}
      else if(t.indexOf("أشهر الصور والجدار")!==-1){r.dataset.aw="1";r.addEventListener("click",function(){goTab("النشرة");});}
      else if(t.indexOf("القروبات والمجالس")!==-1){r.dataset.aw="1";r.addEventListener("click",function(){goTab("شات");});}
    });
  }
  setInterval(wire,450);document.addEventListener("DOMContentLoaded",wire);
})();
