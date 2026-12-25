(function(){
  var curTab="all",_tm=null;
  if(!document.getElementById("shAnimCss")){
    var st=document.createElement("style");st.id="shAnimCss";
    st.textContent="@keyframes shPulseM{0%,100%{box-shadow:0 0 6px rgba(255,215,0,.3);transform:scale(1)}50%{box-shadow:0 0 15px rgba(255,215,0,.85);transform:scale(1.04)}}.sh-m-badge{display:inline-block;padding:2px 8px;border-radius:999px;background:rgba(255,215,0,.15);border:1px solid #ffd700;color:#ffe875;font-size:10px;font-weight:900;animation:shPulseM 2s infinite ease-in-out}";
    document.head.appendChild(st);
  }
  function shNotify(msg){
    var t=document.getElementById("shFloatToast");
    if(!t){t=document.createElement("div");t.id="shFloatToast";t.style.cssText="position:fixed;top:18px;left:50%;transform:translateX(-50%);background:linear-gradient(135deg,#2b0d4e,#180530);border:1.5px solid #ffd700;color:#ffe875;padding:11px 20px;border-radius:14px;font-weight:900;font-size:13px;z-index:999999;box-shadow:0 8px 25px rgba(0,0,0,.65);transition:opacity .3s;text-align:center;max-width:88%";document.body.appendChild(t);}
    t.textContent=msg;t.style.display="block";t.style.opacity="1";
    clearTimeout(window._shTt);window._shTt=setTimeout(function(){t.style.opacity="0";setTimeout(function(){t.style.display="none";},300);},2400);
  }
  document.addEventListener("click",function(e){
    var m1=document.getElementById("shTopMenu"),b1=document.getElementById("shDotsBtn");
    if(m1&&m1.style.display==="block"&&!m1.contains(e.target)&&e.target!==b1)m1.style.display="none";
    var m2=document.getElementById("shChatMenu"),b2=document.getElementById("shChatDots");
    if(m2&&m2.style.display==="block"&&!m2.contains(e.target)&&e.target!==b2)m2.style.display="none";
  });
  function md(b){
    var m=document.getElementById("shM");
    if(!m){m=document.createElement("div");m.id="shM";m.style.cssText="display:none;position:fixed;inset:0;background:linear-gradient(180deg,#1a0633,#0b0217);z-index:99999;overflow-y:auto";m.innerHTML="<div id=shMB style='width:100%;min-height:100vh;max-width:520px;margin:0 auto;color:#fff;display:flex;flex-direction:column'></div>";document.body.appendChild(m);}
    if(_tm){clearInterval(_tm);_tm=null;}
    document.getElementById("shMB").innerHTML=b;m.style.display="block";
  }
  function avHtml(av,sz){
    return av?"<img src='"+av+"' style='width:"+sz+"px;height:"+sz+"px;border-radius:50%;object-fit:cover;border:2px solid #ffd700;display:block;flex-shrink:0'>":"<div style='width:"+sz+"px;height:"+sz+"px;border-radius:50%;background:radial-gradient(circle,#3b1768,#160829);border:2px solid #ffd700;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd700;font-size:"+Math.round(sz*0.44)+"px;flex-shrink:0'>ش</div>";
  }
  window.visitShProfile=function(pin){var m=document.getElementById("shM");if(m)m.style.display="none";location.href="/profile/"+encodeURIComponent(pin);};
  window.playShVoice=function(btn,u){if(window._shAud){window._shAud.pause();if(window._shAudB)window._shAudB.textContent="▶";if(window._shAudU===u){window._shAud=null;window._shAudU="";return;}}var a=new Audio(u);window._shAud=a;window._shAudU=u;window._shAudB=btn;btn.textContent="⏸";a.onended=function(){btn.textContent="▶";window._shAud=null;window._shAudU="";};a.play();};
  window.openWaPreview=function(inp,pin){if(!inp.files||!inp.files[0]||!pin)return;var f=inp.files[0],u=URL.createObjectURL(f),iv=f.type.indexOf("video/")===0,vo=false,ov=document.getElementById("shMediaOv");if(!ov){ov=document.createElement("div");ov.id="shMediaOv";ov.style.cssText="position:fixed;inset:0;background:#0b0217;z-index:999999;display:flex;flex-direction:column;justify-content:space-between;padding:14px";document.body.appendChild(ov);}var pe=iv?"<video src="+u+" controls playsinline style=max-width:100%;max-height:70vh;border-radius:16px;margin:auto></video>":"<img src="+u+" style=max-width:100%;max-height:70vh;border-radius:16px;margin:auto>";ov.innerHTML="<div style=display:flex;justify-content:space-between;align-items:center><button type=button id=waPrevX style=background:rgba(255,255,255,.12);border:none;color:#fff;width:38px;height:38px;border-radius:50%;font-size:19px>✕</button><span style=color:#ffd700;font-weight:900;font-size:13px>معاينة قبل الإرسال</span><span></span></div>"+pe+"<div style=display:flex;gap:8px;align-items:center;padding-top:8px><button type=button id=waPrevSnd style=width:44px;height:44px;border-radius:50%;border:none;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900;font-size:18px;flex-shrink:0>➤</button><div style=flex:1;display:flex;align-items:center;background:rgba(255,255,255,.1);border:1.5px solid rgba(255,215,0,.45);border-radius:999px;padding:3px 12px><input id=waCapIn placeholder=شرح_توضيحي... style=flex:1;background:none;border:none;outline:none;color:#fff;text-align:right;font-size:14px;padding:8px 4px><button type=button id=waPrevVo style=width:32px;height:32px;border-radius:50%;border:1.5px solid #ffd700;background:rgba(255,255,255,.08);color:#ffe875;font-weight:900;font-size:14px>①</button></div></div>";ov.style.display="flex";document.getElementById("waPrevX").onclick=function(){ov.style.display="none";ov.innerHTML="";inp.value="";};document.getElementById("waPrevVo").onclick=function(){vo=!vo;this.style.background=vo?"#22c55e":"rgba(255,255,255,.08)";this.style.color=vo?"#fff":"#ffe875";shNotify(vo?"① تم تفعيل العرض لمرة واحدة":"تم إلغاء العرض لمرة واحدة");};document.getElementById("waPrevSnd").onclick=function(){var cap=(document.getElementById("waCapIn").value||"").trim(),fd=new FormData();fd.append("to",pin);fd.append("file",f);fd.append("view_once",vo?"1":"0");fd.append("caption",cap);ov.style.display="none";ov.innerHTML="";inp.value="";shNotify("⏳ جاري الإرسال...");fetch("/api/social/send_media",{method:"POST",body:fd}).then(function(r){return r.json();}).then(function(d){if(!d.ok)shNotify(d.msg||"");window._lastSig="";ldShChat(pin);});};};
  window.openChats=function(){
    var h="<div style='padding:12px 14px;position:relative'><div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:14px'><div style='display:flex;align-items:center;gap:9px'><button type=button id=shCloseBtn style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><div id=shMeTop style='display:flex;align-items:center;gap:8px'>"+avHtml("",38)+"</div></div><div style='display:flex;align-items:center;gap:14px;position:relative'><button type=button id=shAddBtn style='background:none;border:none;color:#fff;font-size:19px'>👤+</button><button type=button id=shSrchBtn style='background:none;border:none;color:#fff;font-size:18px'>🔍</button><button type=button id=shDotsBtn style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>⋮</button><div id=shTopMenu style='display:none;position:absolute;top:36px;left:0;width:225px;background:#241338;border:1.5px solid #ffd700;border-radius:14px;z-index:99'><div id=shMarkReadBtn style='padding:13px 14px;border-bottom:1px solid rgba(255,215,0,.15);font-size:13px;font-weight:800'>✉️ تعيين جميع الرسائل كمقروءة</div><div id=shClearAllBtn style='padding:13px 14px;font-size:13px;font-weight:800;color:#fca5a5'>🗑️ حذف جميع المحادثات</div></div></div></div><div style='display:grid;grid-template-columns:repeat(4,1fr);gap:7px;margin-bottom:14px'><button type=button id=tb_all style='padding:7px 2px;border-radius:999px;border:1px solid #ffd700;background:#ffd700;color:#260f00;font-weight:900;font-size:12px'>الكل</button><button type=button id=tb_ch style='padding:7px 2px;border-radius:999px;border:none;background:rgba(255,255,255,.08);color:#fff;font-weight:800;font-size:12px'>القنوات</button><button type=button id=tb_pm style='padding:7px 2px;border-radius:999px;border:none;background:rgba(255,255,255,.08);color:#fff;font-weight:800;font-size:12px'>الخاص</button><button type=button id=tb_rq style='padding:7px 2px;border-radius:999px;border:none;background:rgba(255,255,255,.08);color:#fff;font-weight:800;font-size:12px'>الطلبات <span id=rqCnt></span></button></div><div style='color:#60a5fa;font-weight:900;font-size:14px;text-align:right;margin-bottom:8px'>المحادثات</div><div id=shChatList></div></div>";
    md(h);
    document.getElementById("shCloseBtn").onclick=function(){document.getElementById("shM").style.display="none";};
    document.getElementById("shAddBtn").onclick=function(){openFindUser("➕ إضافة صديق");};
    document.getElementById("shSrchBtn").onclick=function(){openFindUser("🔍 بحث عن عضو");};
    document.getElementById("shDotsBtn").onclick=function(e){e.stopPropagation();var m=document.getElementById("shTopMenu");m.style.display=m.style.display==="block"?"none":"block";};
    document.getElementById("shMarkReadBtn").onclick=function(){fetch("/api/social/mark_all_read",{method:"POST"}).then(function(){document.getElementById("shTopMenu").style.display="none";setShTab(curTab);});};
    document.getElementById("shClearAllBtn").onclick=function(){fetch("/api/social/clear_all",{method:"POST"}).then(function(){document.getElementById("shTopMenu").style.display="none";setShTab(curTab);});};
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
      var rqEl=document.getElementById("rqCnt");if(rqEl)rqEl.textContent=(d.requests&&d.requests.length)?"("+d.requests.length+")":"";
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
    window._shVoMode=false;window._shAudVo=false;window._lastSig="";window._shMePin="";
    var _mSvg="<svg width=20 height=20 viewBox='0 0 24 24' fill=none stroke=#260f00 stroke-width=2.4 stroke-linecap=round stroke-linejoin=round><rect x=9 y=2 width=6 height=11 rx=3></rect><path d='M5 10a7 7 0 0 0 14 0'></path><line x1=12 y1=19 x2=12 y2=22></line></svg>";
    var _sSvg="<span style=font-size:18px;font-weight:900>➤</span>";
    var b="<div style='position:sticky;top:0;z-index:20;background:#1a0633;display:flex;justify-content:space-between;align-items:center;padding:11px 14px;border-bottom:1px solid rgba(255,215,0,.22)'><div style='display:flex;align-items:center;gap:10px'><button type=button id=shBackChats style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><div id=shPeerHdr style='display:flex;align-items:center;gap:9px;cursor:pointer'>"+avHtml("",40)+"<div><b style='font-size:15px'>"+nk+"</b><div style='font-size:11px;color:#4ade80'>● متصل الآن</div></div></div></div><div style='position:relative'><button type=button id=shChatDots style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>⋮</button><div id=shChatMenu style='display:none;position:absolute;top:36px;left:0;width:190px;background:#241338;border:1.5px solid #ffd700;border-radius:14px;z-index:99'><div id=shProfBtn style='padding:13px 14px;border-bottom:1px solid rgba(255,215,0,.15);font-size:13px;font-weight:800'>👤 الملف الشخصي</div><div id=shFavBtn style='padding:13px 14px;font-size:13px;font-weight:800'>⭐ المفضلة</div><div id=shBlkBtn style='padding:13px 14px;border-top:1px solid rgba(255,215,0,.15);font-size:13px;font-weight:800;color:#fca5a5'>🚫 حظر / فك حظر</div></div></div></div><div id=shCb style='flex:1;min-height:calc(100vh - 135px);overflow-y:auto;padding:10px 12px 76px;display:flex;flex-direction:column;gap:4px'></div><div style='position:fixed;bottom:0;left:0;right:0;max-width:520px;margin:0 auto;background:#120424;padding:8px 10px;border-top:1px solid rgba(255,215,0,.2);display:flex;gap:8px;align-items:center;z-index:50'><button type=button id=shActBtn style='width:42px;height:42px;border-radius:50%;border:none;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900;display:flex;align-items:center;justify-content:center;box-shadow:0 3px 12px rgba(255,215,0,.35);flex-shrink:0'>"+_mSvg+"</button><button type=button id=shAudVoBtn title='تسجيل صوتي لمرة واحدة' style='width:32px;height:32px;border-radius:50%;border:1.5px solid rgba(255,215,0,.45);background:rgba(255,255,255,.08);color:#cbd5e1;font-weight:900;font-size:13px;flex-shrink:0'>①</button><div style='flex:1;display:flex;align-items:center;background:rgba(255,255,255,.08);border:1.5px solid rgba(255,215,0,.45);border-radius:999px;padding:2px 12px'><input id=shIn placeholder='مراسلة...' style='flex:1;background:none;border:none;outline:none;color:#fff;text-align:right;font-size:14px;padding:8px 4px'><input type=file id=shMediaIn accept='image/*,video/*' style='display:none'><button type=button id=shPlusBtn title='إرفاق صورة أو فيديو' style='background:none;border:none;color:#ffd700;font-size:20px;font-weight:900;padding:0 4px'>📎</button></div></div>";
    md(b);
    document.getElementById("shBackChats").onclick=openChats;
    document.getElementById("shPeerHdr").onclick=function(){visitShProfile(pin);};
    document.getElementById("shChatDots").onclick=function(e){e.stopPropagation();var m=document.getElementById("shChatMenu");m.style.display=m.style.display==="block"?"none":"block";};
    document.getElementById("shProfBtn").onclick=function(){document.getElementById("shChatMenu").style.display="none";visitShProfile(pin);};
    document.getElementById("shFavBtn").onclick=function(){fetch("/api/social/fav",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:pin})}).then(function(r){return r.json();}).then(function(d){document.getElementById("shChatMenu").style.display="none";shNotify(d.fav?"⭐ تمت الإضافة إلى المفضلة":"تمت الإزالة من المفضلة");});};
    document.getElementById("shBlkBtn").onclick=function(){fetch("/api/social/block",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:pin})}).then(function(r){return r.json();}).then(function(d){document.getElementById("shChatMenu").style.display="none";shNotify(d.blocked?"🚫 تم حظر العضو بنجاح":"✓ تم فك الحظر عن العضو");});};
    var inp=document.getElementById("shIn"),act=document.getElementById("shActBtn"),_rec=null,_chunks=[],_recSec=0,_recIv=null;
    inp.oninput=function(){if(_rec&&_rec.state==="recording")return;act.innerHTML=inp.value.trim()?_sSvg:_mSvg;};
    inp.onkeydown=function(e){if(e.key==="Enter"&&inp.value.trim()){sndShMsg(pin);act.innerHTML=_mSvg;}};
    act.onclick=function(){
      if(inp.value.trim()){sndShMsg(pin);act.innerHTML=_mSvg;return;}
      if(_rec&&_rec.state==="recording"){_rec.stop();clearInterval(_recIv);act.innerHTML=_mSvg;act.style.background="linear-gradient(135deg,#b88214,#ffe46b)";inp.placeholder="مراسلة...";return;}
      if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){shNotify("المتصفح لا يدعم التسجيل الصوتي");return;}
      navigator.mediaDevices.getUserMedia({audio:true}).then(function(st){
        _chunks=[];_rec=new MediaRecorder(st);
        _rec.ondataavailable=function(e){if(e.data.size>0)_chunks.push(e.data);};
        _rec.onstop=function(){st.getTracks().forEach(function(t){t.stop();});var bl=new Blob(_chunks,{type:"audio/webm"});var fd=new FormData();fd.append("to",pin);fd.append("file",bl,"voice.webm");fd.append("view_once",window._shAudVo?"1":"0");window._shAudVo=false;var avb=document.getElementById("shAudVoBtn");if(avb){avb.style.background="rgba(255,255,255,.08)";avb.style.color="#cbd5e1";}fetch("/api/social/send_media",{method:"POST",body:fd}).then(function(){window._lastSig="";ldShChat(pin);});};
        _rec.start();_recSec=0;act.style.background="#ef4444";act.innerHTML="<span style=color:#fff;font-size:15px>⏹</span>";
        _recIv=setInterval(function(){_recSec++;inp.placeholder="جاري التسجيل... "+_recSec+"ث";},1000);
      }).catch(function(){shNotify("يرجى السماح بصلاحية الميكروفون");});
    };
    document.getElementById("shAudVoBtn").onclick=function(){window._shAudVo=!window._shAudVo;this.style.background=window._shAudVo?"#22c55e":"rgba(255,255,255,.08)";this.style.color=window._shAudVo?"#fff":"#cbd5e1";shNotify(window._shAudVo?"① التسجيل الصوتي القادم لمرة واحدة":"تم إلغاء وضع الصوت لمرة واحدة");};document.getElementById("shPlusBtn").onclick=function(){document.getElementById("shMediaIn").click();};
    document.getElementById("shMediaIn").onchange=function(){openWaPreview(this,pin);};
    ldShChat(pin);_tm=setInterval(function(){ldShChat(pin);},2500);
  };
  window.openShViewer=function(url,mtype,isVo){
    var ov=document.getElementById("shMediaOv");
    if(!ov){ov=document.createElement("div");ov.id="shMediaOv";ov.style.cssText="position:fixed;inset:0;background:rgba(8,2,18,.97);z-index:999999;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:16px";document.body.appendChild(ov);}
    var body=mtype==="audio"?"<div style=padding:24px;border-radius:18px;border:1.5px solid #ffd700;background:#1a0633;text-align:center><div style=font-size:38px;margin-bottom:10px>🎤</div><audio src='"+url+"' controls autoplay controlsList='nodownload'></audio></div>":mtype==="video"?"<video src='"+url+"' controls autoplay playsinline controlsList='nodownload noplaybackrate' oncontextmenu='return false' style='max-width:100%;max-height:80vh;border-radius:16px;border:1.5px solid #ffd700'></video>":"<img src='"+url+"' oncontextmenu='return false' style='max-width:100%;max-height:80vh;border-radius:16px;border:1.5px solid #ffd700'>";
    var blurFn=function(){if(isVo)ov.style.filter="blur(38px)";};var unblurFn=function(){ov.style.filter="none";};if(isVo){window.addEventListener("blur",blurFn);window.addEventListener("focus",unblurFn);}var warn=isVo?"<div style='color:#ffe875;font-size:12px;margin-bottom:10px;font-weight:800'>① عرض لمرة واحدة — سيختفي فور الإغلاق</div>":"";
    ov.innerHTML="<button type=button id=shOvClose style='position:absolute;top:16px;right:16px;background:rgba(255,215,0,.2);border:1.5px solid #ffd700;color:#ffd700;border-radius:50%;width:40px;height:40px;font-size:20px;font-weight:900'>✕</button>"+warn+body;
    ov.style.display="flex";
    document.getElementById("shOvClose").onclick=function(){ov.style.display="none";ov.innerHTML="";if(isVo){window._lastSig="";}};
  };
  window.openShViewOnce=function(mid){fetch("/api/social/view_once/"+mid,{method:"POST"}).then(function(r){return r.json();}).then(function(d){if(!d.ok){shNotify(d.msg||"تم فتح هذا الوسيط مسبقاً");return;}openShViewer(d.media_url,d.media_type,true);});};
  function ldShChat(pin){
    var bx=document.getElementById("shCb");if(!bx)return;
    fetch("/api/social/chat/"+encodeURIComponent(pin)).then(function(r){return r.json();}).then(function(d){
      if(!d.ok)return;var p=d.peer||{nickname:"عضو",level:1,medal:"⭐ وسام التميز",avatar:""},me=d.me||{nickname:"أنا",level:1,medal:"⭐ وسام التميز",avatar:""};
      var hd=document.getElementById("shPeerHdr");if(hd)hd.innerHTML=avHtml(p.avatar,42)+"<div><b style='font-size:15px'>"+p.nickname+"</b><div style='font-size:11px;color:#4ade80;margin-top:2px'>● متصل الآن • <span class='sh-m-badge'>"+(p.medal||"")+" • المستوى "+p.level+" • 🏆 #"+(p.rank||1)+"</span></div></div>";
      var sig=JSON.stringify((d.msgs||[]).map(function(x){return [x.id,x.view_once];}));
      if(sig===window._lastSig)return;window._lastSig=sig;
      if(!d.msgs||!d.msgs.length){bx.innerHTML="<div style='margin:auto;text-align:center;color:#cbd5e1;font-size:12px'>ابدأ المحادثة الآن ✨</div>";return;}
      var s="<div style='align-self:center;background:rgba(255,255,255,.1);color:#e2e8f0;font-size:11px;padding:3px 14px;border-radius:999px;margin:4px 0 10px'>اليوم</div>",prev=null;
      d.msgs.forEach(function(m){
        var first=(prev!==m.mine);prev=m.mine;var u=m.mine?me:p,mdH="";
        if(m.view_once===1){var lbl=m.media_type==="video"?"① مقطع فيديو (عرض لمرة واحدة)":(m.media_type==="audio"?"① رسالة صوتية (مرة واحدة)":"① صورة (عرض لمرة واحدة)");mdH="<div "+(m.mine?"":"onclick='openShViewOnce("+m.id+")'")+" style='cursor:pointer;padding:9px 14px;border-radius:12px;border:1.5px dashed #ffd700;background:rgba(255,215,0,.12);color:#ffe875;font-weight:900;font-size:13px;margin-bottom:4px'>"+(m.mine?"① أرسلت وسيطاً للعرض لمرة واحدة":lbl)+"</div>";}
        else if(m.view_once===2){mdH="<div style='padding:7px 12px;border-radius:12px;border:1px solid rgba(255,255,255,.18);color:#94a3b8;font-style:italic;font-size:12px;margin-bottom:4px'>① تم الفتح</div>";}
        else if(m.media_url){
          if(m.media_type==="video")mdH="<video src='"+m.media_url+"' controls playsinline preload='metadata' controlsList='nodownload noplaybackrate' oncontextmenu='return false' style='width:230px;max-width:100%;border-radius:12px;margin-bottom:4px;display:block;border:1px solid rgba(255,215,0,.4);background:#000'></video>";
          else if(m.media_type==="audio")mdH="<div style=display:flex;align-items:center;gap:10px;min-width:190px;padding:4px 2px;margin-bottom:4px><button type=button class=shVoiceBtn data-u="+m.media_url+" style=width:34px;height:34px;border-radius:50%;border:none;background:#ffd700;color:#260f00;font-weight:900;font-size:14px;flex-shrink:0>▶</button><div style=flex:1;height:4px;background:rgba(255,215,0,.35);border-radius:4px></div><span style=font-size:11px;color:#ffe875>🎤 صوت</span></div>";
          else mdH="<img src='"+m.media_url+"' onclick=\"openShViewer('"+m.media_url+"','image',false)\" oncontextmenu='return false' style='max-width:220px;border-radius:12px;margin-bottom:4px;display:block;cursor:pointer'>";
        }
        var txH=m.body?"<span style='font-size:14px;line-height:1.45'>"+m.body+"</span>":"",bdg="<span class='sh-m-badge'>"+(u.medal||"")+" • المستوى "+u.level+" • 🏆 #"+(u.rank||1)+"</span>";
        if(m.mine){if(first)s+="<div style='display:flex;align-items:center;gap:8px;align-self:flex-start;margin-top:8px'><div>"+avHtml(u.avatar,36)+"</div><div><b style='font-size:13px'>"+u.nickname+"</b> "+bdg+"</div></div>";s+="<div style='align-self:flex-start;margin-right:44px;max-width:78%;background:rgba(255,215,0,.16);border:1px solid rgba(255,215,0,.45);border-radius:16px;padding:7px 12px;text-align:right;margin-bottom:2px'>"+mdH+txH+" <span style='font-size:10px;color:#ffe875;margin-right:6px'>"+m.time+"</span></div>";}
        else{if(first)s+="<div style='display:flex;align-items:center;gap:8px;align-self:flex-end;margin-top:8px'><div>"+bdg+" <b style='font-size:13px'>"+u.nickname+"</b></div><div class=shPeerAv style='cursor:pointer'>"+avHtml(u.avatar,36)+"</div></div>";s+="<div style='align-self:flex-end;margin-left:44px;max-width:78%;background:rgba(88,28,135,.55);border:1px solid rgba(216,180,254,.3);border-radius:16px;padding:7px 12px;text-align:right;margin-bottom:2px'>"+mdH+txH+" <span style='font-size:10px;color:#cbd5e1;margin-right:6px'>"+m.time+"</span></div>";}
      });bx.innerHTML=s;bx.querySelectorAll(".shPeerAv").forEach(function(el){el.onclick=function(){visitShProfile(pin);};});bx.querySelectorAll(".shVoiceBtn").forEach(function(b){b.onclick=function(){playShVoice(b,b.dataset.u);};});bx.scrollTop=bx.scrollHeight;
    });
  }
  function sndShMsg(p){var i=document.getElementById("shIn"),v=(i&&i.value||"").trim();if(!v||!p)return;i.value="";fetch("/api/social/send",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({to:p,body:v})}).then(function(r){return r.json();}).then(function(d){if(!d.ok&&(d.locked||d.intro_used))shNotify(d.msg);else{window._lastSig="";ldShChat(p);}});}
  function sndShMedia(inp,p){if(!inp.files||!inp.files[0]||!p)return;var fd=new FormData();fd.append("to",p);fd.append("file",inp.files[0]);fd.append("view_once",window._shVoMode?"1":"0");inp.value="";window._shVoMode=false;var vb=document.getElementById("shVoBtn");if(vb){vb.style.background="rgba(255,255,255,.08)";vb.style.color="#cbd5e1";}fetch("/api/social/send_media",{method:"POST",body:fd}).then(function(r){return r.json();}).then(function(d){if(!d.ok)shNotify(d.msg||"");window._lastSig="";ldShChat(p);});}
  window.accShFr=function(p){fetch("/api/social/friend/add",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:p})}).then(function(r){return r.json();}).then(function(d){if(d.msg)shNotify(d.msg);if(document.getElementById("shChatList"))setShTab(curTab);});};
  window.rejShFr=function(p){fetch("/api/social/friend/rej",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin:p})}).then(function(){if(document.getElementById("shChatList"))setShTab(curTab);});};
  window.openFindUser=function(ti){md("<div style='padding:14px'><div style='display:flex;align-items:center;gap:8px;margin-bottom:12px'><button type=button id=shFdBack style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><b style='color:#ffd700;font-size:17px'>"+ti+"</b></div><input id=shFdIn placeholder='اكتب الاسم أو رقم PIN...' style='width:100%;padding:12px;border-radius:14px;background:#120424;border:1.8px solid #ffd700;color:#fff;margin-bottom:12px;text-align:right;box-sizing:border-box'><div id=shUL><div style='text-align:center;padding:24px;color:#ffe875'>🔎 اكتب الاسم أو PIN للبحث عنه</div></div></div>");document.getElementById("shFdBack").onclick=openChats;document.getElementById("shFdIn").oninput=function(){srchShU(this.value);};};
  window.srchShU=function(q){var b=document.getElementById("shUL");if(!b||!(q||"").trim())return;fetch("/api/social/users?q="+encodeURIComponent(q.trim())).then(function(r){return r.json();}).then(function(d){b.innerHTML="";(d.users||[]).forEach(function(u){var r=document.createElement("div");r.style.cssText="display:flex;justify-content:space-between;align-items:center;background:rgba(255,255,255,.07);border:1px solid #ffd700;border-radius:14px;padding:10px;margin-bottom:8px";r.innerHTML="<div style='display:flex;align-items:center;gap:9px'>"+avHtml(u.avatar,40)+"<div><b>"+u.nickname+"</b><div style='font-size:11px;color:#ffd700'>PIN:"+u.pin+"</div></div></div><div style='display:flex;gap:6px'><button type=button class=add style='background:#ffd700;color:#260f00;border:none;border-radius:8px;padding:5px 9px;font-weight:900'>➕ إضافة</button><button type=button class=msg style='background:rgba(255,215,0,.2);border:1px solid #ffd700;color:#ffe875;border-radius:8px;padding:5px 9px;font-weight:900'>✉️ مراسلة</button></div>";r.querySelector(".add").onclick=function(){accShFr(u.pin);};r.querySelector(".msg").onclick=function(){openChatRoom(u.pin,u.nickname);};b.appendChild(r);});if(!b.innerHTML)b.textContent="لا يوجد عضو مطابق";});};
  window.openShNotifs=function(){fetch("/api/social/threads").then(function(r){return r.json();}).then(function(d){var h="<div style='padding:14px'><div style='display:flex;align-items:center;gap:8px;margin-bottom:12px'><button type=button id=shNtBack style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><b style='color:#ffd700;font-size:17px'>🔔 التنبيهات وآخر الزوار</b></div><div id=shNtL></div></div>";md(h);document.getElementById("shNtBack").onclick=function(){document.getElementById("shM").style.display="none";};var bx=document.getElementById("shNtL");fetch("/api/social/visitors").then(function(r){return r.json();}).then(function(v){(v.visitors||[]).forEach(function(x){var r=document.createElement("div");r.style.cssText="cursor:pointer;background:rgba(255,215,0,.08);border:1px solid rgba(255,215,0,.35);border-radius:13px;padding:10px;margin-bottom:8px;display:flex;justify-content:space-between";r.innerHTML="<span>👁️ زار بروفايلك: <b>"+x.nickname+"</b></span><span style='font-size:11px;color:#ffd700'>"+x.time+"</span>";r.onclick=function(){visitShProfile(x.pin);};bx.appendChild(r);});});(d.requests||[]).forEach(function(u){var r=document.createElement("div");r.style.cssText="display:flex;justify-content:space-between;align-items:center;background:rgba(255,215,0,.14);border:1.5px solid #ffd700;border-radius:13px;padding:10px;margin-bottom:8px";r.innerHTML="<b>➕ طلب صداقة من "+u.nickname+"</b><button type=button style='background:#22c55e;color:#fff;border:none;border-radius:9px;padding:6px 11px;font-weight:900'>✓ قبول</button>";r.querySelector("button").onclick=function(){accShFr(u.pin);openShNotifs();};bx.appendChild(r);});(d.threads||[]).filter(function(x){return x.unread;}).forEach(function(t){var r=document.createElement("div");r.style.cssText="cursor:pointer;background:rgba(168,85,247,.2);border:1px solid #ffd700;border-radius:13px;padding:10px;margin-bottom:8px";r.innerHTML="<b>✉️ رسالة من "+t.nickname+":</b> "+t.last;r.onclick=function(){openChatRoom(t.pin,t.nickname);};bx.appendChild(r);});});};
  window.openShPrivacy=function(){fetch("/api/social/privacy").then(function(r){return r.json();}).then(function(d){var m=d.pm_mode||"all",lk=Number(d.prof_lock||0);var h="<div style='padding:14px'><div style='display:flex;align-items:center;gap:8px;margin-bottom:14px'><button type=button id=shPrvBack style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><b style='color:#ffd700;font-size:17px'>🛡️ الخصوصية ومنع الإزعاج</b></div><div style='color:#d8b4fe;font-size:12px;margin-bottom:6px'>✍️ توقيعك الملكي في البروفايل:</div><div style='display:flex;gap:6px;margin-bottom:14px'><input id=shBioIn placeholder='اكتب حكمتك أو توقيعك...' style='flex:1;padding:9px 12px;border-radius:11px;background:#120424;border:1px solid #ffd700;color:#fff;text-align:right'><button type=button id=shBioBtn style='padding:9px 14px;border-radius:11px;border:none;background:#ffd700;color:#260f00;font-weight:900'>حفظ</button></div><div style='color:#d8b4fe;font-size:12px;margin-bottom:7px'>✉️ الرسائل الخاصة:</div><div id=pAll style='cursor:pointer;padding:12px;border-radius:14px;margin-bottom:8px;border:1.5px solid "+(m==="all"?"#4ade80":"rgba(255,215,0,.3)")+"'><b>🌐 الجميع</b> "+(m==="all"?"✓":"")+"</div><div id=pFr style='cursor:pointer;padding:12px;border-radius:14px;margin-bottom:16px;border:1.5px solid "+(m==="friends"?"#ffd700":"rgba(255,215,0,.3)")+"'><b>🛡️ الأصدقاء المعتمدون فقط</b> "+(m==="friends"?"✓":"")+"</div><div style='color:#d8b4fe;font-size:12px;margin-bottom:7px'>👤 قفل البروفايل:</div><div id=lkOff style='cursor:pointer;padding:12px;border-radius:14px;margin-bottom:8px;border:1.5px solid "+(lk===0?"#4ade80":"rgba(255,215,0,.3)")+"'><b>🔓 بروفايل مفتوح</b> "+(lk===0?"✓":"")+"</div><div id=lkOn style='cursor:pointer;padding:12px;border-radius:14px;border:1.5px solid "+(lk===1?"#ffd700":"rgba(255,215,0,.3)")+"'><b>🔒 قفل بيانات البروفايل</b> "+(lk===1?"✓":"")+"</div><div style='margin-top:16px;padding-top:12px;border-top:1px solid rgba(255,215,0,.25)'><div style='color:#ffd700;font-size:13px;font-weight:900;margin-bottom:8px'>👑 صور الدروع الملكية السبعة (رفع من الاستوديو):</div><div id=shRankUpBox style='display:grid;grid-template-columns:repeat(2,1fr);gap:7px'></div></div></div>";md(h);
    var rNames=["1: عضو ش","2: بداية ش","3: نجم (ماسة)","4: متألق (ماستان)","5: نخبة (3 ماسات)","6: عميد (الحمراء)","7: قمة (التاج 200)"];
    var rb=document.getElementById("shRankUpBox");
    if(rb){rNames.forEach(function(nm,i){var idx=i+1,btn=document.createElement("button");btn.type="button";btn.style.cssText="padding:9px 8px;border-radius:11px;border:1px solid #ffd700;background:rgba(255,215,0,.1);color:#ffe875;font-size:11px;font-weight:800;cursor:pointer";btn.textContent="📷 رفع درع "+nm;btn.onclick=function(){var fi=document.createElement("input");fi.type="file";fi.accept="image/*";fi.onchange=function(){if(!fi.files||!fi.files[0])return;var fd=new FormData();fd.append("idx",String(idx));fd.append("file",fi.files[0]);shNotify("⏳ جاري حفظ درع "+nm+"...");fetch("/api/social/upload_rank_img",{method:"POST",body:fd}).then(function(r){return r.json();}).then(function(res){if(res.ok){btn.style.background="#22c55e";btn.style.color="#fff";btn.textContent="✓ تم حفظ "+nm;shNotify("✓ تم اعتماد صورة الدرع "+idx+" بنجاح!");}});};fi.click();};rb.appendChild(btn);});}document.getElementById("shPrvBack").onclick=function(){document.getElementById("shM").style.display="none";};fetch("/api/social/bio").then(function(r){return r.json();}).then(function(b){var bi=document.getElementById("shBioIn");if(bi&&b.bio)bi.value=b.bio;});document.getElementById("shBioBtn").onclick=function(){var v=document.getElementById("shBioIn").value;fetch("/api/social/bio",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({bio:v})}).then(function(){shNotify("✓ تم حفظ توقيعك الملكي بنجاح");});};document.getElementById("pAll").onclick=function(){fetch("/api/social/privacy",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pm_mode:"all"})}).then(openShPrivacy);};document.getElementById("pFr").onclick=function(){fetch("/api/social/privacy",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pm_mode:"friends"})}).then(openShPrivacy);};document.getElementById("lkOff").onclick=function(){fetch("/api/social/privacy",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({prof_lock:0})}).then(openShPrivacy);};document.getElementById("lkOn").onclick=function(){fetch("/api/social/privacy",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({prof_lock:1})}).then(openShPrivacy);};});};
  function syncShBadges(){
    fetch("/api/social/badge_count").then(function(r){return r.json();}).then(function(d){
      if(!d.ok)return;
      document.querySelectorAll("div,span,b,p").forEach(function(el){
        if(el.children.length===0){
          var tx=(el.textContent||"").trim();
          if(tx.indexOf("التنبيهات وآخر الزوار")!==-1)el.textContent="التنبيهات وآخر الزوار ("+d.total+")";
          if(tx.indexOf("إضافة صديق والأصدقاء")!==-1)el.textContent="إضافة صديق والأصدقاء ("+d.requests+")";
        }
      });
      var btm=document.getElementById("shBtmBadge");
      if(!btm){
        document.querySelectorAll("div,a,button").forEach(function(el){
          if((el.textContent||"").trim()==="البروفايل"&&el.offsetHeight>25&&el.offsetHeight<75&&!document.getElementById("shBtmBadge")){
            el.style.position="relative";
            var sp=document.createElement("span");sp.id="shBtmBadge";
            sp.style.cssText="position:absolute;top:2px;right:8px;background:#ef4444;color:#fff;font-size:10px;font-weight:900;padding:1px 6px;border-radius:999px;display:none";
            el.appendChild(sp);btm=sp;
          }
        });
      }
      if(btm){btm.textContent=d.total;btm.style.display=d.total>0?"inline-block":"none";}
    });
  }
  function cleanProfileUi(){
    document.querySelectorAll("div,label,span,p").forEach(function(el){
      if(el.children.length===0&&(el.textContent||"").trim().indexOf("تغيير صورة الغلاف")!==-1){
        el.style.display="none";
        if(el.nextElementSibling)el.nextElementSibling.style.display="none";
      }
    });
    document.querySelectorAll("input[type=file]").forEach(function(inp){
      if(inp.id==="shMediaIn"||inp.dataset.avHook)return;
      inp.dataset.avHook="1";
      inp.addEventListener("change",function(){
        if(!inp.files||!inp.files[0])return;
        var rd=new FileReader();
        rd.onload=function(ev){
          var img=new Image();
          img.onload=function(){
            var cv=document.createElement("canvas");cv.width=180;cv.height=180;
            cv.getContext("2d").drawImage(img,0,0,180,180);
            var b64=cv.toDataURL("image/jpeg",0.82);
            fetch("/api/social/avatar",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({av:b64})}).then(function(){shNotify("✓ تم تحديث صورتك الشخصية في الدردشة");});
          };
          img.src=ev.target.result;
        };
        rd.readAsDataURL(inp.files[0]);
      });
    });
  }

  window.openShFriendsModal=function(pin,list){
    var h="<div style='padding:14px'><div style='display:flex;align-items:center;gap:8px;margin-bottom:14px'><button type=button id=shFrBack style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><b style='color:#ffd700;font-size:17px'>👥 الأصدقاء ("+list.length+")</b></div><div id=shFrBox></div></div>";
    md(h);document.getElementById("shFrBack").onclick=function(){document.getElementById("shM").style.display="none";};
    var bx=document.getElementById("shFrBox");
    if(!list.length){bx.innerHTML="<div style='text-align:center;color:#cbd5e1;padding:24px'>لا يوجد أصدقاء معتمدون بعد</div>";return;}
    list.forEach(function(u){var r=document.createElement("div");r.style.cssText="display:flex;justify-content:space-between;align-items:center;background:rgba(255,255,255,.07);border:1px solid #ffd700;border-radius:14px;padding:10px;margin-bottom:8px";r.innerHTML="<div style='display:flex;align-items:center;gap:10px'>"+avHtml(u.avatar,42)+"<div><b>"+u.nickname+"</b><div style='font-size:11px;color:#ffd700'>المستوى "+u.level+"</div></div></div><button type=button style='background:#ffd700;color:#260f00;border:none;border-radius:9px;padding:6px 11px;font-weight:900'>✉️ مراسلة</button>";r.querySelector("button").onclick=function(){openChatRoom(u.pin,u.nickname);};bx.appendChild(r);});
  };
  window.openShMediaModal=function(list){
    var h="<div style='padding:14px'><div style='display:flex;align-items:center;gap:8px;margin-bottom:14px'><button type=button id=shMdBack style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><b style='color:#ffd700;font-size:17px'>🖼️ صور ومقاطع ("+list.length+")</b></div><div id=shMdBox style='display:grid;grid-template-columns:repeat(2,1fr);gap:8px'></div></div>";
    md(h);document.getElementById("shMdBack").onclick=function(){document.getElementById("shM").style.display="none";};
    var bx=document.getElementById("shMdBox");
    if(!list.length){bx.style.display="block";bx.innerHTML="<div style='text-align:center;color:#cbd5e1;padding:24px'>لا توجد صور أو مقاطع منشورة بعد</div>";return;}
    list.forEach(function(m){var el=document.createElement("div");el.style.cssText="border-radius:12px;overflow:hidden;border:1px solid #ffd700;cursor:pointer";el.innerHTML=m.type==="video"?"<video src='"+m.url+"#t=0.3' preload='metadata' muted style='width:100%;height:140px;object-fit:cover;display:block'></video>":"<img src='"+m.url+"' style='width:100%;height:140px;object-fit:cover;display:block'>";el.onclick=function(){openShViewer(m.url,m.type,false);};bx.appendChild(el);});
  };
  window.openShStories=function(pin){
    fetch("/api/social/stories"+(pin?"?pin="+encodeURIComponent(pin):"")).then(function(r){return r.json();}).then(function(d){
      var h="<div style='padding:14px'><div style='display:flex;align-items:center;gap:8px;margin-bottom:14px'><button type=button id=shStBack style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900'>→</button><b style='color:#ffd700;font-size:17px'>💬 الحالة (24 ساعة)</b></div><div style='display:flex;gap:7px;margin-bottom:14px'><input id=shStIn placeholder='اكتب حالتك الآن (تختفي بعد 24 ساعة)...' style='flex:1;padding:10px 12px;border-radius:12px;background:#120424;border:1.5px solid #ffd700;color:#fff;text-align:right'><button type=button id=shStAdd style='padding:10px 16px;border-radius:12px;border:none;background:#ffd700;color:#260f00;font-weight:900'>نشر</button></div><div id=shStList></div></div>";
      md(h);document.getElementById("shStBack").onclick=function(){document.getElementById("shM").style.display="none";};
      document.getElementById("shStAdd").onclick=function(){var v=(document.getElementById("shStIn").value||"").trim();if(!v)return;fetch("/api/social/stories",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({body:v})}).then(function(){shNotify("✓ تم نشر حالتك لمدة 24 ساعة");openShStories(pin);});};
      var bx=document.getElementById("shStList");
      if(!d.stories||!d.stories.length){bx.innerHTML="<div style='text-align:center;color:#cbd5e1;padding:24px'>لا توجد حالات نشطة حالياً — انشر أول حالة!</div>";return;}
      d.stories.forEach(function(st){var r=document.createElement("div");r.style.cssText="background:rgba(255,215,0,.1);border:1px solid #ffd700;border-radius:14px;padding:12px;margin-bottom:9px;text-align:right";r.innerHTML="<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:6px'><span style='font-size:11px;color:#ffd700'>"+st.time+"</span><div style='display:flex;align-items:center;gap:8px'><b>"+st.nickname+"</b>"+avHtml(st.avatar,30)+"</div></div><div style='font-size:14px;line-height:1.5'>"+st.body+"</div>";bx.appendChild(r);});
    });
  };
  function hookNashraScreen(){
    var pinVal="";
    document.querySelectorAll("div,span,b").forEach(function(el){
      if(el.children.length===0){
        var t=(el.textContent||"").trim();
        if(t==="رمز PIN"&&el.parentElement){
          var m=(el.parentElement.textContent||"").match(/\d+/);
          if(m)pinVal=m[0];
        }
      }
    });
    if(!pinVal)return;
    if(window._lastNashraPin!==pinVal){
      window._lastNashraPin=pinVal;
      fetch("/api/social/nashra/"+encodeURIComponent(pinVal)).then(function(r){return r.json();}).then(function(d){
        if(!d.ok)return;window._nashraData=d;
        if(d.shield_html){
          document.querySelectorAll("div").forEach(function(bx){
            var tx=bx.innerText||"";
            if((tx.indexOf("قمة ش")!==-1||tx.indexOf("عميد ش")!==-1||tx.indexOf("نخبة ش")!==-1)&&tx.indexOf("محفظة وَهَج")===-1&&bx.offsetHeight>130&&bx.offsetHeight<370&&!bx.dataset.shReplaced){
              bx.dataset.shReplaced="1";bx.style.background="transparent";bx.innerHTML=d.shield_html;
            }
          });
        }
        if(d.is_me){
          document.querySelectorAll("div,button,a").forEach(function(bt){
            var t2=(bt.innerText||"").trim();
            if(bt.offsetHeight>=36&&bt.offsetHeight<=85&&(t2.indexOf("أضف كصديق")!==-1||t2.indexOf("إرسال رسالة")!==-1)){bt.style.display="none";}
          });
        }
        document.querySelectorAll("div,span,b").forEach(function(el){
          if(el.children.length===0){
            var tx=(el.textContent||"").trim();
            if(tx==="بدون صورة"&&d.avatar){el.innerHTML="<img src='"+d.avatar+"' style='width:100%;height:100%;object-fit:cover;border-radius:14px'>";}
            if(tx.indexOf("الأصدقاء (")===0)el.textContent="الأصدقاء ("+d.friends.length+")";
            if(tx.indexOf("صور ومقاطع (")===0)el.textContent="صور ومقاطع ("+d.media.length+")";
            if(tx.indexOf("أضف كصديق")===0){
              if(d.fr_status==="accepted")el.textContent="✓ صديق معتمد";
              else if(d.fr_status==="pending")el.textContent="⏳ بانتظار القبول";
            }
          }
        });
      });
    }
    document.querySelectorAll("div,button,a").forEach(function(r){
      if(r.dataset.nhk)return;
      var tx=(r.innerText||"").trim();
      if(r.offsetHeight>=36&&r.offsetHeight<=85){
        if(tx.indexOf("أضف كصديق")!==-1||tx.indexOf("بانتظار القبول")!==-1){
          r.dataset.nhk="1";r.style.cursor="pointer";
          r.onclick=function(e){e.stopPropagation();accShFr(pinVal);r.innerText="⏳ بانتظار القبول";};
        }else if(tx.indexOf("إرسال رسالة")!==-1){
          r.dataset.nhk="1";r.style.cursor="pointer";
          r.onclick=function(e){e.stopPropagation();var nk=(window._nashraData&&window._nashraData.nickname)||("PIN "+pinVal);openChatRoom(pinVal,nk);};
        }else if(tx.indexOf("الأصدقاء (")!==-1){
          r.dataset.nhk="1";r.style.cursor="pointer";
          r.onclick=function(e){e.stopPropagation();openShFriendsModal(pinVal,(window._nashraData&&window._nashraData.friends)||[]);};
        }else if(tx.indexOf("صور ومقاطع (")!==-1){
          r.dataset.nhk="1";r.style.cursor="pointer";
          r.onclick=function(e){e.stopPropagation();openShMediaModal((window._nashraData&&window._nashraData.media)||[]);};
        }else if(tx.indexOf("الحالة (24 ساعة)")!==-1){
          r.dataset.nhk="1";r.style.cursor="pointer";
          r.onclick=function(e){e.stopPropagation();openShStories(pinVal);};
        }else if(tx==="القروبات"||tx.indexOf("القروبات")===0){
          r.dataset.nhk="1";r.style.cursor="pointer";
          r.onclick=function(e){e.stopPropagation();openChats();setTimeout(function(){setShTab("ch");},150);};
        }
      }
    });
  }
  function syncMainProfileShield(){
    if(window._mainShRunning||window._mainShDone)return;
    window._mainShRunning=true;
    fetch("/api/social/threads").then(function(r){return r.json();}).then(function(t){
      if(!t.ok||!t.me||!t.me.pin){window._mainShRunning=false;return;}
      var myPin=String(t.me.pin);
      fetch("/api/social/nashra/"+encodeURIComponent(myPin)).then(function(r){return r.json();}).then(function(d){
        window._mainShRunning=false;
        if(!d.ok||!d.shield_html)return;
        document.querySelectorAll("div").forEach(function(bx){
          var tx=bx.innerText||"";
          if((tx.indexOf("بلغت القمة")!==-1||tx.indexOf("المستوى 10 • قمة")!==-1)&&tx.indexOf("محفظة وَهَج")===-1&&bx.offsetHeight>130&&bx.offsetHeight<430&&!bx.dataset.mainSh){
            bx.dataset.mainSh="1";window._mainShDone=myPin;bx.innerHTML=d.shield_html;
          }
        });
        document.querySelectorAll("img").forEach(function(im){
          if(im.complete&&im.naturalWidth===0){
            if(d.avatar){im.src=d.avatar;}else{im.style.display="none";}
          }
        });
      });
    }).catch(function(){window._mainShRunning=false;});
  }
  setTimeout(syncMainProfileShield,700);setInterval(syncMainProfileShield,1500);
  setInterval(hookNashraScreen,900);

  setTimeout(syncShBadges,900);setInterval(syncShBadges,4000);setInterval(cleanProfileUi,1000);
  setInterval(function(){
    var wr=null;document.querySelectorAll("div,button,a").forEach(function(r){var tx=r.innerText||"";if(tx.indexOf("محفظة وَهَج ش")!==-1&&tx.indexOf("ذكرياتي")===-1&&r.offsetHeight>38&&r.offsetHeight<95)wr=r;});
    if(wr&&wr.parentNode&&!document.getElementById("pmRow")){var pr=document.createElement("div");pr.id="pmRow";pr.style.cssText="display:flex;align-items:center;justify-content:space-between;padding:13px 14px;border-bottom:1px solid rgba(255,215,0,.16);cursor:pointer";pr.onclick=openChats;pr.innerHTML="<span style='color:#cbd5e1;font-size:18px;font-weight:900'>‹</span><div style='display:flex;align-items:center;gap:12px'><b style='color:#fff;font-size:15px'>المحادثات</b>"+avHtml("",36)+"</div>";wr.parentNode.insertBefore(pr,wr);}

    document.querySelectorAll("div,button,a").forEach(function(r){if(r.dataset.hk)return;var tx=(r.innerText||"").trim();if(r.offsetHeight>=38&&r.offsetHeight<=95){if(tx==="إرسال رسالة"){r.dataset.hk="1";r.onclick=function(e){e.stopPropagation();openChats();};}else if(tx.indexOf("التنبيهات وآخر الزوار")!==-1){r.dataset.hk="1";r.addEventListener("click",openShNotifs);}else if(tx.indexOf("إضافة صديق والأصدقاء")!==-1||tx.indexOf("بحث عن أصدقاء")!==-1){r.dataset.hk="1";r.addEventListener("click",function(){openFindUser(tx);});}else if(tx.indexOf("إعدادات الخصوصية")!==-1){r.dataset.hk="1";r.addEventListener("click",openShPrivacy);}}});
  },800);
  var sp=new URLSearchParams(location.search);if(sp.get("chat")){setTimeout(function(){openChatRoom(sp.get("chat"),sp.get("nk")||"عضو");history.replaceState(null,"","/dashboard");},400);}
})();
