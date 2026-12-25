(function(){
  var ap="",tm=null,curTab="all";
  function md(t,b){
    var m=document.getElementById("shM");
    if(!m){m=document.createElement("div");m.id="shM";m.onclick=function(e){if(e.target===m){m.style.display="none";if(tm)clearInterval(tm);}};m.style.cssText="display:none;position:fixed;inset:0;background:rgba(10,2,22,.95);backdrop-filter:blur(10px);z-index:99999;overflow-y:auto;padding:10px";m.innerHTML="<div style='max-width:430px;margin:0 auto;background:radial-gradient(circle at 50% 0%,#35125c,#0f031f);border:1.8px solid #ffd700;border-radius:24px;padding:14px 12px;color:#fff'><div id='shMB'></div><button type='button' id='shMCl' style='width:100%;margin-top:12px;padding:10px;border-radius:14px;border:1.5px solid #ffd700;background:rgba(255,215,0,.15);color:#ffe875;font-weight:900;cursor:pointer'>✕ إغلاق</button></div>";document.body.appendChild(m);document.getElementById("shMCl").onclick=function(){m.style.display="none";if(tm)clearInterval(tm);};}
    if(tm)clearInterval(tm);document.getElementById("shMB").innerHTML=b;m.style.display="block";
  }
  window.openWp=function(pin,nk){
    if(pin){openWpChat(pin,nk||("PIN "+pin));return;}
    var hdr="<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:12px'>" +
      "<div style='display:flex;align-items:center;gap:8px'><div style='width:34px;height:34px;border-radius:50%;background:linear-gradient(135deg,#ffd700,#b88214);color:#260f00;font-weight:900;display:flex;align-items:center;justify-content:center;font-size:18px;box-shadow:0 0 10px rgba(255,215,0,.5)'>ش</div><b style='font-size:17px;color:#ffd700'>المحادثات</b></div>" +
      "<div style='display:flex;gap:8px'><button type='button' onclick='openUsrs(\"➕ إضافة صديق\")' style='background:rgba(255,215,0,.15);border:1px solid #ffd700;color:#ffe875;border-radius:50%;width:34px;height:34px;cursor:pointer;font-size:15px'>👤+</button><button type='button' onclick='openUsrs(\"🔍 بحث عن عضو\")' style='background:rgba(255,215,0,.15);border:1px solid #ffd700;color:#ffe875;border-radius:50%;width:34px;height:34px;cursor:pointer;font-size:14px'>🔍</button></div></div>" +
      "<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:12px'>" +
        "<button type='button' id='tb_all' onclick='setWpTab(\"all\")' style='padding:7px 2px;border-radius:999px;border:1px solid #ffd700;background:#ffd700;color:#260f00;font-weight:900;font-size:12px;cursor:pointer'>الكل</button>" +
        "<button type='button' id='tb_ch' onclick='setWpTab(\"ch\")' style='padding:7px 2px;border-radius:999px;border:1px solid rgba(255,215,0,.4);background:rgba(255,255,255,.07);color:#fff;font-weight:800;font-size:12px;cursor:pointer'>القنوات</button>" +
        "<button type='button' id='tb_pm' onclick='setWpTab(\"pm\")' style='padding:7px 2px;border-radius:999px;border:1px solid rgba(255,215,0,.4);background:rgba(255,255,255,.07);color:#fff;font-weight:800;font-size:12px;cursor:pointer'>الخاص</button>" +
        "<button type='button' id='tb_rq' onclick='setWpTab(\"rq\")' style='padding:7px 2px;border-radius:999px;border:1px solid rgba(255,215,0,.4);background:rgba(255,255,255,.07);color:#fff;font-weight:800;font-size:12px;cursor:pointer'>الطلبات <span id='rqCnt'></span></button>" +
      "</div><div id='wpListArea'><div style='text-align:center;color:#d8b4fe;padding:18px'>جاري التحميل...</div></div>";
    md("",hdr);setWpTab(curTab);
  };
  window.setWpTab=function(tb){
    curTab=tb;["all","ch","pm","rq"].forEach(function(k){var b=document.getElementById("tb_"+k);if(b){b.style.background=(k===tb)?"#ffd700":"rgba(255,255,255,.07)";b.style.color=(k===tb)?"#260f00":"#fff";}});
    var box=document.getElementById("wpListArea");if(!box)return;
    if(tb==="ch"){box.innerHTML="<div style='text-align:center;padding:18px'><div style='color:#ffd700;font-weight:900;margin-bottom:8px'>🎙️ قنوات ومجالس ش المباشرة</div><button type='button' onclick='document.getElementById(\"shM\").style.display=\"none\";document.querySelectorAll(\"div,button,span\").forEach(function(e){if((e.innerText||\"\").trim()===\"شات\")e.click();})' style='padding:10px 18px;border-radius:12px;border:none;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900;cursor:pointer'>دخول غرف الشات 🎙️</button></div>";return;}
    fetch("/vip/pm/threads").then(function(r){return r.json();}).then(function(d){
      if(!d.ok)return;var rqEl=document.getElementById("rqCnt");if(rqEl)rqEl.innerText=(d.requests&&d.requests.length)?"("+d.requests.length+")":"";
      var bg=document.getElementById("pmBg");if(bg)bg.innerText=(d.unread||0)+(d.requests?d.requests.length:0);
      var h="";
      if(tb==="rq"){
        if(!d.requests||!d.requests.length){box.innerHTML="<div style='text-align:center;color:#cbd5e1;font-size:12px;padding:18px'>لا توجد طلبات صداقة معلقة حالياً</div>";return;}
        d.requests.forEach(function(u){h+="<div style='display:flex;justify-content:space-between;align-items:center;background:rgba(255,215,0,.12);border:1.5px solid #ffd700;border-radius:14px;padding:10px 12px;margin-bottom:8px'><div style='text-align:right'><b style='color:#fff'>"+u.nickname+" <span style='color:#ffd700;font-size:11px'>(PIN:"+u.pin+")</span></b><div style='font-size:11px;color:#d8b4fe'>طلب صداقة جديد • المستوى "+u.level+"</div></div><div style='display:flex;gap:6px'><button type='button' onclick='accFr(\""+u.pin+"\")' style='background:#22c55e;color:#fff;border:none;border-radius:9px;padding:6px 11px;font-weight:900;cursor:pointer'>✓ قبول</button><button type='button' onclick='rejFr(\""+u.pin+"\")' style='background:rgba(239,68,68,.25);border:1px solid #ef4444;color:#fca5a5;border-radius:9px;padding:6px 9px;cursor:pointer'>✕</button></div></div>";});
        box.innerHTML=h;return;
      }
      var list=d.threads||[];
      (d.friends||[]).forEach(function(f){if(!list.some(function(x){return x.pin===f.pin;}))list.push({pin:f.pin,nickname:f.nickname,level:f.level,last:"صديق معتمد • اضغط للمراسلة ✉️",time:"متصل 🟢",unread:0});});
      if(!list.length){box.innerHTML="<div style='text-align:center;color:#cbd5e1;font-size:12px;padding:18px'>لا توجد محادثات بعد — اضغط 👤+ بالأعلى لإضافة صديق ومراسلته!</div>";return;}
      list.forEach(function(it){
        var bd=it.unread?"<span style='background:linear-gradient(135deg,#ffd700,#b88214);color:#260f00;font-weight:900;font-size:11px;padding:2px 7px;border-radius:999px'>"+it.unread+"</span>":"";
        var lvTag=it.level>=100?"قمة ش 👑":(it.level>=80?"نخبة 💎":"المستوى "+it.level);
        h+="<div onclick='openWpChat(\""+it.pin+"\",\""+it.nickname+"\")' style='cursor:pointer;display:flex;justify-content:space-between;align-items:center;padding:10px 8px;border-bottom:1px solid rgba(255,215,0,.15)'>" +
           "<div style='display:flex;align-items:center;gap:10px;text-align:right'><div style='position:relative;width:44px;height:44px;border-radius:50%;background:radial-gradient(circle,#3b1768,#160829);border:1.8px solid #ffd700;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd700;font-size:18px'>ش<span style='position:absolute;bottom:0;right:0;width:10px;height:10px;border-radius:50%;background:#22c55e;border:1.5px solid #0f031f'></span></div>" +
           "<div><div style='display:flex;align-items:center;gap:5px'><b style='color:#fff;font-size:14px'>"+it.nickname+"</b><span style='background:rgba(255,215,0,.18);border:1px solid rgba(255,215,0,.5);color:#ffe875;font-size:10px;padding:1px 6px;border-radius:999px'>"+lvTag+"</span></div><div style='font-size:12px;color:#cbd5e1;max-width:195px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin-top:2px'>"+it.last+"</div></div></div>" +
           "<div style='text-align:left'><div style='font-size:10px;color:#94a3b8;margin-bottom:4px'>"+it.time+"</div>"+bd+"</div></div>";
      });box.innerHTML=h;
    });
  };
  window.accFr=function(p){fetch("/vip/friend/add",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:p})}).then(r=>r.json()).then(d=>{alert(d.msg||"");setWpTab(curTab);});};
  window.rejFr=function(p){fetch("/vip/friend/reject",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:p})}).then(()=>setWpTab(curTab));};
})();
(function(){
  window.visitShProfile=function(pin){
    fetch("/vip/user/card/"+encodeURIComponent(pin)).then(r=>r.json()).then(u=>{
      if(!u.ok)return;
      var av=u.avatar?"<img src='"+u.avatar+"' style='width:74px;height:74px;border-radius:50%;object-fit:cover;border:2.5px solid #ffd700'>":"<div style='width:74px;height:74px;border-radius:50%;background:radial-gradient(circle,#3b1768,#160829);border:2.5px solid #ffd700;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd700;font-size:32px;margin:0 auto'>ش</div>";
      var rk=u.level>=100?"قمة ش 👑":(u.level>=80?"نخبة القمة 💎":"المستوى "+u.level);
      var btnFr=u.friend_status==="accepted"?"<span style='background:rgba(34,197,94,.2);border:1px solid #22c55e;color:#4ade80;padding:8px 12px;border-radius:11px;font-weight:900;font-size:12px'>✓ صديق معتمد</span>":"<button type='button' onclick='accFr(\""+u.pin+"\");visitShProfile(\""+u.pin+"\")' style='background:rgba(255,215,0,.18);border:1.5px solid #ffd700;color:#ffe875;padding:8px 13px;border-radius:11px;font-weight:900;font-size:12px;cursor:pointer'>➕ إضافة صديق</button>";
      var h="<div style='text-align:center;padding:8px 4px'>"+av+"<h3 style='color:#fff;margin:8px 0 3px;font-size:19px'>"+u.nickname+"</h3><div style='color:#ffd700;font-size:12px;font-weight:900;margin-bottom:10px'>"+rk+" • PIN: "+u.pin+"</div>" +
        "<div style='background:rgba(255,255,255,.06);border:1px solid rgba(255,215,0,.35);border-radius:14px;padding:10px;margin-bottom:12px'><div style='font-size:11px;color:#d8b4fe'>👑 نقاط القمة</div><b style='font-size:18px;color:#ffd700'>"+Number(u.points).toLocaleString()+"</b></div>" +
        "<div style='display:flex;justify-content:center;gap:8px'>"+btnFr+"<button type='button' onclick='openWpChat(\""+u.pin+"\",\""+u.nickname+"\")' style='background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;border:none;padding:8px 15px;border-radius:11px;font-weight:900;font-size:12px;cursor:pointer'>✉️ إرسال رسالة</button></div></div>";
      var m=document.getElementById("shM");if(!m){openWp();}document.getElementById("shMB").innerHTML=h;document.getElementById("shM").style.display="block";
    });
  };
  function hookPinCard(){
    document.querySelectorAll("div,span").forEach(function(e){if(e.children.length===0&&(e.innerText||"").indexOf("1,000,000 وَهَج ش")!==-1)e.innerText="✦ الحد الأقصى 👑 • أعلى رتبة ملكية في منصة ش 💎 ✦";});
    document.querySelectorAll("input").forEach(function(inp){
      if(inp.dataset.shPinHook)return;
      var box=inp.closest("div");while(box&&box.parentNode&&(box.innerText||"").indexOf("إضافة صديق أو تصويت")===-1&&box!==document.body)box=box.parentNode;
      if(!box||box===document.body)return;
      inp.dataset.shPinHook="1";
      var res=document.createElement("div");res.id="shPinPreview";res.style.marginTop="10px";box.appendChild(res);
      var timer=null;
      inp.addEventListener("input",function(){
        clearTimeout(timer);var v=(inp.value||"").trim();if(!v){res.innerHTML="";return;}
        timer=setTimeout(function(){
          fetch("/vip/user/card/"+encodeURIComponent(v)).then(r=>r.json()).then(u=>{
            if(!u.ok){res.innerHTML="<div style='color:#fca5a5;font-size:12px;text-align:center'>لا يوجد عضو بهذا الرمز</div>";return;}
            var av=u.avatar?"<img src='"+u.avatar+"' style='width:48px;height:48px;border-radius:50%;object-fit:cover;border:2px solid #ffd700'>":"<div style='width:48px;height:48px;border-radius:50%;background:radial-gradient(circle,#3b1768,#160829);border:2px solid #ffd700;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd700;font-size:20px'>ش</div>";
            res.innerHTML="<div style='background:rgba(255,255,255,.07);border:1.5px solid #ffd700;border-radius:16px;padding:11px;display:flex;justify-content:space-between;align-items:center;gap:8px'>" +
              "<div style='display:flex;align-items:center;gap:10px;text-align:right'>"+av+"<div><b style='color:#fff;font-size:15px'>"+u.nickname+"</b><div style='font-size:11px;color:#ffd700'>PIN:"+u.pin+" • المستوى "+u.level+"</div></div></div>" +
              "<div style='display:flex;flex-direction:column;gap:5px'>" +
                "<button type='button' onclick='visitShProfile(\""+u.pin+"\")' style='background:rgba(255,215,0,.2);border:1px solid #ffd700;color:#ffe875;border-radius:8px;padding:4px 9px;font-size:11px;font-weight:900;cursor:pointer'>👤 البروفايل</button>" +
                "<button type='button' onclick='accFr(\""+u.pin+"\")' style='background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;border:none;border-radius:8px;padding:4px 9px;font-size:11px;font-weight:900;cursor:pointer'>➕ إضافة</button>" +
              "</div></div>";
          });
        },250);
      });
    });
  }
  setInterval(hookPinCard,500);
})();
setInterval(function(){
  var wr=null;document.querySelectorAll("div,button,a").forEach(function(r){var tx=r.innerText||"";if(tx.indexOf("محفظة وَهَج ش")!==-1&&tx.indexOf("ذكرياتي")===-1&&r.offsetHeight>38&&r.offsetHeight<95)wr=r;});
  if(wr&&wr.parentNode&&!document.getElementById("pmRow")){var pr=document.createElement("div");pr.id="pmRow";pr.style.cssText="display:flex;align-items:center;justify-content:space-between;padding:13px 14px;border-bottom:1px solid rgba(255,215,0,.16);cursor:pointer";pr.onclick=function(){openWp();};pr.innerHTML="<span style='color:#cbd5e1;font-size:18px;font-weight:900'>‹</span><div style='display:flex;align-items:center;gap:12px'><b style='color:#fff;font-size:15px'>المحادثات والرسائل (<span id='pmBg' style='color:#ffd700'>0</span>)</b><div style='width:38px;height:38px;border-radius:50%;background:radial-gradient(circle at 30% 30%,#3b1768,#160829);border:1.5px solid #ffd700;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd700;font-size:18px'>ش</div></div>";wr.parentNode.insertBefore(pr,wr);}
  document.querySelectorAll("button,div,a").forEach(function(r){var tx=(r.innerText||"").trim();if(tx==="إرسال رسالة"&&!r.dataset.wp55){r.dataset.wp55="1";r.onclick=function(e){e.stopPropagation();openWp();};}});
},400);
