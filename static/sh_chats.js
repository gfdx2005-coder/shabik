(function(){
  var ap="",tm=null,curTab="all",me={pin:"",pts:0,wj:10,lv:1};
  function md(b){
    var m=document.getElementById("shM");
    if(!m){
      m=document.createElement("div");m.id="shM";
      m.onclick=function(e){if(e.target===m){m.style.display="none";if(tm)clearInterval(tm);}};
      m.style.cssText="display:none;position:fixed;inset:0;background:linear-gradient(180deg,#1a0633 0%,#0b0217 100%);z-index:99999;overflow-y:auto;padding:0;display:flex;flex-direction:column";
      m.innerHTML="<div style='width:100%;min-height:100vh;max-width:520px;margin:0 auto;padding:16px 14px 80px;color:#fff;box-sizing:border-box;display:flex;flex-direction:column'><div id='shMB'></div><button type='button' id='shMCl' style='width:100%;margin-top:12px;padding:10px;border-radius:14px;border:1.5px solid #ffd700;background:rgba(255,215,0,.15);color:#ffe875;font-weight:900;cursor:pointer'>✕ رجوع</button></div>";
      document.body.appendChild(m);
      document.getElementById("shMCl").onclick=function(){m.style.display="none";if(tm)clearInterval(tm);};
    }
    if(tm)clearInterval(tm);document.getElementById("shMB").innerHTML=b;m.style.display="block";
  }
  window.openChats=function(pin,nk){
    if(pin){openChatRoom(pin,nk||("PIN "+pin));return;}
    var h="<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:12px'>" +
      "<div style='display:flex;align-items:center;gap:8px'><div style='width:36px;height:36px;border-radius:50%;background:linear-gradient(135deg,#ffd700,#b88214);color:#260f00;font-weight:900;display:flex;align-items:center;justify-content:center;font-size:19px'>ش</div><b style='font-size:17px;color:#ffd700'>المحادثات</b></div>" +
      "<div style='display:flex;gap:8px'><button type='button' onclick='openFindUser(\"➕ إضافة صديق\")' style='background:rgba(255,215,0,.15);border:1px solid #ffd700;color:#ffe875;border-radius:50%;width:35px;height:35px;cursor:pointer;font-size:15px'>👤+</button><button type='button' onclick='openFindUser(\"🔍 بحث عن عضو\")' style='background:rgba(255,215,0,.15);border:1px solid #ffd700;color:#ffe875;border-radius:50%;width:35px;height:35px;cursor:pointer;font-size:14px'>🔍</button></div></div>" +
      "<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:12px'>" +
        "<button type='button' id='tb_all' onclick='setShTab(\"all\")' style='padding:7px 2px;border-radius:999px;border:1px solid #ffd700;background:#ffd700;color:#260f00;font-weight:900;font-size:12px;cursor:pointer'>الكل</button>" +
        "<button type='button' id='tb_ch' onclick='setShTab(\"ch\")' style='padding:7px 2px;border-radius:999px;border:1px solid rgba(255,215,0,.4);background:rgba(255,255,255,.07);color:#fff;font-weight:800;font-size:12px;cursor:pointer'>القنوات</button>" +
        "<button type='button' id='tb_pm' onclick='setShTab(\"pm\")' style='padding:7px 2px;border-radius:999px;border:1px solid rgba(255,215,0,.4);background:rgba(255,255,255,.07);color:#fff;font-weight:800;font-size:12px;cursor:pointer'>الخاص</button>" +
        "<button type='button' id='tb_rq' onclick='setShTab(\"rq\")' style='padding:7px 2px;border-radius:999px;border:1px solid rgba(255,215,0,.4);background:rgba(255,255,255,.07);color:#fff;font-weight:800;font-size:12px;cursor:pointer'>الطلبات <span id='rqCnt'></span></button>" +
      "</div><div id='shChatList' style='flex:1;min-height:62vh'><div style='text-align:center;color:#d8b4fe;padding:18px'>جاري التحميل...</div></div>";
    md(h);setShTab(curTab);
  };
  window.setShTab=function(tb){
    curTab=tb;["all","ch","pm","rq"].forEach(function(k){var b=document.getElementById("tb_"+k);if(b){b.style.background=(k===tb)?"#ffd700":"rgba(255,255,255,.07)";b.style.color=(k===tb)?"#260f00":"#fff";}});
    var box=document.getElementById("shChatList");if(!box)return;
    if(tb==="ch"){box.innerHTML="<div style='text-align:center;padding:18px'><div style='color:#ffd700;font-weight:900;margin-bottom:8px'>🎙️ قنوات ومجالس ش المباشرة</div><button type='button' onclick='document.getElementById(\"shM\").style.display=\"none\";document.querySelectorAll(\"div,button,span\").forEach(function(e){if((e.innerText||\"\").trim()===\"شات\")e.click();})' style='padding:10px 18px;border-radius:12px;border:none;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900;cursor:pointer'>دخول غرف الشات 🎙️</button></div>";return;}
    fetch("/api/social/threads").then(r=>r.json()).then(d=>{
      if(!d.ok)return;var rqEl=document.getElementById("rqCnt");if(rqEl)rqEl.innerText=(d.requests&&d.requests.length)?"("+d.requests.length+")":"";
      var bg=document.getElementById("pmBg");if(bg)bg.innerText=(d.unread||0)+(d.requests?d.requests.length:0);
      var h="";
      if(tb==="rq"){
        if(!d.requests||!d.requests.length){box.innerHTML="<div style='text-align:center;color:#cbd5e1;font-size:12px;padding:18px'>لا توجد طلبات صداقة معلقة حالياً</div>";return;}
        d.requests.forEach(u=>{h+="<div style='display:flex;justify-content:space-between;align-items:center;background:rgba(255,215,0,.12);border:1.5px solid #ffd700;border-radius:14px;padding:10px 12px;margin-bottom:8px'><div style='text-align:right'><b style='color:#fff'>"+u.nickname+" <span style='color:#ffd700;font-size:11px'>(PIN:"+u.pin+")</span></b><div style='font-size:11px;color:#d8b4fe'>طلب صداقة جديد • المستوى "+u.level+"</div></div><div style='display:flex;gap:6px'><button type='button' onclick='accShFr(\""+u.pin+"\")' style='background:#22c55e;color:#fff;border:none;border-radius:9px;padding:6px 11px;font-weight:900;cursor:pointer'>✓ قبول</button><button type='button' onclick='rejShFr(\""+u.pin+"\")' style='background:rgba(239,68,68,.25);border:1px solid #ef4444;color:#fca5a5;border-radius:9px;padding:6px 9px;cursor:pointer'>✕</button></div></div>";});
        box.innerHTML=h;return;
      }
      var list=d.threads||[];
      (d.friends||[]).forEach(f=>{if(!list.some(x=>x.pin===f.pin))list.push({pin:f.pin,nickname:f.nickname,level:f.level,last:"صديق معتمد • اضغط للمراسلة ✉️",time:"متصل 🟢",unread:0});});
      if(!list.length){box.innerHTML="<div style='text-align:center;color:#cbd5e1;font-size:12px;padding:18px'>لا توجد محادثات بعد — اضغط 👤+ بالأعلى لإضافة صديق ومراسلته!</div>";return;}
      list.forEach(it=>{
        var bd=it.unread?"<span style='background:linear-gradient(135deg,#ffd700,#b88214);color:#260f00;font-weight:900;font-size:11px;padding:2px 7px;border-radius:999px'>"+it.unread+"</span>":"";
        var lvTag=it.level>=100?"قمة ش 👑":(it.level>=80?"نخبة 💎":"المستوى "+it.level);
        h+="<div onclick='openChatRoom(\""+it.pin+"\",\""+it.nickname+"\")' style='cursor:pointer;display:flex;justify-content:space-between;align-items:center;padding:10px 8px;border-bottom:1px solid rgba(255,215,0,.15)'><div style='display:flex;align-items:center;gap:10px;text-align:right'><div style='position:relative;width:44px;height:44px;border-radius:50%;background:radial-gradient(circle,#3b1768,#160829);border:1.8px solid #ffd700;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd700;font-size:18px'>ش<span style='position:absolute;bottom:0;right:0;width:10px;height:10px;border-radius:50%;background:#22c55e;border:1.5px solid #0f031f'></span></div><div><div style='display:flex;align-items:center;gap:5px'><b style='color:#fff;font-size:14px'>"+it.nickname+"</b><span style='background:rgba(255,215,0,.18);border:1px solid rgba(255,215,0,.5);color:#ffe875;font-size:10px;padding:1px 6px;border-radius:999px'>"+lvTag+"</span></div><div style='font-size:12px;color:#cbd5e1;max-width:195px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin-top:2px'>"+it.last+"</div></div></div><div style='text-align:left'><div style='font-size:10px;color:#94a3b8;margin-bottom:4px'>"+it.time+"</div>"+bd+"</div></div>";
      });box.innerHTML=h;
    });
  };
  window.openChatRoom=function(pin,nk){
    ap=pin;md("<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:8px'><button type='button' onclick='openChats()' style='background:rgba(255,215,0,.16);border:1px solid #ffd700;color:#ffe875;border-radius:9px;padding:4px 10px;font-size:12px;cursor:pointer'>→ المحادثات</button><b style='color:#ffd700'>"+nk+" (PIN:"+pin+")</b><span style='font-size:11px;color:#4ade80'>● متصل</span></div><div id='shCb' style='height:calc(100vh - 210px);min-height:360px;overflow-y:auto;background:rgba(0,0,0,.35);border:1px solid rgba(255,215,0,.28);border-radius:15px;padding:10px;display:flex;flex-direction:column;gap:8px;margin-bottom:9px'></div><div style='display:flex;gap:7px'><input id='shIn' onkeydown='if(event.key===\"Enter\")sndShMsg()' placeholder='اكتب رسالتك هنا...' style='flex:1;padding:11px;border-radius:13px;background:#120424;border:1.5px solid #ffd700;color:#fff;text-align:right'><button type='button' onclick='sndShMsg()' style='padding:0 15px;border-radius:13px;border:none;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900;cursor:pointer'>إرسال ✉️✦</button></div>");
    ldShMsg();tm=setInterval(ldShMsg,2500);
  };
  function ldShMsg(){if(!ap)return;fetch("/api/social/chat/"+encodeURIComponent(ap)).then(r=>r.json()).then(d=>{var bx=document.getElementById("shCb");if(!bx||!d.ok)return;if(!d.msgs||!d.msgs.length){bx.innerHTML="<div style='text-align:center;color:#cbd5e1;font-size:12px;margin:auto'>ابدأ المحادثة الآن — ستصل رسالتك للطرف الثاني فوراً ✉️✨</div>";return;}var s="";d.msgs.forEach(m=>{s+=m.mine?"<div style='align-self:flex-start;max-width:80%;background:linear-gradient(135deg,#b88214,#facc15);color:#260f00;border-radius:15px 15px 15px 4px;padding:8px 11px;text-align:right'><b style='font-size:13px'>"+m.body+"</b><div style='font-size:9px;opacity:.75'>✓✓ "+m.time+"</div></div>":"<div style='align-self:flex-end;max-width:80%;background:rgba(88,28,135,.78);border:1px solid rgba(255,215,0,.4);color:#fff;border-radius:15px 15px 4px 15px;padding:8px 11px;text-align:right'><div style='font-size:13px'>"+m.body+"</div><div style='font-size:9px;color:#d8b4fe'>"+m.time+"</div></div>";});bx.innerHTML=s;bx.scrollTop=bx.scrollHeight;});}
  window.sndShMsg=function(){var i=document.getElementById("shIn"),v=(i&&i.value||"").trim();if(!v||!ap)return;i.value="";fetch("/api/social/send",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({to:ap,body:v})}).then(r=>r.json()).then(d=>{if(!d.ok)alert(d.msg||"");ldShMsg();});};
  window.accShFr=function(p){fetch("/api/social/friend/add",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:p})}).then(r=>r.json()).then(d=>{alert(d.msg||"");if(document.getElementById("shChatList"))setShTab(curTab);});};
  window.rejShFr=function(p){fetch("/api/social/friend/rej",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:p})}).then(()=>{if(document.getElementById("shChatList"))setShTab(curTab);});};
  window.openFindUser=function(ti){md("<b style='color:#ffd700'>"+ti+"</b><input oninput='srchShU(this.value)' placeholder='ابحث بالاسم أو رقم PIN...' style='width:100%;padding:10px;border-radius:11px;background:#120424;border:1.5px solid #ffd700;color:#fff;margin:9px 0;text-align:right'><div id='shUL'></div>");srchShU("");};
  window.srchShU=function(q){fetch("/api/social/users?q="+encodeURIComponent(q||"")).then(r=>r.json()).then(d=>{var b=document.getElementById("shUL");if(!b||!d.ok)return;var s="";(d.users||[]).forEach(u=>{s+="<div style='display:flex;justify-content:space-between;align-items:center;background:rgba(255,255,255,.06);border:1px solid rgba(255,215,0,.3);border-radius:11px;padding:8px 11px;margin-bottom:7px'><div style='text-align:right'><b>"+u.nickname+"</b><div style='font-size:11px;color:#ffd700'>PIN:"+u.pin+" • المستوى "+u.level+"</div></div><div style='display:flex;gap:6px'><button type='button' onclick='accShFr(\""+u.pin+"\")' style='background:rgba(255,215,0,.2);border:1px solid #ffd700;color:#ffe875;border-radius:8px;padding:5px 9px;font-weight:900;font-size:11px;cursor:pointer'>➕ إضافة</button><button type='button' onclick='openChatRoom(\""+u.pin+"\",\""+u.nickname+"\")' style='background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;border:none;border-radius:8px;padding:5px 10px;font-weight:900;font-size:11px;cursor:pointer'>✉️ مراسلة</button></div></div>";});b.innerHTML=s||"لا توجد نتائج";});};
  setInterval(function(){
    document.querySelectorAll("div,span").forEach(function(e){if(e.children.length===0&&(e.innerText||"").indexOf("1,000,000 وَهَج ش")!==-1)e.innerText="✦ بلغت القمة الإمبراطورية لـ ش (3,000,000) ✦";});
    var wr=null;document.querySelectorAll("div,button,a").forEach(function(r){var tx=r.innerText||"";if(tx.indexOf("محفظة وَهَج ش")!==-1&&tx.indexOf("ذكرياتي")===-1&&r.offsetHeight>38&&r.offsetHeight<95)wr=r;});
    if(wr&&wr.parentNode&&!document.getElementById("pmRow")){var pr=document.createElement("div");pr.id="pmRow";pr.style.cssText="display:flex;align-items:center;justify-content:space-between;padding:13px 14px;border-bottom:1px solid rgba(255,215,0,.16);cursor:pointer";pr.onclick=function(){openChats();};pr.innerHTML="<span style='color:#cbd5e1;font-size:18px;font-weight:900'>‹</span><div style='display:flex;align-items:center;gap:12px'><b style='color:#fff;font-size:15px'>المحادثات (<span id='pmBg' style='color:#ffd700'>0</span>)</b><div style='width:38px;height:38px;border-radius:50%;background:radial-gradient(circle at 30% 30%,#3b1768,#160829);border:1.5px solid #ffd700;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd700;font-size:18px'>ش</div></div>";wr.parentNode.insertBefore(pr,wr);}
    document.querySelectorAll("button,div,a").forEach(function(r){var tx=(r.innerText||"").trim();if(tx==="إرسال رسالة"&&!r.dataset.shC){r.dataset.shC="1";r.onclick=function(e){e.stopPropagation();openChats();};}if((tx.indexOf("إضافة صديق والأصدقاء")!==-1||tx.indexOf("بحث عن أصدقاء")!==-1)&&r.offsetHeight>=38&&r.offsetHeight<=95&&!r.dataset.shF){r.dataset.shF="1";r.addEventListener("click",function(){openFindUser(tx);});}});
    document.querySelectorAll("input").forEach(function(inp){
      if(inp.dataset.shPinHook)return;var box=inp.closest("div");while(box&&box.parentNode&&(box.innerText||"").indexOf("إضافة صديق أو تصويت")===-1&&box!==document.body)box=box.parentNode;if(!box||box===document.body)return;inp.dataset.shPinHook="1";
      var res=document.createElement("div");res.style.marginTop="10px";box.appendChild(res);
      inp.addEventListener("input",function(){var v=(inp.value||"").trim();if(!v){res.innerHTML="";return;}fetch("/api/social/card/"+encodeURIComponent(v)).then(r=>r.json()).then(u=>{if(!u.ok){res.innerHTML="<div style='color:#fca5a5;font-size:12px;text-align:center'>لا يوجد عضو بهذا الرمز</div>";return;}var av=u.avatar?"<img src='"+u.avatar+"' style='width:48px;height:48px;border-radius:50%;object-fit:cover;border:2px solid #ffd700'>":"<div style='width:48px;height:48px;border-radius:50%;background:radial-gradient(circle,#3b1768,#160829);border:2px solid #ffd700;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd700;font-size:20px'>ش</div>";res.innerHTML="<div style='background:rgba(255,255,255,.07);border:1.5px solid #ffd700;border-radius:16px;padding:11px;display:flex;justify-content:space-between;align-items:center'><div style='display:flex;align-items:center;gap:10px;text-align:right'>"+av+"<div><b style='color:#fff'>"+u.nickname+"</b><div style='font-size:11px;color:#ffd700'>PIN:"+u.pin+" • المستوى "+u.level+"</div></div></div><div style='display:flex;flex-direction:column;gap:5px'><button type='button' onclick='accShFr(\""+u.pin+"\")' style='background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;border:none;border-radius:8px;padding:4px 9px;font-size:11px;font-weight:900;cursor:pointer'>➕ إضافة</button><button type='button' onclick='openChatRoom(\""+u.pin+"\",\""+u.nickname+"\")' style='background:rgba(255,215,0,.2);border:1px solid #ffd700;color:#ffe875;border-radius:8px;padding:4px 9px;font-size:11px;font-weight:900;cursor:pointer'>✉️ مراسلة</button></div></div>";});});
    });
  },400);
})();
window.openShNotifs=function(){
  fetch("/api/social/threads").then(r=>r.json()).then(d=>{
    var h="<div style='display:flex;align-items:center;gap:8px;margin-bottom:12px'><div style='width:34px;height:34px;border-radius:50%;background:linear-gradient(135deg,#ffd700,#b88214);color:#260f00;font-weight:900;display:flex;align-items:center;justify-content:center;font-size:18px'>ش</div><b style='font-size:17px;color:#ffd700'>🔔 التنبيهات وآخر الزوار</b></div>";
    var has=false;
    (d.requests||[]).forEach(u=>{has=true;h+="<div style='display:flex;justify-content:space-between;align-items:center;background:rgba(255,215,0,.14);border:1.5px solid #ffd700;border-radius:13px;padding:10px;margin-bottom:8px'><div style='text-align:right'><b>➕ طلب صداقة من "+u.nickname+"</b><div style='font-size:11px;color:#ffd700'>PIN:"+u.pin+" • المستوى "+u.level+"</div></div><button type='button' onclick='accShFr(\""+u.pin+"\");openShNotifs()' style='background:#22c55e;color:#fff;border:none;border-radius:9px;padding:6px 11px;font-weight:900;cursor:pointer'>✓ قبول</button></div>";});
    (d.threads||[]).filter(x=>x.unread).forEach(t=>{has=true;h+="<div onclick='openChatRoom(\""+t.pin+"\",\""+t.nickname+"\")' style='cursor:pointer;display:flex;justify-content:space-between;align-items:center;background:rgba(168,85,247,.2);border:1px solid #ffd700;border-radius:13px;padding:10px;margin-bottom:8px'><div style='text-align:right'><b>✉️ رسالة جديدة من "+t.nickname+"</b><div style='font-size:12px;color:#cbd5e1'>"+t.last+"</div></div><span style='color:#ffd700;font-size:12px;font-weight:900'>رد ←</span></div>";});
    if(!has)h+="<div style='text-align:center;color:#cbd5e1;padding:18px'>لا توجد تنبيهات جديدة حالياً • حسابك متألق ✨</div>";
    var m=document.getElementById("shM");if(!m)openChats();document.getElementById("shMB").innerHTML=h;document.getElementById("shM").style.display="block";
  });
};
setInterval(function(){
  fetch("/api/social/threads").then(r=>r.json()).then(d=>{if(!d.ok)return;var tot=(d.unread||0)+(d.requests?d.requests.length:0);var bg=document.getElementById("pmBg");if(bg)bg.innerText=d.unread||0;document.querySelectorAll("div,span,b").forEach(e=>{if(e.children.length===0){var tx=(e.innerText||"").trim();if(tx.indexOf("التنبيهات وآخر الزوار (")===0)e.innerText="التنبيهات وآخر الزوار ("+tot+")";if(tx.indexOf("إضافة صديق والأصدقاء (")===0)e.innerText="إضافة صديق والأصدقاء ("+(d.friends?d.friends.length:0)+")";}});}).catch(()=>{});
  document.querySelectorAll("div,button,a").forEach(r=>{if(r.dataset.icAll)return;var tx=(r.innerText||"").trim();if(r.offsetHeight>=38&&r.offsetHeight<=95){if(tx.indexOf("التنبيهات وآخر الزوار")!==-1){r.dataset.icAll="1";r.addEventListener("click",openShNotifs);}else if(tx.indexOf("من بالجوار")!==-1){r.dataset.icAll="1";r.addEventListener("click",()=>openFindUser("📍 المتصلون بالجوار"));}else if(tx.indexOf("دعوة الأصدقاء")!==-1){r.dataset.icAll="1";r.addEventListener("click",()=>{if(navigator.clipboard)navigator.clipboard.writeText(location.origin);alert("تم نسخ رابط دعوة منصة ش بنجاح:\n"+location.origin);});}else if(tx.indexOf("قائمة الصدارة")!==-1){r.dataset.icAll="1";r.addEventListener("click",()=>openFindUser("🏆 أبطال وصدارة ش"));}}});
},3500);
window.openFindUser=function(ti){
  var h="<div style='display:flex;align-items:center;gap:9px;margin-bottom:12px'><div style='width:36px;height:36px;border-radius:50%;background:linear-gradient(135deg,#ffd700,#b88214);color:#260f00;font-weight:900;display:flex;align-items:center;justify-content:center;font-size:18px'>🔍</div><b style='font-size:17px;color:#ffd700'>"+ti+"</b></div>" +
    "<input oninput='srchShU(this.value)' placeholder='اكتب الاسم (أحمد، عبدالله، علي...) أو رقم PIN...' style='width:100%;padding:12px;border-radius:14px;background:#120424;border:1.8px solid #ffd700;color:#fff;margin-bottom:12px;text-align:right;font-size:14px;box-sizing:border-box'>" +
    "<div id='shUL'><div style='text-align:center;padding:28px 14px;background:rgba(255,255,255,.04);border:1px dashed rgba(255,215,0,.35);border-radius:16px'><div style='font-size:34px;margin-bottom:8px'>🔎✨</div><b style='color:#ffe875;font-size:14px'>اكتب اسم العضو أو رقم PIN للبحث عنه</b><div style='font-size:12px;color:#cbd5e1;margin-top:4px'>حمايةً لخصوصية الأعضاء، لا تظهر أي حسابات إلا عند البحث عنها</div></div></div>";
  var m=document.getElementById("shM");if(!m)openChats();document.getElementById("shMB").innerHTML=h;document.getElementById("shM").style.display="block";
};
window.srchShU=function(q){
  var b=document.getElementById("shUL");if(!b)return;
  if(!(q||"").trim()){b.innerHTML="<div style='text-align:center;padding:28px 14px;background:rgba(255,255,255,.04);border:1px dashed rgba(255,215,0,.35);border-radius:16px'><div style='font-size:34px;margin-bottom:8px'>🔎✨</div><b style='color:#ffe875;font-size:14px'>اكتب اسم العضو أو رقم PIN للبحث عنه</b></div>";return;}
  fetch("/api/social/users?q="+encodeURIComponent(q.trim())).then(r=>r.json()).then(d=>{
    if(!d.ok)return;var s="";
    (d.users||[]).forEach(u=>{
      var lockBadge=u.pm_mode==="friends"?"<span style='background:rgba(239,68,68,.2);border:1px solid #f87171;color:#fca5a5;font-size:10px;padding:2px 7px;border-radius:999px'>🛡️ للأصدقاء فقط</span>":"<span style='background:rgba(34,197,94,.2);border:1px solid #4ade80;color:#86efac;font-size:10px;padding:2px 7px;border-radius:999px'>🌐 مفتوح</span>";
      var frBtn=u.friend_status==="accepted"?"<span style='color:#4ade80;font-size:11px;font-weight:900;padding:5px 8px'>✓ صديقك</span>":"<button type='button' onclick='accShFr(\""+u.pin+"\")' style='background:rgba(255,215,0,.2);border:1px solid #ffd700;color:#ffe875;border-radius:9px;padding:6px 10px;font-weight:900;font-size:11px;cursor:pointer'>➕ إضافة</button>";
      s+="<div style='display:flex;justify-content:space-between;align-items:center;background:rgba(255,255,255,.07);border:1.5px solid rgba(255,215,0,.4);border-radius:15px;padding:11px;margin-bottom:8px'><div style='display:flex;align-items:center;gap:10px;text-align:right'><div style='width:42px;height:42px;border-radius:50%;background:radial-gradient(circle,#3b1768,#160829);border:1.5px solid #ffd700;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd700;font-size:18px'>ش</div><div><div style='display:flex;align-items:center;gap:6px'><b style='color:#fff;font-size:14px'>"+u.nickname+"</b>"+lockBadge+"</div><div style='font-size:11px;color:#ffd700;margin-top:2px'>PIN:"+u.pin+" • المستوى "+u.level+"</div></div></div><div style='display:flex;gap:6px;align-items:center'>"+frBtn+"<button type='button' onclick='openChatRoom(\""+u.pin+"\",\""+u.nickname+"\")' style='background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;border:none;border-radius:9px;padding:6px 11px;font-weight:900;font-size:11px;cursor:pointer'>✉️ مراسلة</button></div></div>";
    });b.innerHTML=s||"<div style='text-align:center;color:#fca5a5;padding:16px'>لا يوجد عضو مطابق لهذا الاسم أو الرمز</div>";
  });
};
window.sndShMsg=function(){
  var i=document.getElementById("shIn"),v=(i&&i.value||"").trim();if(!v)return;
  var p=document.querySelector("#shM b");var mPin=p?(p.innerText.match(/PIN:([^\)]+)/)||[])[1]:"";if(!mPin)return;
  i.value="";
  fetch("/api/social/send",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({to:mPin,body:v})}).then(r=>r.json()).then(d=>{
    if(!d.ok){
      var bx=document.getElementById("shCb");
      if(bx&&d.locked){bx.innerHTML="<div style='margin:auto;text-align:center;padding:16px;background:rgba(239,68,68,.14);border:1.5px solid #f87171;border-radius:16px'><div style='font-size:32px;margin-bottom:6px'>🛡️🔒</div><b style='color:#fca5a5;font-size:13px'>"+d.msg+"</b><br><button type='button' onclick='accShFr(\""+d.pin+"\")' style='margin-top:10px;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;border:none;border-radius:10px;padding:8px 14px;font-weight:900;cursor:pointer'>➕ إرسال طلب صداقة الآن</button></div>";}
      else alert(d.msg||"");
    }
  });
};
window.openShPrivacy=function(){
  fetch("/api/social/privacy").then(r=>r.json()).then(d=>{
    var mdMode=d.pm_mode||"all";
    var h="<div style='display:flex;align-items:center;gap:9px;margin-bottom:14px'><div style='width:38px;height:38px;border-radius:50%;background:linear-gradient(135deg,#ffd700,#b88214);color:#260f00;font-weight:900;display:flex;align-items:center;justify-content:center;font-size:19px'>🛡️</div><b style='font-size:17px;color:#ffd700'>إعدادات الخصوصية ومنع الإزعاج</b></div>" +
      "<div style='font-size:12px;color:#d8b4fe;margin-bottom:12px'>اختر من يستطيع إرسال رسائل خاصة إليك:</div>" +
      "<div onclick='setShPriv(\"all\")' style='cursor:pointer;display:flex;justify-content:space-between;align-items:center;padding:13px;border-radius:15px;margin-bottom:10px;background:"+(mdMode==="all"?"rgba(34,197,94,.18)":"rgba(255,255,255,.05)")+";border:1.8px solid "+(mdMode==="all"?"#4ade80":"rgba(255,215,0,.3)")+"'><div style='display:flex;align-items:center;gap:10px;text-align:right'><span style='font-size:24px'>🌐</span><div><b style='color:#fff;font-size:14px'>الجميع (مفتوح)</b><div style='font-size:11px;color:#cbd5e1'>يمكن لأي عضو يبحث عن اسمك مراسلتك</div></div></div><b style='color:#4ade80;font-size:16px'>"+(mdMode==="all"?"✓":"")+"</b></div>" +
      "<div onclick='setShPriv(\"friends\")' style='cursor:pointer;display:flex;justify-content:space-between;align-items:center;padding:13px;border-radius:15px;background:"+(mdMode==="friends"?"rgba(255,215,0,.18)":"rgba(255,255,255,.05)")+";border:1.8px solid "+(mdMode==="friends"?"#ffd700":"rgba(255,215,0,.3)")+"'><div style='display:flex;align-items:center;gap:10px;text-align:right'><span style='font-size:24px'>🛡️</span><div><b style='color:#ffe875;font-size:14px'>الأصدقاء المعتمدون فقط (منع الإزعاج)</b><div style='font-size:11px;color:#cbd5e1'>لا يستطيع مراسلتك إلا أصدقاؤك المضافون فقط</div></div></div><b style='color:#ffd700;font-size:16px'>"+(mdMode==="friends"?"✓":"")+"</b></div>";
    var m=document.getElementById("shM");if(!m)openChats();document.getElementById("shMB").innerHTML=h;document.getElementById("shM").style.display="block";
  });
};
window.setShPriv=function(mode){fetch("/api/social/privacy",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pm_mode:mode})}).then(()=>openShPrivacy());};
setInterval(function(){
  document.querySelectorAll("div,button,a").forEach(r=>{if(r.dataset.prHook)return;var tx=(r.innerText||"").trim();if((tx.indexOf("إعدادات الخصوصية")!==-1||tx.indexOf("الخصوصية والأمان")!==-1)&&r.offsetHeight>=38&&r.offsetHeight<=95){r.dataset.prHook="1";r.addEventListener("click",openShPrivacy);}});
},1200);
window.openChatRoom=function(pin,nk){
  var b="<div style='display:flex;justify-content:space-between;align-items:center;padding-bottom:10px;border-bottom:1px solid rgba(255,215,0,.25);margin-bottom:8px'>" +
    "<button type='button' onclick='openChats()' style='background:rgba(255,215,0,.16);border:1px solid #ffd700;color:#ffe875;border-radius:10px;padding:6px 11px;font-size:12px;font-weight:900;cursor:pointer'>→ المحادثات</button>" +
    "<div id='shPeerHdr' style='display:flex;align-items:center;gap:9px;text-align:right'><div><b style='color:#fff;font-size:15px'>"+nk+"</b><div style='font-size:11px;color:#ffd700'>PIN:"+pin+" • ● متصل</div></div><div style='width:42px;height:42px;border-radius:50%;background:radial-gradient(circle,#3b1768,#160829);border:2px solid #ffd700;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd700;font-size:18px'>ش</div></div></div>" +
    "<div id='shCb' data-pin='"+pin+"' style='height:calc(100vh - 220px);min-height:350px;overflow-y:auto;background:rgba(0,0,0,.35);border:1px solid rgba(255,215,0,.28);border-radius:16px;padding:10px;display:flex;flex-direction:column;gap:9px;margin-bottom:9px'></div>" +
    "<div style='display:flex;gap:6px;align-items:center'>" +
      "<input type='file' id='shMediaIn' accept='image/*,video/*' style='display:none' onchange='sndShMedia(this)'>" +
      "<button type='button' onclick='document.getElementById(\"shMediaIn\").click()' title='إرسال صورة أو فيديو' style='width:44px;height:44px;border-radius:13px;border:1.5px solid #ffd700;background:rgba(255,215,0,.15);color:#ffe875;font-size:19px;cursor:pointer;flex-shrink:0'>📎</button>" +
      "<input id='shIn' onkeydown='if(event.key===\"Enter\")sndShMsg()' placeholder='اكتب رسالتك هنا...' style='flex:1;padding:11px;border-radius:13px;background:#120424;border:1.5px solid #ffd700;color:#fff;text-align:right'>" +
      "<button type='button' onclick='sndShMsg()' style='height:44px;padding:0 15px;border-radius:13px;border:none;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900;cursor:pointer;flex-shrink:0'>إرسال ✉️✦</button>" +
    "</div>";
  var m=document.getElementById("shM");if(!m)openChats();document.getElementById("shMB").innerHTML=b;document.getElementById("shM").style.display="block";
  if(window._shTm)clearInterval(window._shTm);ldShMediaChat(pin);window._shTm=setInterval(function(){ldShMediaChat(pin);},2500);
};
function ldShMediaChat(pin){
  var bx=document.getElementById("shCb");if(!bx)return;
  fetch("/api/social/chat/"+encodeURIComponent(pin)).then(r=>r.json()).then(d=>{
    if(!d.ok)return;
    if(d.peer){
      var p=d.peer,rk=p.level>=100?"قمة ش 👑":(p.level>=80?"نخبة 💎":"المستوى "+p.level);
      var av=p.avatar?"<img src='"+p.avatar+"' style='width:44px;height:44px;border-radius:50%;object-fit:cover;border:2px solid #ffd700'>":"<div style='width:44px;height:44px;border-radius:50%;background:radial-gradient(circle,#3b1768,#160829);border:2px solid #ffd700;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd700;font-size:19px'>ش</div>";
      var hd=document.getElementById("shPeerHdr");if(hd)hd.innerHTML="<div><div style='display:flex;align-items:center;gap:5px;justify-content:flex-end'><span style='background:rgba(255,215,0,.18);border:1px solid #ffd700;color:#ffe875;font-size:10px;padding:1px 7px;border-radius:999px'>"+rk+"</span><b style='color:#fff;font-size:15px'>"+p.nickname+"</b></div><div style='font-size:11px;color:#4ade80;margin-top:2px'>● متصل • المستوى "+p.level+"</div></div>"+av;
    }
    if(!d.msgs||!d.msgs.length){bx.innerHTML="<div style='text-align:center;color:#cbd5e1;font-size:12px;margin:auto'>ابدأ المحادثة الآن — أرسل نصاً أو صورة أو مقطع فيديو ✨</div>";return;}
    var s="";d.msgs.forEach(m=>{
      var mdHtml="";
      if(m.media_url){mdHtml=m.media_type==="video"?"<video src='"+m.media_url+"' controls style='max-width:100%;max-height:220px;border-radius:11px;margin-bottom:5px;display:block'></video>":"<img src='"+m.media_url+"' onclick='window.open(this.src)' style='max-width:100%;max-height:220px;border-radius:11px;margin-bottom:5px;display:block;cursor:pointer'>";}
      var txt=m.body?"<div style='font-size:13px'>"+m.body+"</div>":"";
      s+=m.mine?"<div style='align-self:flex-start;max-width:80%;background:linear-gradient(135deg,#b88214,#facc15);color:#260f00;border-radius:16px 16px 16px 4px;padding:8px 11px;text-align:right;font-weight:700'>"+mdHtml+txt+"<div style='font-size:9px;opacity:.75;margin-top:2px'>✓✓ "+m.time+"</div></div>":"<div style='align-self:flex-end;max-width:80%;background:rgba(88,28,135,.82);border:1px solid rgba(255,215,0,.45);color:#fff;border-radius:16px 16px 4px 16px;padding:8px 11px;text-align:right'>"+mdHtml+txt+"<div style='font-size:9px;color:#d8b4fe;margin-top:2px'>"+m.time+"</div></div>";
    });bx.innerHTML=s;bx.scrollTop=bx.scrollHeight;
  });
}
window.sndShMsg=function(){var bx=document.getElementById("shCb"),i=document.getElementById("shIn"),v=(i&&i.value||"").trim(),p=bx?bx.dataset.pin:"";if(!v||!p)return;i.value="";fetch("/api/social/send",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({to:p,body:v})}).then(r=>r.json()).then(d=>{if(!d.ok)alert(d.msg||"");ldShMediaChat(p);});};
window.sndShMedia=function(inp){var bx=document.getElementById("shCb"),p=bx?bx.dataset.pin:"";if(!inp.files||!inp.files[0]||!p)return;var fd=new FormData();fd.append("to",p);fd.append("file",inp.files[0]);inp.value="";fetch("/api/social/send_media",{method:"POST",body:fd}).then(r=>r.json()).then(d=>{if(!d.ok)alert(d.msg||"");ldShMediaChat(p);});};
window.openChatRoom=function(pin,nk){
  var b="<div style='display:flex;justify-content:space-between;align-items:center;padding:6px 4px 10px;border-bottom:1px solid rgba(255,215,0,.22);margin-bottom:8px'>" +
    "<div style='display:flex;align-items:center;gap:10px'>" +
      "<button type='button' onclick='openChats()' style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900;cursor:pointer;padding:2px 6px'>→</button>" +
      "<div id='shPeerHdr' style='text-align:right'><b style='color:#fff;font-size:15px'>"+nk+"</b><div style='font-size:11px;color:#4ade80'>● متصل الآن</div></div>" +
    "</div>" +
    "<button type='button' onclick='visitShProfile(\""+pin+"\")' style='background:none;border:none;color:#ffd700;font-size:21px;font-weight:900;cursor:pointer;padding:2px 8px'>⋮</button></div>" +
    "<div id='shCb' data-pin='"+pin+"' style='height:calc(100vh - 185px);min-height:380px;overflow-y:auto;padding:8px 6px;display:flex;flex-direction:column;gap:4px;margin-bottom:8px'></div>" +
    "<div style='display:flex;gap:8px;align-items:center;background:rgba(255,255,255,.06);border:1.5px solid rgba(255,215,0,.45);border-radius:999px;padding:5px 8px'>" +
      "<button type='button' onclick='sndShMsg()' style='width:36px;height:36px;border-radius:50%;border:none;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900;font-size:15px;cursor:pointer;flex-shrink:0'>➤</button>" +
      "<input id='shIn' onkeydown='if(event.key===\"Enter\")sndShMsg()' placeholder='رسالتك...' style='flex:1;background:transparent;border:none;outline:none;color:#fff;text-align:right;font-size:14px;padding:4px 6px'>" +
      "<input type='file' id='shMediaIn' accept='image/*,video/*' style='display:none' onchange='sndShMedia(this)'>" +
      "<button type='button' onclick='document.getElementById(\"shMediaIn\").click()' title='إرسال صورة أو فيديو' style='width:34px;height:34px;border-radius:50%;border:1px solid rgba(255,215,0,.5);background:rgba(255,215,0,.14);color:#ffe875;font-size:19px;font-weight:900;cursor:pointer;flex-shrink:0'>+</button>" +
    "</div>";
  var m=document.getElementById("shM");if(!m)openChats();document.getElementById("shMB").innerHTML=b;document.getElementById("shM").style.display="block";
  if(window._shTm)clearInterval(window._shTm);ldShMediaChat(pin);window._shTm=setInterval(function(){ldShMediaChat(pin);},2500);
};
window.ldShMediaChat=function(pin){
  var bx=document.getElementById("shCb");if(!bx)return;
  fetch("/api/social/chat/"+encodeURIComponent(pin)).then(r=>r.json()).then(d=>{
    if(!d.ok)return;
    var p=d.peer||{nickname:"عضو",level:1,avatar:""},me=d.me||{nickname:"أنا",level:1,avatar:""};
    var hd=document.getElementById("shPeerHdr");
    if(hd)hd.innerHTML="<b style='color:#fff;font-size:16px'>"+p.nickname+"</b><div style='font-size:11px;color:#cbd5e1'>المستوى "+p.level+" • متصل الآن 🟢</div>";
    if(!d.msgs||!d.msgs.length){bx.innerHTML="<div style='margin:auto;text-align:center;color:#cbd5e1;font-size:12px'>ابدأ المحادثة الآن ✨</div>";return;}
    var s="<div style='align-self:center;background:rgba(255,255,255,.1);color:#e2e8f0;font-size:11px;padding:3px 14px;border-radius:999px;margin:6px 0 10px'>اليوم</div>";
    var prevMine=null;
    d.msgs.forEach(function(m){
      var isFirst=(prevMine!==m.mine);prevMine=m.mine;
      var u=m.mine?me:p,rk=u.level>=100?"👑":(u.level>=80?"💎":"⭐");
      var av=u.avatar?"<img src='"+u.avatar+"' style='width:38px;height:38px;border-radius:50%;object-fit:cover;border:1.5px solid #ffd700'>":"<div style='width:38px;height:38px;border-radius:50%;background:radial-gradient(circle,#3b1768,#160829);border:1.5px solid #ffd700;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd700;font-size:16px'>ش</div>";
      var mdH=m.media_url?(m.media_type==="video"?"<video src='"+m.media_url+"' controls style='max-width:210px;border-radius:12px;margin-bottom:4px;display:block'></video>":"<img src='"+m.media_url+"' onclick='window.open(this.src)' style='max-width:210px;border-radius:12px;margin-bottom:4px;display:block;cursor:pointer'>"):"";
      var txH=m.body?"<span style='font-size:14px;line-height:1.45'>"+m.body+"</span>":"";
      if(m.mine){
        if(isFirst)s+="<div style='display:flex;align-items:center;gap:8px;align-self:flex-start;margin-top:8px'>"+av+"<b style='color:#fff;font-size:13px'>"+u.nickname+" "+rk+" <span style='color:#ffd700;font-size:11px'>"+u.level+"</span></b></div>";
        s+="<div style='align-self:flex-start;margin-right:46px;max-width:74%;background:rgba(255,215,0,.16);border:1px solid rgba(255,215,0,.45);color:#fff;border-radius:16px;padding:7px 12px;text-align:right;margin-bottom:2px'>"+mdH+txH+" <span style='font-size:10px;color:#ffe875;margin-right:6px'>"+m.time+"</span></div>";
      }else{
        if(isFirst)s+="<div style='display:flex;align-items:center;gap:8px;align-self:flex-end;margin-top:8px'><b style='color:#fff;font-size:13px'><span style='color:#d8b4fe;font-size:11px'>"+u.level+"</span> "+rk+" "+u.nickname+"</b>"+av+"</div>";
        s+="<div style='align-self:flex-end;margin-left:46px;max-width:74%;background:rgba(88,28,135,.55);border:1px solid rgba(216,180,254,.3);color:#fff;border-radius:16px;padding:7px 12px;text-align:right;margin-bottom:2px'>"+mdH+txH+" <span style='font-size:10px;color:#cbd5e1;margin-right:6px'>"+m.time+"</span></div>";
      }
    });
    bx.innerHTML=s;bx.scrollTop=bx.scrollHeight;
  });
};
