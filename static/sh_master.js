(function(){
  var curTab="all",_tm=null;
  function md(b){
    var m=document.getElementById("shM");
    if(!m){m=document.createElement("div");m.id="shM";m.style.cssText="display:none;position:fixed;inset:0;background:linear-gradient(180deg,#1a0633,#0b0217);z-index:99999;overflow-y:auto";m.innerHTML="<div id=shMB style='width:100%;min-height:100vh;max-width:520px;margin:0 auto;color:#fff;display:flex;flex-direction:column'></div>";document.body.appendChild(m);}
    if(_tm){clearInterval(_tm);_tm=null;}
    document.getElementById("shMB").innerHTML=b;m.style.display="block";
  }
  function avHtml(av,sz){
    return av?"<img src='"+av+"' style='width:"+sz+"px;height:"+sz+"px;border-radius:50%;object-fit:cover;border:2px solid #ffd700;display:block;flex-shrink:0'>":"<div style='width:"+sz+"px;height:"+sz+"px;border-radius:50%;background:radial-gradient(circle,#3b1768,#160829);border:2px solid #ffd700;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd700;font-size:"+Math.round(sz*0.44)+"px;flex-shrink:0'>ش</div>";
  }
  window.openChats=function(){
    var h="<div style='padding:12px 14px;position:relative'><div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:14px'><div style='display:flex;align-items:center;gap:9px'><button type=button id=shCloseBtn style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><div id=shMeTop style='display:flex;align-items:center;gap:8px'>"+avHtml("",38)+"</div></div><div style='display:flex;align-items:center;gap:14px;position:relative'><button type=button id=shAddBtn style='background:none;border:none;color:#fff;font-size:19px'>👤+</button><button type=button id=shSrchBtn style='background:none;border:none;color:#fff;font-size:18px'>🔍</button><button type=button id=shDotsBtn style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>⋮</button><div id=shTopMenu style='display:none;position:absolute;top:36px;left:0;width:225px;background:#241338;border:1.5px solid #ffd700;border-radius:14px;z-index:99'><div id=shMarkReadBtn style='padding:13px 14px;border-bottom:1px solid rgba(255,215,0,.15);font-size:13px;font-weight:800'>✉️ تعيين جميع الرسائل كمقروءة</div><div id=shClearAllBtn style='padding:13px 14px;font-size:13px;font-weight:800;color:#fca5a5'>🗑️ حذف جميع المحادثات</div></div></div></div><div style='display:grid;grid-template-columns:repeat(4,1fr);gap:7px;margin-bottom:14px'><button type=button id=tb_all style='padding:7px 2px;border-radius:999px;border:1px solid #ffd700;background:#ffd700;color:#260f00;font-weight:900;font-size:12px'>الكل</button><button type=button id=tb_ch style='padding:7px 2px;border-radius:999px;border:none;background:rgba(255,255,255,.08);color:#fff;font-weight:800;font-size:12px'>القنوات</button><button type=button id=tb_pm style='padding:7px 2px;border-radius:999px;border:none;background:rgba(255,255,255,.08);color:#fff;font-weight:800;font-size:12px'>الخاص</button><button type=button id=tb_rq style='padding:7px 2px;border-radius:999px;border:none;background:rgba(255,255,255,.08);color:#fff;font-weight:800;font-size:12px'>الطلبات <span id=rqCnt></span></button></div><div style='color:#60a5fa;font-weight:900;font-size:14px;text-align:right;margin-bottom:8px'>المحادثات</div><div id=shChatList></div></div>";
    md(h);
    document.getElementById("shCloseBtn").onclick=function(){document.getElementById("shM").style.display="none";};
    document.getElementById("shAddBtn").onclick=function(){openFindUser("➕ إضافة صديق");};
    document.getElementById("shSrchBtn").onclick=function(){openFindUser("🔍 بحث عن عضو");};
    document.getElementById("shDotsBtn").onclick=function(){var m=document.getElementById("shTopMenu");m.style.display=m.style.display==="block"?"none":"block";};
    document.getElementById("shMarkReadBtn").onclick=function(){fetch("/api/social/mark_all_read",{method:"POST"}).then(function(){document.getElementById("shTopMenu").style.display="none";setShTab(curTab);});};
    document.getElementById("shClearAllBtn").onclick=function(){if(confirm("حذف جميع المحادثات؟"))fetch("/api/social/clear_all",{method:"POST"}).then(function(){document.getElementById("shTopMenu").style.display="none";setShTab(curTab);});};
    ["all","ch","pm","rq"].forEach(function(k){document.getElementById("tb_"+k).onclick=function(){setShTab(k);};});
    setShTab(curTab);
  };
  window.setShTab=function(tb){
    curTab=tb;["all","ch","pm","rq"].forEach(function(k){var b=document.getElementById("tb_"+k);if(b){b.style.background=(k===tb)?"#ffd700":"rgba(255,255,255,.08)";b.style.color=(k===tb)?"#260f00":"#fff";}});
    var box=document.getElementById("shChatList");if(!box)return;
    if(tb==="ch"){box.innerHTML="<div style='text-align:center;padding:24px'><div style='color:#ffd700;font-weight:900;margin-bottom:10px'>🎙️ قنوات ومجالس ش المباشرة</div><button type=button id=goChBtn style='padding:10px 20px;border-radius:12px;border:none;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900'>دخول غرف الشات 🎙️</button></div>";document.getElementById("goChBtn").onclick=function(){document.getElementById("shM").style.display="none";document.querySelectorAll("div,button,span").forEach(function(e){if((e.innerText||"").trim()==="شات")e.click();});};return;}
    fetch("/api/social/threads").then(function(r){return r.json();}).then(function(d){
      if(!d.ok)return;
      if(d.me){var mt=document.getElementById("shMeTop");if(mt)mt.innerHTML=avHtml(d.me.avatar,38)+"<b style='color:#fff;font-size:15px'>"+d.me.level+" ⭐</b>";}
      var rqEl=document.getElementById("rqCnt");if(rqEl)rqEl.innerText=(d.requests&&d.requests.length)?"("+d.requests.length+")":"";
      box.innerHTML="";
      if(tb==="rq"){
        if(!d.requests||!d.requests.length){box.innerHTML="<div style='text-align:center;color:#cbd5e1;font-size:12px;padding:24px'>لا توجد طلبات صداقة معلقة حالياً</div>";return;}
        d.requests.forEach(function(u){var r=document.createElement("div");r.style.cssText="display:flex;justify-content:space-between;align-items:center;background:rgba(255,215,0,.12);border:1.5px solid #ffd700;border-radius:14px;padding:10px 12px;margin-bottom:8px";r.innerHTML="<div style='display:flex;align-items:center;gap:10px'>"+avHtml(u.avatar,42)+"<div><b>"+u.nickname+"</b><div style='font-size:11px;color:#ffd700'>PIN:"+u.pin+"</div></div></div><div style='display:flex;gap:6px'><button type=button class=acc style='background:#22c55e;color:#fff;border:none;border-radius:9px;padding:6px 11px;font-weight:900'>✓ قبول</button><button type=button class=rej style='background:rgba(239,68,68,.25);border:1px solid #ef4444;color:#fca5a5;border-radius:9px;padding:6px 9px'>✕</button></div>";r.querySelector(".acc").onclick=function(){accShFr(u.pin);};r.querySelector(".rej").onclick=function(){rejShFr(u.pin);};box.appendChild(r);});return;
      }
      var list=d.threads||[];(d.friends||[]).forEach(function(f){if(!list.some(function(x){return x.pin===f.pin;}))list.push({pin:f.pin,nickname:f.nickname,level:f.level,avatar:f.avatar,last:"صديق معتمد • اضغط للمراسلة ✉️",time:"متصل 🟢",unread:0});});
      if(!list.length){box.innerHTML="<div style='text-align:center;color:#cbd5e1;font-size:12px;padding:24px'>لا توجد محادثات بعد — اضغط 👤+ بالأعلى للبحث وإضافة صديق!</div>";return;}
      list.forEach(function(it){var bd=it.unread?"<span style='background:#64748b;color:#fff;font-weight:900;font-size:11px;padding:2px 7px;border-radius:999px'>"+it.unread+"</span>":"";var lvTag=it.level>=100?"قمة ش 👑":(it.level>=80?"نخبة 💎":"المستوى "+it.level);var r=document.createElement("div");r.style.cssText="cursor:pointer;display:flex;justify-content:space-between;align-items:center;padding:11px 4px;border-bottom:1px solid rgba(255,255,255,.07)";r.innerHTML="<div style='display:flex;align-items:center;gap:11px'>"+avHtml(it.avatar,48)+"<div><div style='display:flex;align-items:center;gap:6px'><b>"+it.nickname+"</b><span style='background:rgba(255,215,0,.18);border:1px solid rgba(255,215,0,.45);color:#ffe875;font-size:10px;padding:1px 6px;border-radius:999px'>"+lvTag+"</span></div><div style='font-size:12px;color:#cbd5e1;max-width:205px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin-top:3px'>"+it.last+"</div></div></div><div style='text-align:left'><div style='font-size:11px;color:#94a3b8;margin-bottom:4px'>"+it.time+"</div>"+bd+"</div>";r.onclick=function(){openChatRoom(it.pin,it.nickname);};box.appendChild(r);});
    });
  };
  window.openChatRoom=function(pin,nk){
    var b="<div style='position:sticky;top:0;z-index:20;background:#1a0633;display:flex;justify-content:space-between;align-items:center;padding:11px 14px;border-bottom:1px solid rgba(255,215,0,.22)'><div style='display:flex;align-items:center;gap:10px'><button type=button id=shBackChats style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><div id=shPeerHdr style='display:flex;align-items:center;gap:9px'>"+avHtml("",40)+"<div><b style='font-size:15px'>"+nk+"</b><div style='font-size:11px;color:#4ade80'>● متصل الآن</div></div></div></div><div style='position:relative'><button type=button id=shChatDots style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>⋮</button><div id=shChatMenu style='display:none;position:absolute;top:36px;left:0;width:190px;background:#241338;border:1.5px solid #ffd700;border-radius:14px;z-index:99'><div id=shProfBtn style='padding:13px 14px;border-bottom:1px solid rgba(255,215,0,.15);font-size:13px;font-weight:800'>👤 الملف الشخصي</div><div id=shFavBtn style='padding:13px 14px;font-size:13px;font-weight:800'>⭐ المفضلة</div></div></div></div><div id=shCb style='flex:1;min-height:calc(100vh - 135px);overflow-y:auto;padding:10px 12px 76px;display:flex;flex-direction:column;gap:4px'></div><div style='position:fixed;bottom:0;left:0;right:0;max-width:520px;margin:0 auto;background:#120424;padding:8px 12px;border-top:1px solid rgba(255,215,0,.2);display:flex;gap:8px;align-items:center'><button type=button id=shSndBtn style='width:38px;height:38px;border-radius:50%;border:none;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900'>➤</button><input id=shIn placeholder='رسالتك...' style='flex:1;background:rgba(255,255,255,.08);border:1.5px solid rgba(255,215,0,.4);border-radius:999px;outline:none;color:#fff;text-align:right;font-size:14px;padding:9px 14px'><input type=file id=shMediaIn accept='image/*,video/*' style='display:none'><button type=button id=shPlusBtn style='width:38px;height:38px;border-radius:50%;border:1.5px solid #ffd700;background:rgba(255,215,0,.15);color:#ffe875;font-size:21px;font-weight:900'>+</button></div>";
    md(b);
    document.getElementById("shBackChats").onclick=openChats;
    document.getElementById("shChatDots").onclick=function(){var m=document.getElementById("shChatMenu");m.style.display=m.style.display==="block"?"none":"block";};
    document.getElementById("shProfBtn").onclick=function(){document.getElementById("shChatMenu").style.display="none";visitShProfile(pin);};
    document.getElementById("shFavBtn").onclick=function(){fetch("/api/social/fav",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:pin})}).then(function(r){return r.json();}).then(function(d){document.getElementById("shChatMenu").style.display="none";alert(d.fav?"تمت الإضافة إلى المفضلة ⭐":"تمت الإزالة من المفضلة");});};
    document.getElementById("shSndBtn").onclick=function(){sndShMsg(pin);};
    document.getElementById("shIn").onkeydown=function(e){if(e.key==="Enter")sndShMsg(pin);};
    document.getElementById("shPlusBtn").onclick=function(){document.getElementById("shMediaIn").click();};
    document.getElementById("shMediaIn").onchange=function(){sndShMedia(this,pin);};
    var _sb=document.getElementById("shSndBtn");if(_sb)_sb.onclick=function(){sndShMsg(pin);};var _si=document.getElementById("shIn");if(_si)_si.onkeydown=function(e){if(e.key==="Enter")sndShMsg(pin);};ldShChat(pin);_tm=setInterval(function(){ldShChat(pin);},2500);
  };
  function ldShChat(pin){
    var bx=document.getElementById("shCb");if(!bx)return;
    fetch("/api/social/chat/"+encodeURIComponent(pin)).then(function(r){return r.json();}).then(function(d){
      if(!d.ok)return;var p=d.peer||{nickname:"عضو",level:1,avatar:""},me=d.me||{nickname:"أنا",level:1,avatar:""};
      var hd=document.getElementById("shPeerHdr");if(hd)hd.innerHTML=avHtml(p.avatar,40)+"<div><b style='font-size:15px'>"+p.nickname+"</b><div style='font-size:11px;color:#4ade80'>● متصل الآن • المستوى "+p.level+"</div></div>";
      if(!d.msgs||!d.msgs.length){bx.innerHTML="<div style='margin:auto;text-align:center;color:#cbd5e1;font-size:12px'>ابدأ المحادثة الآن ✨</div>";return;}
      var s="<div style='align-self:center;background:rgba(255,255,255,.1);color:#e2e8f0;font-size:11px;padding:3px 14px;border-radius:999px;margin:4px 0 10px'>اليوم</div>",prev=null;
      d.msgs.forEach(function(m){
        var first=(prev!==m.mine);prev=m.mine;var u=m.mine?me:p,rk=u.level>=100?"👑":(u.level>=80?"💎":"⭐");
        var mdH=m.media_url?(m.media_type==="video"?"<video src='"+m.media_url+"' controls playsinline style='max-width:220px;border-radius:12px;margin-bottom:4px;display:block'></video>":"<img src='"+m.media_url+"' style='max-width:220px;border-radius:12px;margin-bottom:4px;display:block'>"):"";
        var txH=m.body?"<span style='font-size:14px;line-height:1.45'>"+m.body+"</span>":"";
        if(m.mine){
          if(first)s+="<div style='display:flex;align-items:center;gap:8px;align-self:flex-start;margin-top:8px'>"+avHtml(u.avatar,36)+"<b style='font-size:13px'>"+u.nickname+" "+rk+"</b></div>";
          s+="<div style='align-self:flex-start;margin-right:44px;max-width:75%;background:rgba(255,215,0,.16);border:1px solid rgba(255,215,0,.45);border-radius:16px;padding:7px 12px;text-align:right;margin-bottom:2px'>"+mdH+txH+" <span style='font-size:10px;color:#ffe875;margin-right:6px'>"+m.time+"</span></div>";
        }else{
          if(first)s+="<div style='display:flex;align-items:center;gap:8px;align-self:flex-end;margin-top:8px'><b style='font-size:13px'>"+rk+" "+u.nickname+"</b>"+avHtml(u.avatar,36)+"</div>";
          s+="<div style='align-self:flex-end;margin-left:44px;max-width:75%;background:rgba(88,28,135,.55);border:1px solid rgba(216,180,254,.3);border-radius:16px;padding:7px 12px;text-align:right;margin-bottom:2px'>"+mdH+txH+" <span style='font-size:10px;color:#cbd5e1;margin-right:6px'>"+m.time+"</span></div>";
        }
      });bx.innerHTML=s;bx.scrollTop=bx.scrollHeight;
    });
  }
  function sndShMsg(p){var i=document.getElementById("shIn"),v=(i&&i.value||"").trim();if(!v||!p)return;i.value="";fetch("/api/social/send",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({to:p,body:v})}).then(function(r){return r.json();}).then(function(d){if(!d.ok&&d.locked)alert(d.msg);else ldShChat(p);});}
  function sndShMedia(inp,p){if(!inp.files||!inp.files[0]||!p)return;var fd=new FormData();fd.append("to",p);fd.append("file",inp.files[0]);inp.value="";fetch("/api/social/send_media",{method:"POST",body:fd}).then(function(r){return r.json();}).then(function(d){if(!d.ok)alert(d.msg||"");ldShChat(p);});}
  window.accShFr=function(p){fetch("/api/social/friend/add",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:p})}).then(function(r){return r.json();}).then(function(d){alert(d.msg||"");if(document.getElementById("shChatList"))setShTab(curTab);});};
  window.rejShFr=function(p){fetch("/api/social/friend/rej",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:p})}).then(function(){if(document.getElementById("shChatList"))setShTab(curTab);});};
  window.visitShProfile=function(pin){
    var m=document.getElementById("shM");if(m)m.style.display="none";
    if(typeof window.openUserProfile==="function"){window.openUserProfile(pin);}
    else if(typeof window.viewProfile==="function"){window.viewProfile(pin);}
    else{location.href="/profile/"+encodeURIComponent(pin);}
    setTimeout(function(){applyShProfLock(pin);},350);
  };
  function applyShProfLock(pin){
    fetch("/api/social/prof_status/"+encodeURIComponent(pin)).then(function(r){return r.json();}).then(function(d){
      if(!d.ok)return;
      document.querySelectorAll("div,section").forEach(function(el){
        var tx=(el.innerText||"").trim();
        if(tx.indexOf("- الخيارات")===0||tx.indexOf("الأصدقاء (")===0&&el.parentNode&&el.parentNode.innerText.indexOf("صور ومقاطع")!==-1){
          var box=tx.indexOf("- الخيارات")===0?el:el.parentNode;
          if(d.locked){
            box.dataset.origHtml=box.dataset.origHtml||box.innerHTML;
            box.innerHTML="<div style='margin:16px 12px;padding:22px 14px;text-align:center;background:rgba(255,255,255,.04);border:1.5px dashed rgba(255,215,0,.45);border-radius:16px'><div style='font-size:30px;margin-bottom:6px'>🔒</div><b style='color:#fca5a5;font-size:15px'>بيانات هذا البروفايل خاصة.</b></div>";
          }else if(box.dataset.origHtml){box.innerHTML=box.dataset.origHtml;}
        }
      });
    });
  }
  window.openFindUser=function(ti){md("<div style='padding:14px'><div style='display:flex;align-items:center;gap:8px;margin-bottom:12px'><button type=button id=shFdBack style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><b style='color:#ffd700;font-size:17px'>"+ti+"</b></div><input id=shFdIn placeholder='اكتب الاسم أو رقم PIN...' style='width:100%;padding:12px;border-radius:14px;background:#120424;border:1.8px solid #ffd700;color:#fff;margin-bottom:12px;text-align:right;box-sizing:border-box'><div id=shUL><div style='text-align:center;padding:24px;color:#ffe875'>🔎 اكتب الاسم أو PIN للبحث عنه</div></div></div>");document.getElementById("shFdBack").onclick=openChats;document.getElementById("shFdIn").oninput=function(){srchShU(this.value);};};
  window.srchShU=function(q){var b=document.getElementById("shUL");if(!b||!(q||"").trim())return;fetch("/api/social/users?q="+encodeURIComponent(q.trim())).then(function(r){return r.json();}).then(function(d){b.innerHTML="";(d.users||[]).forEach(function(u){var r=document.createElement("div");r.style.cssText="display:flex;justify-content:space-between;align-items:center;background:rgba(255,255,255,.07);border:1px solid #ffd700;border-radius:14px;padding:10px;margin-bottom:8px";r.innerHTML="<div style='display:flex;align-items:center;gap:9px'>"+avHtml(u.avatar,40)+"<div><b>"+u.nickname+"</b><div style='font-size:11px;color:#ffd700'>PIN:"+u.pin+"</div></div></div><div style='display:flex;gap:6px'><button type=button class=add style='background:#ffd700;color:#260f00;border:none;border-radius:8px;padding:5px 9px;font-weight:900'>➕ إضافة</button><button type=button class=msg style='background:rgba(255,215,0,.2);border:1px solid #ffd700;color:#ffe875;border-radius:8px;padding:5px 9px;font-weight:900'>✉️ مراسلة</button></div>";r.querySelector(".add").onclick=function(){accShFr(u.pin);};r.querySelector(".msg").onclick=function(){openChatRoom(u.pin,u.nickname);};b.appendChild(r);});if(!b.innerHTML)b.innerHTML="لا يوجد عضو مطابق";});};
  window.openShNotifs=function(){fetch("/api/social/threads").then(function(r){return r.json();}).then(function(d){var h="<div style='padding:14px'><div style='display:flex;align-items:center;gap:8px;margin-bottom:12px'><button type=button id=shNtBack style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><b style='color:#ffd700;font-size:17px'>🔔 التنبيهات وآخر الزوار</b></div><div id=shNtL></div></div>";md(h);document.getElementById("shNtBack").onclick=function(){document.getElementById("shM").style.display="none";};var bx=document.getElementById("shNtL");(d.requests||[]).forEach(function(u){var r=document.createElement("div");r.style.cssText="display:flex;justify-content:space-between;align-items:center;background:rgba(255,215,0,.14);border:1.5px solid #ffd700;border-radius:13px;padding:10px;margin-bottom:8px";r.innerHTML="<b>➕ طلب صداقة من "+u.nickname+"</b><button type=button style='background:#22c55e;color:#fff;border:none;border-radius:9px;padding:6px 11px;font-weight:900'>✓ قبول</button>";r.querySelector("button").onclick=function(){accShFr(u.pin);openShNotifs();};bx.appendChild(r);});(d.threads||[]).filter(function(x){return x.unread;}).forEach(function(t){var r=document.createElement("div");r.style.cssText="cursor:pointer;background:rgba(168,85,247,.2);border:1px solid #ffd700;border-radius:13px;padding:10px;margin-bottom:8px";r.innerHTML="<b>✉️ رسالة من "+t.nickname+":</b> "+t.last;r.onclick=function(){openChatRoom(t.pin,t.nickname);};bx.appendChild(r);});});};
  window.openShPrivacy=function(){
    fetch("/api/social/privacy").then(function(r){return r.json();}).then(function(d){
      var m=d.pm_mode||"all",lk=Number(d.prof_lock||0);
      var h="<div style='padding:14px'><div style='display:flex;align-items:center;gap:8px;margin-bottom:14px'><button type=button id=shPrvBack style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><b style='color:#ffd700;font-size:17px'>🛡️ إعدادات الخصوصية ومنع الإزعاج</b></div>" +
        "<div style='color:#d8b4fe;font-size:12px;font-weight:800;margin-bottom:7px'>✉️ خصوصية الرسائل الخاصة:</div>" +
        "<div id=pAll style='cursor:pointer;padding:12px;border-radius:14px;margin-bottom:8px;border:1.5px solid "+(m==="all"?"#4ade80":"rgba(255,215,0,.3)")+"'><b>🌐 الجميع (مفتوح)</b> "+(m==="all"?"✓":"")+"</div>" +
        "<div id=pFr style='cursor:pointer;padding:12px;border-radius:14px;margin-bottom:16px;border:1.5px solid "+(m==="friends"?"#ffd700":"rgba(255,215,0,.3)")+"'><b>🛡️ الأصدقاء المعتمدون فقط (منع الرسائل المزعجة)</b> "+(m==="friends"?"✓":"")+"</div>" +
        "<div style='color:#d8b4fe;font-size:12px;font-weight:800;margin-bottom:7px'>👤 خصوصية بيانات البروفايل:</div>" +
        "<div id=lkOff style='cursor:pointer;padding:12px;border-radius:14px;margin-bottom:8px;border:1.5px solid "+(lk===0?"#4ade80":"rgba(255,215,0,.3)")+"'><b>🔓 بروفايل مفتوح للجميع</b> "+(lk===0?"✓":"")+"</div>" +
        "<div id=lkOn style='cursor:pointer;padding:12px;border-radius:14px;border:1.5px solid "+(lk===1?"#ffd700":"rgba(255,215,0,.3)")+"'><b>🔒 قفل بيانات البروفايل (بيانات خاصة)</b> "+(lk===1?"✓":"")+"</div></div>";
      md(h);
      document.getElementById("shPrvBack").onclick=function(){document.getElementById("shM").style.display="none";};
      document.getElementById("pAll").onclick=function(){fetch("/api/social/privacy",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pm_mode:"all"})}).then(openShPrivacy);};
      document.getElementById("pFr").onclick=function(){fetch("/api/social/privacy",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pm_mode:"friends"})}).then(openShPrivacy);};
      document.getElementById("lkOff").onclick=function(){fetch("/api/social/privacy",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({prof_lock:0})}).then(openShPrivacy);};
      document.getElementById("lkOn").onclick=function(){fetch("/api/social/privacy",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({prof_lock:1})}).then(openShPrivacy);};
    });
  };
  setInterval(function(){ldShChat(pin);},2500);
  };
  function ldShChat(pin){
    var bx=document.getElementById("shCb");if(!bx)return;
    fetch("/api/social/chat/"+encodeURIComponent(pin)).then(function(r){return r.json();}).then(function(d){
      if(!d.ok)return;var p=d.peer||{nickname:"عضو",level:1,avatar:""},me=d.me||{nickname:"أنا",level:1,avatar:""};
      var hd=document.getElementById("shPeerHdr");if(hd)hd.innerHTML=avHtml(p.avatar,40)+"<div><b style='font-size:15px'>"+p.nickname+"</b><div style='font-size:11px;color:#4ade80'>● متصل الآن • المستوى "+p.level+"</div></div>";
      if(!d.msgs||!d.msgs.length){bx.innerHTML="<div style='margin:auto;text-align:center;color:#cbd5e1;font-size:12px'>ابدأ المحادثة الآن ✨</div>";return;}
      var s="<div style='align-self:center;background:rgba(255,255,255,.1);color:#e2e8f0;font-size:11px;padding:3px 14px;border-radius:999px;margin:4px 0 10px'>اليوم</div>",prev=null;
      d.msgs.forEach(function(m){
        var first=(prev!==m.mine);prev=m.mine;var u=m.mine?me:p,rk=u.level>=100?"👑":(u.level>=80?"💎":"⭐");
        var mdH=m.media_url?(m.media_type==="video"?"<video src='"+m.media_url+"' controls playsinline style='max-width:220px;border-radius:12px;margin-bottom:4px;display:block'></video>":"<img src='"+m.media_url+"' style='max-width:220px;border-radius:12px;margin-bottom:4px;display:block'>"):"";
        var txH=m.body?"<span style='font-size:14px;line-height:1.45'>"+m.body+"</span>":"";
        if(m.mine){
          if(first)s+="<div style='display:flex;align-items:center;gap:8px;align-self:flex-start;margin-top:8px'>"+avHtml(u.avatar,36)+"<b style='font-size:13px'>"+u.nickname+" "+rk+"</b></div>";
          s+="<div style='align-self:flex-start;margin-right:44px;max-width:75%;background:rgba(255,215,0,.16);border:1px solid rgba(255,215,0,.45);border-radius:16px;padding:7px 12px;text-align:right;margin-bottom:2px'>"+mdH+txH+" <span style='font-size:10px;color:#ffe875;margin-right:6px'>"+m.time+"</span></div>";
        }else{
          if(first)s+="<div style='display:flex;align-items:center;gap:8px;align-self:flex-end;margin-top:8px'><b style='font-size:13px'>"+rk+" "+u.nickname+"</b>"+avHtml(u.avatar,36)+"</div>";
          s+="<div style='align-self:flex-end;margin-left:44px;max-width:75%;background:rgba(88,28,135,.55);border:1px solid rgba(216,180,254,.3);border-radius:16px;padding:7px 12px;text-align:right;margin-bottom:2px'>"+mdH+txH+" <span style='font-size:10px;color:#cbd5e1;margin-right:6px'>"+m.time+"</span></div>";
        }
      });bx.innerHTML=s;bx.scrollTop=bx.scrollHeight;
    });
  }
  function sndShMsg(p){var i=document.getElementById("shIn"),v=(i&&i.value||"").trim();if(!v||!p)return;i.value="";fetch("/api/social/send",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({to:p,body:v})}).then(function(r){return r.json();}).then(function(d){if(!d.ok&&d.locked)alert(d.msg);else ldShChat(p);});}
  function sndShMedia(inp,p){if(!inp.files||!inp.files[0]||!p)return;var fd=new FormData();fd.append("to",p);fd.append("file",inp.files[0]);inp.value="";fetch("/api/social/send_media",{method:"POST",body:fd}).then(function(r){return r.json();}).then(function(d){if(!d.ok)alert(d.msg||"");ldShChat(p);});}
  window.accShFr=function(p){fetch("/api/social/friend/add",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:p})}).then(function(r){return r.json();}).then(function(d){alert(d.msg||"");if(document.getElementById("shChatList"))setShTab(curTab);});};
  window.rejShFr=function(p){fetch("/api/social/friend/rej",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:p})}).then(function(){if(document.getElementById("shChatList"))setShTab(curTab);});};
  window.visitShProfile=function(pin){
    var m=document.getElementById("shM");if(m)m.style.display="none";
    if(typeof window.openUserProfile==="function"){window.openUserProfile(pin);}
    else if(typeof window.viewProfile==="function"){window.viewProfile(pin);}
    else{location.href="/profile/"+encodeURIComponent(pin);}
    setTimeout(function(){applyShProfLock(pin);},350);
  };
  function applyShProfLock(pin){
    fetch("/api/social/prof_status/"+encodeURIComponent(pin)).then(function(r){return r.json();}).then(function(d){
      if(!d.ok)return;
      document.querySelectorAll("div,section").forEach(function(el){
        var tx=(el.innerText||"").trim();
        if(tx.indexOf("- الخيارات")===0||tx.indexOf("الأصدقاء (")===0&&el.parentNode&&el.parentNode.innerText.indexOf("صور ومقاطع")!==-1){
          var box=tx.indexOf("- الخيارات")===0?el:el.parentNode;
          if(d.locked){
            box.dataset.origHtml=box.dataset.origHtml||box.innerHTML;
            box.innerHTML="<div style='margin:16px 12px;padding:22px 14px;text-align:center;background:rgba(255,255,255,.04);border:1.5px dashed rgba(255,215,0,.45);border-radius:16px'><div style='font-size:30px;margin-bottom:6px'>🔒</div><b style='color:#fca5a5;font-size:15px'>بيانات هذا البروفايل خاصة.</b></div>";
          }else if(box.dataset.origHtml){box.innerHTML=box.dataset.origHtml;}
        }
      });
    });
  }
  window.openFindUser=function(ti){md("<div style='padding:14px'><div style='display:flex;align-items:center;gap:8px;margin-bottom:12px'><button type=button id=shFdBack style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><b style='color:#ffd700;font-size:17px'>"+ti+"</b></div><input id=shFdIn placeholder='اكتب الاسم أو رقم PIN...' style='width:100%;padding:12px;border-radius:14px;background:#120424;border:1.8px solid #ffd700;color:#fff;margin-bottom:12px;text-align:right;box-sizing:border-box'><div id=shUL><div style='text-align:center;padding:24px;color:#ffe875'>🔎 اكتب الاسم أو PIN للبحث عنه</div></div></div>");document.getElementById("shFdBack").onclick=openChats;document.getElementById("shFdIn").oninput=function(){srchShU(this.value);};};
  window.srchShU=function(q){var b=document.getElementById("shUL");if(!b||!(q||"").trim())return;fetch("/api/social/users?q="+encodeURIComponent(q.trim())).then(function(r){return r.json();}).then(function(d){b.innerHTML="";(d.users||[]).forEach(function(u){var r=document.createElement("div");r.style.cssText="display:flex;justify-content:space-between;align-items:center;background:rgba(255,255,255,.07);border:1px solid #ffd700;border-radius:14px;padding:10px;margin-bottom:8px";r.innerHTML="<div style='display:flex;align-items:center;gap:9px'>"+avHtml(u.avatar,40)+"<div><b>"+u.nickname+"</b><div style='font-size:11px;color:#ffd700'>PIN:"+u.pin+"</div></div></div><div style='display:flex;gap:6px'><button type=button class=add style='background:#ffd700;color:#260f00;border:none;border-radius:8px;padding:5px 9px;font-weight:900'>➕ إضافة</button><button type=button class=msg style='background:rgba(255,215,0,.2);border:1px solid #ffd700;color:#ffe875;border-radius:8px;padding:5px 9px;font-weight:900'>✉️ مراسلة</button></div>";r.querySelector(".add").onclick=function(){accShFr(u.pin);};r.querySelector(".msg").onclick=function(){openChatRoom(u.pin,u.nickname);};b.appendChild(r);});if(!b.innerHTML)b.innerHTML="لا يوجد عضو مطابق";});};
  window.openShNotifs=function(){fetch("/api/social/threads").then(function(r){return r.json();}).then(function(d){var h="<div style='padding:14px'><div style='display:flex;align-items:center;gap:8px;margin-bottom:12px'><button type=button id=shNtBack style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><b style='color:#ffd700;font-size:17px'>🔔 التنبيهات وآخر الزوار</b></div><div id=shNtL></div></div>";md(h);document.getElementById("shNtBack").onclick=function(){document.getElementById("shM").style.display="none";};var bx=document.getElementById("shNtL");(d.requests||[]).forEach(function(u){var r=document.createElement("div");r.style.cssText="display:flex;justify-content:space-between;align-items:center;background:rgba(255,215,0,.14);border:1.5px solid #ffd700;border-radius:13px;padding:10px;margin-bottom:8px";r.innerHTML="<b>➕ طلب صداقة من "+u.nickname+"</b><button type=button style='background:#22c55e;color:#fff;border:none;border-radius:9px;padding:6px 11px;font-weight:900'>✓ قبول</button>";r.querySelector("button").onclick=function(){accShFr(u.pin);openShNotifs();};bx.appendChild(r);});(d.threads||[]).filter(function(x){return x.unread;}).forEach(function(t){var r=document.createElement("div");r.style.cssText="cursor:pointer;background:rgba(168,85,247,.2);border:1px solid #ffd700;border-radius:13px;padding:10px;margin-bottom:8px";r.innerHTML="<b>✉️ رسالة من "+t.nickname+":</b> "+t.last;r.onclick=function(){openChatRoom(t.pin,t.nickname);};bx.appendChild(r);});});};
  window.openShPrivacy=function(){fetch("/api/social/privacy").then(function(r){return r.json();}).then(function(d){var m=d.pm_mode||"all";md("<div style='padding:14px'><div style='display:flex;align-items:center;gap:8px;margin-bottom:14px'><button type=button id=shPrvBack style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><b style='color:#ffd700;font-size:17px'>🛡️ إعدادات الخصوصية ومنع الإزعاج</b></div><div id=pAll style='cursor:pointer;padding:13px;border-radius:14px;margin-bottom:10px;border:1.5px solid "+(m==="all"?"#4ade80":"rgba(255,215,0,.3)")+"'><b>🌐 الجميع (مفتوح)</b> "+(m==="all"?"✓":"")+"</div><div id=pFr style='cursor:pointer;padding:13px;border-radius:14px;border:1.5px solid "+(m==="friends"?"#ffd700":"rgba(255,215,0,.3)")+"'><b>🛡️ الأصدقاء المعتمدون فقط (منع الإزعاج)</b> "+(m==="friends"?"✓":"")+"</div></div>");document.getElementById("shPrvBack").onclick=function(){document.getElementById("shM").style.display="none";};document.getElementById("pAll").onclick=function(){fetch("/api/social/privacy",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pm_mode:"all"})}).then(openShPrivacy);};document.getElementById("pFr").onclick=function(){fetch("/api/social/privacy",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pm_mode:"friends"})}).then(openShPrivacy);};});};
  setInterval(function(){
    var wr=null;document.querySelectorAll("div,button,a").forEach(function(r){var tx=r.innerText||"";if(tx.indexOf("محفظة وَهَج ش")!==-1&&tx.indexOf("ذكرياتي")===-1&&r.offsetHeight>38&&r.offsetHeight<95)wr=r;});
    if(wr&&wr.parentNode&&!document.getElementById("pmRow")){var pr=document.createElement("div");pr.id="pmRow";pr.style.cssText="display:flex;align-items:center;justify-content:space-between;padding:13px 14px;border-bottom:1px solid rgba(255,215,0,.16);cursor:pointer";pr.onclick=openChats;pr.innerHTML="<span style='color:#cbd5e1;font-size:18px;font-weight:900'>‹</span><div style='display:flex;align-items:center;gap:12px'><b style='color:#fff;font-size:15px'>المحادثات</b>"+avHtml("",36)+"</div>";wr.parentNode.insertBefore(pr,wr);}
    document.querySelectorAll("div,button,a").forEach(function(r){if(r.dataset.hk)return;var tx=(r.innerText||"").trim();if(r.offsetHeight>=38&&r.offsetHeight<=95){if(tx==="إرسال رسالة"){r.dataset.hk="1";r.onclick=function(e){e.stopPropagation();openChats();};}else if(tx.indexOf("التنبيهات وآخر الزوار")!==-1){r.dataset.hk="1";r.addEventListener("click",openShNotifs);}else if(tx.indexOf("إضافة صديق والأصدقاء")!==-1||tx.indexOf("بحث عن أصدقاء")!==-1){r.dataset.hk="1";r.addEventListener("click",function(){openFindUser(tx);});}else if(tx.indexOf("إعدادات الخصوصية")!==-1){r.dataset.hk="1";r.addEventListener("click",openShPrivacy);}}});
  },800);
})();
