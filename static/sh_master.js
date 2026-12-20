  window.openWpChat=function(pin,nk){
    ap=pin;md("💬 "+nk+" (PIN:"+pin+")","<div style='display:flex;justify-content:space-between;margin-bottom:8px'><button type='button' onclick='openWp()' style='background:rgba(255,215,0,.16);border:1px solid #ffd700;color:#ffe875;border-radius:9px;padding:4px 10px;font-size:12px'>→ كل المحادثات</button><span style='font-size:11px;color:#4ade80'>● متصل</span></div><div id='wpCb' style='height:260px;overflow-y:auto;background:rgba(0,0,0,.35);border:1px solid rgba(255,215,0,.28);border-radius:15px;padding:10px;display:flex;flex-direction:column;gap:8px;margin-bottom:9px'></div><div style='display:flex;gap:7px'><input id='wpIn' onkeydown='if(event.key===\"Enter\")sndWp()' placeholder='اكتب رسالتك هنا...' style='flex:1;padding:11px;border-radius:13px;background:#120424;border:1.5px solid #ffd700;color:#fff;text-align:right'><button type='button' onclick='sndWp()' style='padding:0 15px;border-radius:13px;border:none;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900'>إرسال ✉️✦</button></div>");
    ldWp();tm=setInterval(ldWp,3000);
  };
  function ldWp(){
    if(!ap)return;fetch("/vip/pm/thread/"+encodeURIComponent(ap)).then(r=>r.json()).then(d=>{var bx=document.getElementById("wpCb");if(!bx||!d.ok)return;if(!d.msgs||!d.msgs.length){bx.innerHTML="<div style='text-align:center;color:#cbd5e1;font-size:12px;margin:auto'>ابدأ المحادثة الآن — ستصل رسالتك للطرف الثاني فوراً ✉️✨</div>";return;}var s="";d.msgs.forEach(m=>{s+=m.mine?"<div style='align-self:flex-start;max-width:80%;background:linear-gradient(135deg,#b88214,#facc15);color:#260f00;border-radius:15px 15px 15px 4px;padding:8px 11px;text-align:right'><b style='font-size:13px'>"+m.body+"</b><div style='font-size:9px;opacity:.75'>✓✓ "+m.time+"</div></div>":"<div style='align-self:flex-end;max-width:80%;background:rgba(88,28,135,.78);border:1px solid rgba(255,215,0,.4);color:#fff;border-radius:15px 15px 4px 15px;padding:8px 11px;text-align:right'><div style='font-size:13px'>"+m.body+"</div><div style='font-size:9px;color:#d8b4fe'>"+m.time+"</div></div>";});bx.innerHTML=s;bx.scrollTop=bx.scrollHeight;});
  }
  window.sndWp=function(){var i=document.getElementById("wpIn"),v=(i&&i.value||"").trim();if(!v||!ap)return;i.value="";fetch("/vip/pm/send",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({to:ap,body:v})}).then(r=>r.json()).then(d=>{if(!d.ok)alert(d.msg||"");ldWp();});};
  window.openUsrs=function(ti){md(ti,"<input oninput='srchU(this.value)' placeholder='ابحث بالاسم أو PIN...' style='width:100%;padding:10px;border-radius:11px;background:#120424;border:1.5px solid #ffd700;color:#fff;margin-bottom:9px;text-align:right'><div id='uL'></div>");srchU("");};
  window.srchU=function(q){fetch("/vip/users/search?q="+encodeURIComponent(q||"")).then(r=>r.json()).then(d=>{var b=document.getElementById("uL");if(!b||!d.ok)return;var s="";(d.users||[]).forEach(u=>{s+="<div style='display:flex;justify-content:space-between;align-items:center;background:rgba(255,255,255,.06);border:1px solid rgba(255,215,0,.3);border-radius:11px;padding:8px 11px;margin-bottom:7px'><div style='text-align:right'><b>"+u.nickname+"</b><div style='font-size:11px;color:#d8b4fe'>PIN:"+u.pin+" • متصل 🟢</div></div><button type='button' onclick='openWp(\""+u.pin+"\",\""+u.nickname+"\")' style='background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;border:none;border-radius:9px;padding:5px 11px;font-weight:900;font-size:12px'>✉️ مراسلة</button></div>";});b.innerHTML=s||"لا توجد نتائج";});};
  fetch("/vip/me").then(r=>r.json()).then(d=>{if(d&&d.ok)me={pin:d.pin,pts:d.points,wj:d.wahaj,lv:d.level};}).catch(()=>{});
  function tick(){
    var f=(me.pin==="111")||(document.body.innerText||"").indexOf("PIN: 111")!==-1;
    var pts=f?3000000:me.pts,wj=f?3000000:me.wj,lv=f?100:me.lv;
    var rn=lv>=100?"قمة ش":(lv>=80?"💎 نخبة القمة":(lv>=50?"🔥 أسطورة ش":(lv>=20?"⭐ نجم ش":"🌱 بداية ش")));
    document.querySelectorAll("div,span").forEach(e=>{if(e.children.length===0){var tx=(e.innerText||"").trim();if(tx.indexOf("المستوى ")===0&&tx.indexOf("•")!==-1)e.innerText="المستوى "+lv+" • "+rn;if(tx.indexOf("بلغت القمة الإمبراطورية")!==-1)e.innerText="✦ بلغت القمة الإمبراطورية لـ ش (3,000,000) ✦";}});
    var wE=document.getElementById("rpW"),pE=document.getElementById("rpP");
    if(wE&&pE){wE.innerText=Number(wj).toLocaleString();pE.innerText=Number(pts).toLocaleString();}else{
      var bar=null;document.querySelectorAll("div").forEach(d=>{var tx=d.innerText||"";if((tx.indexOf("بلغت القمة")!==-1||tx.indexOf("الهدف القادم")!==-1)&&d.offsetHeight>=28&&d.offsetHeight<=140)bar=d;});
      if(bar&&bar.parentNode){
        var c3="<svg width='58' height='58' viewBox='0 0 80 80'><circle cx='40' cy='40' r='34' fill='#ffd700' stroke='#fff6b3' stroke-width='4'/><text x='40' y='51' text-anchor='middle' font-size='35' font-weight='900' fill='#4a2800'>ش</text></svg>";
        var p3="<svg width='62' height='58' viewBox='0 0 84 80'><path d='M30 22 L34 11 L42 18 L50 11 L54 22 Z' fill='#ffd700'/><polygon points='42,24 72,68 12,68' fill='#e6a800' stroke='#ffd700' stroke-width='2'/></svg>";
        var g=document.createElement("div");g.id="exactRoyalDualBox";g.style.cssText="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px;width:100%";
        g.innerHTML="<div onclick='if(typeof openVip===\"function\")openVip()' style='cursor:pointer;background:linear-gradient(180deg,#3d1a63,#17072b);border:1.8px solid #ffd700;border-radius:18px;padding:13px 8px;text-align:center'><div style='font-size:14px;font-weight:900;color:#ffe675;margin-bottom:5px'>🪙 وَهَج ش</div>"+c3+"<div id='rpW' style='font-size:20px;font-weight:900;color:#fff;margin-top:4px'>"+Number(wj).toLocaleString()+"</div><div style='font-size:11px;color:#e9d5ff'>العملة الذهبية</div></div><div onclick='openPkLb()' style='cursor:pointer;background:linear-gradient(180deg,#3d1a63,#17072b);border:1.8px solid #ffd700;border-radius:18px;padding:13px 8px;text-align:center'><div style='font-size:14px;font-weight:900;color:#ffe675;margin-bottom:5px'>👑 نقاط القمة</div>"+p3+"<div id='rpP' style='font-size:20px;font-weight:900;color:#fff;margin-top:4px'>"+Number(pts).toLocaleString()+"</div><div style='font-size:11px;color:#e9d5ff'>قائمة الصدارة ✦</div></div>";
        bar.parentNode.insertBefore(g,bar.nextSibling);
      }
    }
    var wr=null;document.querySelectorAll("div,button,a").forEach(r=>{var tx=r.innerText||"";if(tx.indexOf("محفظة وَهَج ش")!==-1&&tx.indexOf("ذكرياتي")===-1&&r.offsetHeight>38&&r.offsetHeight<95)wr=r;});
    if(wr&&wr.parentNode&&!document.getElementById("pmRow")){
      var pr=document.createElement("div");pr.id="pmRow";pr.style.cssText="display:flex;align-items:center;justify-content:space-between;padding:13px 14px;border-bottom:1px solid rgba(255,215,0,.16);cursor:pointer";pr.onclick=function(){openWp();};
      pr.innerHTML="<span style='color:#cbd5e1;font-size:18px;font-weight:900'>‹</span><div style='display:flex;align-items:center;gap:12px'><b style='color:#fff;font-size:15px'>الرسائل الخاصة (<span id='pmBg' style='color:#ffd700'>0</span>)</b><div style='width:38px;height:38px;border-radius:50%;background:radial-gradient(circle at 30% 30%,#3b1768,#160829);border:1.5px solid #ffd700;display:flex;align-items:center;justify-content:center;font-size:18px'>✉️</div></div>";
      wr.parentNode.insertBefore(pr,wr);
      fetch("/vip/pm/unread").then(r=>r.json()).then(d=>{var b=document.getElementById("pmBg");if(b&&d.ok)b.innerText=d.unread||0;}).catch(()=>{});
    }
    document.querySelectorAll("button,div,a").forEach(r=>{
      if(r.dataset.wOk)return;var tx=(r.innerText||"").trim();
      if(tx==="إرسال رسالة"){r.dataset.wOk="1";r.onclick=function(ev){ev.stopPropagation();openWp();};}
      else if(r.offsetHeight>=38&&r.offsetHeight<=95){
        if(tx.indexOf("محفظة وَهَج ش")!==-1&&tx.indexOf("ذكرياتي")===-1){r.dataset.wOk="1";r.addEventListener("click",()=>{if(typeof openVip==="function")openVip();});}
        else if(tx.indexOf("ذكرياتي الخاصة")!==-1&&tx.indexOf("محفظة")===-1){r.dataset.wOk="1";r.addEventListener("click",()=>md("💎 ذكرياتي الخاصة","مساحتك الخاصة لحفظ ذكرياتك وصورك بكل أمان 💎✨"));}
        else if(tx.indexOf("التنبيهات وآخر الزوار")!==-1){r.dataset.wOk="1";r.addEventListener("click",()=>md("🔔 التنبيهات وآخر الزوار","بروفايلك متألق الآن! ستظهر هنا تنبيهات الزوار والتفاعلات 🔔✨"));}
        else if(tx.indexOf("إضافة صديق")!==-1||tx.indexOf("بحث عن أصدقاء")!==-1||tx.indexOf("من بالجوار")!==-1){r.dataset.wOk="1";r.addEventListener("click",()=>openUsrs(tx));}
        else if(tx.indexOf("دعوة الأصدقاء")!==-1){r.dataset.wOk="1";r.addEventListener("click",()=>{var u=window.location.origin;if(navigator.clipboard)navigator.clipboard.writeText(u);alert("تم نسخ رابط دعوة منصة ش بنجاح:\n"+u);});}
        else if(tx.indexOf("قائمة الصدارة")!==-1){r.dataset.wOk="1";r.addEventListener("click",()=>openPkLb());}
      }
    });
  }
  setInterval(tick,400);
})();
