(function(){
  var curTab="all",_tm=null;
  var st=document.createElement("style");
  st.innerHTML="@keyframes shSpin{0%{transform:rotate(0deg)}100%{transform:rotate(360deg)}}.sh-ring{position:relative;display:inline-flex;align-items:center;justify-content:center}.sh-ring::before{content:'';position:absolute;inset:-3px;border-radius:50%;border:2.5px dashed #ffd700;animation:shSpin 8s linear infinite;pointer-events:none}";
  document.head.appendChild(st);

  function md(b){
    var m=document.getElementById("shM");
    if(!m){
      m=document.createElement("div");m.id="shM";
      m.style.cssText="display:none;position:fixed;inset:0;background:linear-gradient(180deg,#1a0633 0%,#0b0217 100%);z-index:99999;overflow-y:auto;padding:0";
      m.innerHTML="<div id='shMB' style='width:100%;min-height:100vh;max-width:520px;margin:0 auto;color:#fff;box-sizing:border-box;display:flex;flex-direction:column'></div>";
      document.body.appendChild(m);
    }
    if(_tm){clearInterval(_tm);_tm=null;}
    document.getElementById("shMB").innerHTML=b;m.style.display="block";
  }

  function avHtml(av,sz,spin){
    var cls=spin?" class='sh-ring'":"";
    var inner=av?"<img src='"+av+"' style='width:"+sz+"px;height:"+sz+"px;border-radius:50%;object-fit:cover;border:2px solid #ffd700;display:block'>":"<div style='width:"+sz+"px;height:"+sz+"px;border-radius:50%;background:radial-gradient(circle,#3b1768,#160829);border:2px solid #ffd700;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd700;font-size:"+Math.round(sz*0.44)+"px'>ش</div>";
    return "<div"+cls+" style='width:"+sz+"px;height:"+sz+"px;flex-shrink:0'>"+inner+"</div>";
  }
  window._shAv=avHtml;window._shMd=md;
  window.openChats=function(){
    var h="<div style='padding:12px 14px;position:relative'>" +
      "<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:14px'>" +
        "<div style='display:flex;align-items:center;gap:9px'><button type='button' onclick='document.getElementById(\"shM\").style.display=\"none\"' style='background:none;border:none;color:#ffd700;font-size:21px;font-weight:900;cursor:pointer'>→</button><div id='shMeTop' style='display:flex;align-items:center;gap:8px'>"+avHtml("",38,true)+"</div></div>" +
        "<div style='display:flex;align-items:center;gap:14px;position:relative'>" +
          "<button type='button' onclick='openFindUser(\"➕ إضافة صديق\")' style='background:none;border:none;color:#fff;font-size:19px;cursor:pointer'>👤+</button>" +
          "<button type='button' onclick='openFindUser(\"🔍 بحث عن عضو\")' style='background:none;border:none;color:#fff;font-size:18px;cursor:pointer'>🔍</button>" +
          "<button type='button' onclick='var m=document.getElementById(\"shTopMenu\");m.style.display=m.style.display===\"block\"?\"none\":\"block\"' style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900;cursor:pointer;padding:0 4px'>⋮</button>" +
          "<div id='shTopMenu' style='display:none;position:absolute;top:36px;left:0;width:225px;background:#241338;border:1.5px solid #ffd700;border-radius:14px;box-shadow:0 10px 30px rgba(0,0,0,.7);z-index:99;overflow:hidden'>" +
            "<div onclick='fetch(\"/api/social/mark_all_read\",{method:\"POST\"}).then(()=>{document.getElementById(\"shTopMenu\").style.display=\"none\";setShTab(curTab);})' style='padding:13px 14px;display:flex;align-items:center;gap:10px;border-bottom:1px solid rgba(255,215,0,.15);cursor:pointer;font-size:13px;font-weight:800'><span>✉️</span><span>تعيين جميع الرسائل كمقروءة</span></div>" +
            "<div onclick='if(confirm(\"حذف جميع المحادثات؟\"))fetch(\"/api/social/clear_all\",{method:\"POST\"}).then(()=>{document.getElementById(\"shTopMenu\").style.display=\"none\";setShTab(curTab);})' style='padding:13px 14px;display:flex;align-items:center;gap:10px;cursor:pointer;font-size:13px;font-weight:800;color:#fca5a5'><span>🗑️</span><span>حذف جميع المحادثات</span></div>" +
          "</div></div></div>" +
      "<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:7px;margin-bottom:14px'>" +
        "<button type='button' id='tb_all' onclick='setShTab(\"all\")' style='padding:7px 2px;border-radius:999px;border:1px solid #ffd700;background:#ffd700;color:#260f00;font-weight:900;font-size:12px;cursor:pointer'>الكل</button>" +
        "<button type='button' id='tb_ch' onclick='setShTab(\"ch\")' style='padding:7px 2px;border-radius:999px;border:none;background:rgba(255,255,255,.08);color:#fff;font-weight:800;font-size:12px;cursor:pointer'>القنوات</button>" +
        "<button type='button' id='tb_pm' onclick='setShTab(\"pm\")' style='padding:7px 2px;border-radius:999px;border:none;background:rgba(255,255,255,.08);color:#fff;font-weight:800;font-size:12px;cursor:pointer'>الخاص</button>" +
        "<button type='button' id='tb_rq' onclick='setShTab(\"rq\")' style='padding:7px 2px;border-radius:999px;border:none;background:rgba(255,255,255,.08);color:#fff;font-weight:800;font-size:12px;cursor:pointer'>الطلبات <span id='rqCnt'></span></button>" +
      "</div><div style='color:#60a5fa;font-weight:900;font-size:14px;text-align:right;margin-bottom:8px'>المحادثات</div><div id='shChatList'></div></div>";
    md(h);setShTab(curTab);
  };
  window.setShTab=function(tb){
    curTab=tb;["all","ch","pm","rq"].forEach(function(k){var b=document.getElementById("tb_"+k);if(b){b.style.background=(k===tb)?"#ffd700":"rgba(255,255,255,.08)";b.style.color=(k===tb)?"#260f00":"#fff";}});
    var box=document.getElementById("shChatList");if(!box)return;
    if(tb==="ch"){box.innerHTML="<div style='text-align:center;padding:24px'><div style='color:#ffd700;font-weight:900;margin-bottom:10px'>🎙️ قنوات ومجالس ش المباشرة</div><button type='button' onclick='document.getElementById(\"shM\").style.display=\"none\";document.querySelectorAll(\"div,button,span\").forEach(function(e){if((e.innerText||\"\").trim()===\"شات\")e.click();})' style='padding:10px 20px;border-radius:12px;border:none;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900;cursor:pointer'>دخول غرف الشات 🎙️</button></div>";return;}
    fetch("/api/social/threads").then(r=>r.json()).then(d=>{
      if(!d.ok)return;
      if(d.me){var mt=document.getElementById("shMeTop");if(mt)mt.innerHTML=avHtml(d.me.avatar,38,true)+"<b style='color:#fff;font-size:15px'>"+d.me.level+" ⭐</b>";}
      var rqEl=document.getElementById("rqCnt");if(rqEl)rqEl.innerText=(d.requests&&d.requests.length)?"("+d.requests.length+")":"";
      var h="";
      if(tb==="rq"){
        if(!d.requests||!d.requests.length){box.innerHTML="<div style='text-align:center;color:#cbd5e1;font-size:12px;padding:24px'>لا توجد طلبات صداقة معلقة حالياً</div>";return;}
        d.requests.forEach(u=>{h+="<div style='display:flex;justify-content:space-between;align-items:center;background:rgba(255,215,0,.12);border:1.5px solid #ffd700;border-radius:14px;padding:10px 12px;margin-bottom:8px'><div style='display:flex;align-items:center;gap:10px;text-align:right'>"+avHtml(u.avatar,42,false)+"<div><b style='color:#fff'>"+u.nickname+"</b><div style='font-size:11px;color:#ffd700'>PIN:"+u.pin+" • المستوى "+u.level+"</div></div></div><div style='display:flex;gap:6px'><button type='button' onclick='accShFr(\""+u.pin+"\")' style='background:#22c55e;color:#fff;border:none;border-radius:9px;padding:6px 11px;font-weight:900;cursor:pointer'>✓ قبول</button><button type='button' onclick='rejShFr(\""+u.pin+"\")' style='background:rgba(239,68,68,.25);border:1px solid #ef4444;color:#fca5a5;border-radius:9px;padding:6px 9px;cursor:pointer'>✕</button></div></div>";});
        box.innerHTML=h;return;
      }
      var list=d.threads||[];
      (d.friends||[]).forEach(f=>{if(!list.some(x=>x.pin===f.pin))list.push({pin:f.pin,nickname:f.nickname,level:f.level,avatar:f.avatar,last:"صديق معتمد • اضغط للمراسلة ✉️",time:"متصل 🟢",unread:0});});
      if(!list.length){box.innerHTML="<div style='text-align:center;color:#cbd5e1;font-size:12px;padding:24px'>لا توجد محادثات بعد — اضغط 👤+ بالأعلى للبحث وإضافة صديق!</div>";return;}
      list.forEach(it=>{
        var bd=it.unread?"<span style='background:#64748b;color:#fff;font-weight:900;font-size:11px;padding:2px 7px;border-radius:999px'>"+it.unread+"</span>":"";
        var lvTag=it.level>=100?"قمة ش 👑":(it.level>=80?"نخبة 💎":"المستوى "+it.level);
        h+="<div onclick='openChatRoom(\""+it.pin+"\",\""+it.nickname+"\")' style='cursor:pointer;display:flex;justify-content:space-between;align-items:center;padding:11px 4px;border-bottom:1px solid rgba(255,255,255,.07)'><div style='display:flex;align-items:center;gap:11px;text-align:right'>"+avHtml(it.avatar,48,false)+"<div><div style='display:flex;align-items:center;gap:6px'><b style='color:#fff;font-size:15px'>"+it.nickname+"</b><span style='background:rgba(255,215,0,.18);border:1px solid rgba(255,215,0,.45);color:#ffe875;font-size:10px;padding:1px 6px;border-radius:999px'>"+lvTag+"</span></div><div style='font-size:12px;color:#cbd5e1;max-width:205px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin-top:3px'>"+it.last+"</div></div></div><div style='text-align:left'><div style='font-size:11px;color:#94a3b8;margin-bottom:4px'>"+it.time+"</div>"+bd+"</div></div>";
      });box.innerHTML=h;
    });
  };
  window.openChatRoom=function(pin,nk){
    var b="<div style='position:sticky;top:0;z-index:20;background:#1a0633;display:flex;justify-content:space-between;align-items:center;padding:11px 14px;border-bottom:1px solid rgba(255,215,0,.22)'>" +
      "<div style='display:flex;align-items:center;gap:10px'><button type='button' onclick='openChats()' style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900;cursor:pointer;padding:0 4px'>→</button><div id='shPeerHdr' style='display:flex;align-items:center;gap:9px;text-align:right'>"+avHtml("",40,false)+"<div><b style='color:#fff;font-size:15px'>"+nk+"</b><div style='font-size:11px;color:#4ade80'>● متصل الآن</div></div></div></div>" +
      "<div style='position:relative'><button type='button' onclick='var m=document.getElementById(\"shChatMenu\");m.style.display=m.style.display===\"block\"?\"none\":\"block\"' style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900;cursor:pointer;padding:2px 8px'>⋮</button>" +
        "<div id='shChatMenu' style='display:none;position:absolute;top:36px;left:0;width:190px;background:#241338;border:1.5px solid #ffd700;border-radius:14px;box-shadow:0 10px 30px rgba(0,0,0,.7);z-index:99;overflow:hidden'>" +
          "<div onclick='document.getElementById(\"shChatMenu\").style.display=\"none\";visitShProfile(\""+pin+"\")' style='padding:13px 14px;border-bottom:1px solid rgba(255,215,0,.15);cursor:pointer;font-size:13px;font-weight:800;text-align:right'>👤 الملف الشخصي</div>" +
          "<div onclick='fetch(\"/api/social/fav\",{method:\"POST\",headers:{\"Content-Type\":\"application/json\"},body:JSON.stringify({pin:\""+pin+"\"})}).then(r=>r.json()).then(d=>{document.getElementById(\"shChatMenu\").style.display=\"none\";alert(d.fav?\"تمت الإضافة إلى المفضلة ⭐\":\"تمت الإزالة من المفضلة\");})' style='padding:13px 14px;cursor:pointer;font-size:13px;font-weight:800;text-align:right'>⭐ المفضلة</div>" +
        "</div></div></div>" +
      "<div id='shCb' data-pin='"+pin+"' style='flex:1;min-height:calc(100vh - 135px);overflow-y:auto;padding:10px 12px 76px;display:flex;flex-direction:column;gap:4px'></div>" +
      "<div style='position:fixed;bottom:0;left:0;right:0;max-width:520px;margin:0 auto;background:#120424;padding:8px 12px;border-top:1px solid rgba(255,215,0,.2);display:flex;gap:8px;align-items:center'>" +
        "<button type='button' onclick='sndShMsg()' style='width:38px;height:38px;border-radius:50%;border:none;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900;font-size:16px;cursor:pointer;flex-shrink:0'>➤</button>" +
        "<input id='shIn' onkeydown='if(event.key===\"Enter\")sndShMsg()' placeholder='رسالتك...' style='flex:1;background:rgba(255,255,255,.08);border:1.5px solid rgba(255,215,0,.4);border-radius:999px;outline:none;color:#fff;text-align:right;font-size:14px;padding:9px 14px'>" +
        "<input type='file' id='shMediaIn' accept='image/*,video/*' style='display:none' onchange='sndShMedia(this)'>" +
        "<button type='button' onclick='document.getElementById(\"shMediaIn\").click()' title='إرسال صورة أو فيديو' style='width:38px;height:38px;border-radius:50%;border:1.5px solid #ffd700;background:rgba(255,215,0,.15);color:#ffe875;font-size:21px;font-weight:900;cursor:pointer;flex-shrink:0'>+</button>" +
      "</div>";
    md(b);ldShChat(pin);_tm=setInterval(function(){ldShChat(pin);},2500);
  };
  function ldShChat(pin){
    var bx=document.getElementById("shCb");if(!bx)return;
    fetch("/api/social/chat/"+encodeURIComponent(pin)).then(r=>r.json()).then(d=>{
      if(!d.ok)return;var p=d.peer||{nickname:"عضو",level:1,avatar:""},me=d.me||{nickname:"أنا",level:1,avatar:""};
      var hd=document.getElementById("shPeerHdr");
      if(hd)hd.innerHTML=avHtml(p.avatar,40,false)+"<div><b style='color:#fff;font-size:15px'>"+p.nickname+"</b><div style='font-size:11px;color:#4ade80'>● متصل الآن • المستوى "+p.level+"</div></div>";
      if(!d.msgs||!d.msgs.length){bx.innerHTML="<div style='margin:auto;text-align:center;color:#cbd5e1;font-size:12px'>ابدأ المحادثة الآن — أرسل نصاً أو صورة أو فيديو ✨</div>";return;}
      var s="<div style='align-self:center;background:rgba(255,255,255,.1);color:#e2e8f0;font-size:11px;padding:3px 14px;border-radius:999px;margin:4px 0 10px'>اليوم</div>",prev=null;
      d.msgs.forEach(function(m){
        var first=(prev!==m.mine);prev=m.mine;var u=m.mine?me:p,rk=u.level>=100?"👑":(u.level>=80?"💎":"⭐");
        var mdH=m.media_url?(m.media_type==="video"?"<video src='"+m.media_url+"' controls playsinline style='max-width:220px;border-radius:12px;margin-bottom:4px;display:block'></video>":"<img src='"+m.media_url+"' onclick='window.open(this.src)' style='max-width:220px;border-radius:12px;margin-bottom:4px;display:block;cursor:pointer'>"):"";
        var txH=m.body?"<span style='font-size:14px;line-height:1.45'>"+m.body+"</span>":"";
        if(m.mine){
          if(first)s+="<div style='display:flex;align-items:center;gap:8px;align-self:flex-start;margin-top:8px'>"+avHtml(u.avatar,36,true)+"<b style='color:#fff;font-size:13px'>"+u.nickname+" "+rk+"</b></div>";
          s+="<div style='align-self:flex-start;margin-right:44px;max-width:75%;background:rgba(255,215,0,.16);border:1px solid rgba(255,215,0,.45);color:#fff;border-radius:16px;padding:7px 12px;text-align:right;margin-bottom:2px'>"+mdH+txH+" <span style='font-size:10px;color:#ffe875;margin-right:6px'>"+m.time+"</span></div>";
        }else{
          if(first)s+="<div style='display:flex;align-items:center;gap:8px;align-self:flex-end;margin-top:8px'><b style='color:#fff;font-size:13px'>"+rk+" "+u.nickname+"</b>"+avHtml(u.avatar,36,false)+"</div>";
          s+="<div style='align-self:flex-end;margin-left:44px;max-width:75%;background:rgba(88,28,135,.55);border:1px solid rgba(216,180,254,.3);color:#fff;border-radius:16px;padding:7px 12px;text-align:right;margin-bottom:2px'>"+mdH+txH+" <span style='font-size:10px;color:#cbd5e1;margin-right:6px'>"+m.time+"</span></div>";
        }
      });bx.innerHTML=s;bx.scrollTop=bx.scrollHeight;
    });
  }
  window.sndShMsg=function(){var bx=document.getElementById("shCb"),i=document.getElementById("shIn"),v=(i&&i.value||"").trim(),p=bx?bx.dataset.pin:"";if(!v||!p)return;i.value="";fetch("/api/social/send",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({to:p,body:v})}).then(r=>r.json()).then(d=>{if(!d.ok&&d.locked)bx.innerHTML="<div style='margin:auto;text-align:center;padding:16px;background:rgba(239,68,68,.14);border:1.5px solid #f87171;border-radius:16px'><b style='color:#fca5a5'>"+d.msg+"</b><br><button type='button' onclick='accShFr(\""+d.pin+"\")' style='margin-top:10px;background:#ffd700;color:#260f00;border:none;border-radius:10px;padding:8px 14px;font-weight:900'>➕ إرسال طلب صداقة</button></div>";else ldShChat(p);});};
  window.sndShMedia=function(inp){var bx=document.getElementById("shCb"),p=bx?bx.dataset.pin:"";if(!inp.files||!inp.files[0]||!p)return;var fd=new FormData();fd.append("to",p);fd.append("file",inp.files[0]);inp.value="";fetch("/api/social/send_media",{method:"POST",body:fd}).then(r=>r.json()).then(d=>{if(!d.ok)alert(d.msg||"");ldShChat(p);});};
  window.accShFr=function(p){fetch("/api/social/friend/add",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:p})}).then(r=>r.json()).then(d=>{alert(d.msg||"");if(document.getElementById("shChatList"))setShTab(curTab);});};
  window.rejShFr=function(p){fetch("/api/social/friend/rej",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:p})}).then(()=>{if(document.getElementById("shChatList"))setShTab(curTab);});};
  window.visitShProfile=function(pin){fetch("/api/social/card/"+encodeURIComponent(pin)).then(r=>r.json()).then(u=>{if(!u.ok)return;var rk=u.level>=100?"قمة ش 👑":(u.level>=80?"نخبة 💎":"المستوى "+u.level);md("<div style='padding:20px 14px;text-align:center'><button type='button' onclick='openChats()' style='float:right;background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><div style='clear:both;margin:10px auto;display:inline-block'>"+avHtml(u.avatar,80,true)+"</div><h3 style='margin:8px 0 3px'>"+u.nickname+"</h3><div style='color:#ffd700;font-size:12px;margin-bottom:14px'>"+rk+" • PIN:"+u.pin+"</div><div style='background:rgba(255,255,255,.06);border:1px solid #ffd700;border-radius:14px;padding:12px;margin-bottom:14px'><div style='font-size:11px;color:#d8b4fe'>👑 نقاط القمة</div><b style='font-size:20px;color:#ffd700'>"+Number(u.points).toLocaleString()+"</b></div><div style='display:flex;justify-content:center;gap:10px'><button type='button' onclick='accShFr(\""+u.pin+"\")' style='background:rgba(255,215,0,.2);border:1px solid #ffd700;color:#ffe875;padding:9px 15px;border-radius:11px;font-weight:900'>➕ إضافة صديق</button><button type='button' onclick='openChatRoom(\""+u.pin+"\",\""+u.nickname+"\")' style='background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;border:none;padding:9px 18px;border-radius:11px;font-weight:900'>✉️ مراسلة</button></div></div>");});};
  window.openFindUser=function(ti){md("<div style='padding:14px'><div style='display:flex;align-items:center;gap:8px;margin-bottom:12px'><button type='button' onclick='openChats()' style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><b style='color:#ffd700;font-size:17px'>"+ti+"</b></div><input oninput='srchShU(this.value)' placeholder='اكتب الاسم (أحمد، عبدالله، علي...) أو رقم PIN...' style='width:100%;padding:12px;border-radius:14px;background:#120424;border:1.8px solid #ffd700;color:#fff;margin-bottom:12px;text-align:right;box-sizing:border-box'><div id='shUL'><div style='text-align:center;padding:24px;color:#ffe875'>🔎 اكتب الاسم أو PIN للبحث عنه</div></div></div>");};

  window.srchShU=function(q){var b=document.getElementById("shUL");if(!b||!(q||"").trim())return;fetch("/api/social/users?q="+encodeURIComponent(q.trim())).then(r=>r.json()).then(d=>{var s="";(d.users||[]).forEach(u=>{s+="<div style='display:flex;justify-content:space-between;align-items:center;background:rgba(255,255,255,.07);border:1px solid #ffd700;border-radius:14px;padding:10px;margin-bottom:8px'><div style='display:flex;align-items:center;gap:9px'>"+avHtml(u.avatar,40,false)+"<div><b>"+u.nickname+"</b><div style='font-size:11px;color:#ffd700'>PIN:"+u.pin+"</div></div></div><div style='display:flex;gap:6px'><button type='button' onclick='accShFr(\""+u.pin+"\")' style='background:#ffd700;color:#260f00;border:none;border-radius:8px;padding:5px 9px;font-weight:900'>➕ إضافة</button><button type='button' onclick='openChatRoom(\""+u.pin+"\",\""+u.nickname+"\")' style='background:rgba(255,215,0,.2);border:1px solid #ffd700;color:#ffe875;border-radius:8px;padding:5px 9px;font-weight:900'>✉️ مراسلة</button></div></div>";});b.innerHTML=s||"لا يوجد عضو مطابق";});};
  setInterval(function(){
    var img=document.querySelector("img[src*='upload'],img[src*='avatar'],img[src^='data:image']");
    if(img&&img.src&&!window._avSynced){window._avSynced=true;fetch("/api/social/avatar",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({av:img.src})});}
    if(img&&img.parentNode&&!img.parentNode.classList.contains("sh-ring"))img.parentNode.classList.add("sh-ring");
    var wr=null;document.querySelectorAll("div,button,a").forEach(r=>{var tx=r.innerText||"";if(tx.indexOf("محفظة وَهَج ش")!==-1&&tx.indexOf("ذكرياتي")===-1&&r.offsetHeight>38&&r.offsetHeight<95)wr=r;});
    if(wr&&wr.parentNode&&!document.getElementById("pmRow")){var pr=document.createElement("div");pr.id="pmRow";pr.style.cssText="display:flex;align-items:center;justify-content:space-between;padding:13px 14px;border-bottom:1px solid rgba(255,215,0,.16);cursor:pointer";pr.onclick=function(){openChats();};pr.innerHTML="<span style='color:#cbd5e1;font-size:18px;font-weight:900'>‹</span><div style='display:flex;align-items:center;gap:12px'><b style='color:#fff;font-size:15px'>المحادثات</b>"+avHtml("",36,true)+"</div>";wr.parentNode.insertBefore(pr,wr);}
    document.querySelectorAll("div,button,a").forEach(r=>{if(r.dataset.hk)return;var tx=(r.innerText||"").trim();if(r.offsetHeight>=38&&r.offsetHeight<=95){if(tx==="إرسال رسالة"){r.dataset.hk="1";r.onclick=function(e){e.stopPropagation();openChats();};}else if(tx.indexOf("إضافة صديق والأصدقاء")!==-1||tx.indexOf("بحث عن أصدقاء")!==-1){r.dataset.hk="1";r.addEventListener("click",()=>openFindUser(tx));}}});
  },1000);
})();
