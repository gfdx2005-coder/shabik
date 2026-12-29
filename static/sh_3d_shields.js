(function(){
  if(window.__SH_LOCAL_3D) return;
  window.__SH_LOCAL_3D = true;

  function render3DShield(canvas, tier){
    var ctx = canvas.getContext("2d");
    var W = canvas.width = 480;
    var H = canvas.height = 480;
    var cx = W / 2, cy = H / 2 + 24;
    var R = 168;

    var themes = {
      1: { rim1:"#f59e0b", rim2:"#78350f", core1:"#2e1608", core2:"#120803", gems:0, ruby:false },
      2: { rim1:"#f8fafc", rim2:"#64748b", core1:"#1e293b", core2:"#090d16", gems:0, ruby:false },
      3: { rim1:"#fde047", rim2:"#b45309", core1:"#1e3a8a", core2:"#09122b", gems:1, ruby:false },
      4: { rim1:"#ffd700", rim2:"#92400e", core1:"#1d4ed8", core2:"#0a1433", gems:2, ruby:false },
      5: { rim1:"#ffd700", rim2:"#b45309", core1:"#4c1d95", core2:"#160730", gems:3, ruby:false },
      6: { rim1:"#fbbf24", rim2:"#9a3412", core1:"#701a75", core2:"#1f0524", gems:4, ruby:false },
      7: { rim1:"#ffd700", rim2:"#991b1b", core1:"#7f1d1d", core2:"#240508", gems:4, ruby:true },
      8: { rim1:"#ffd700", rim2:"#b91c1c", core1:"#991b1b", core2:"#2b0408", gems:5, ruby:true }
    };
    var cfg = themes[tier] || themes[8];

    function drawGem(x, y, size, isRuby, t){
      ctx.save();
      ctx.translate(x, y);
      var pulse = 1 + Math.sin(t * 3.5 + x) * 0.08;
      ctx.scale(pulse, pulse);
      ctx.shadowColor = isRuby ? "#ef4444" : "#38bdf8";
      ctx.shadowBlur = 16;
      var g = ctx.createLinearGradient(-size, -size, size, size);
      if(isRuby){
        g.addColorStop(0, "#fecaca");
        g.addColorStop(0.4, "#ef4444");
        g.addColorStop(1, "#7f1d1d");
      } else {
        g.addColorStop(0, "#ffffff");
        g.addColorStop(0.45, "#7dd3fc");
        g.addColorStop(1, "#0284c7");
      }
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(0, -size * 1.25);
      ctx.lineTo(size, 0);
      ctx.lineTo(0, size * 1.25);
      ctx.lineTo(-size, 0);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = "#fff8dc";
      ctx.lineWidth = 2;
      ctx.stroke();

      // وجه داخلي لامع لإعطاء عمق الكريستال 3D
      ctx.fillStyle = "rgba(255,255,255,0.45)";
      ctx.beginPath();
      ctx.moveTo(0, -size * 0.65);
      ctx.lineTo(size * 0.48, 0);
      ctx.lineTo(0, size * 0.65);
      ctx.lineTo(-size * 0.48, 0);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }

    function drawFixedCrown(t){
      ctx.save();
      ctx.translate(cx, cy - R - 18);
      ctx.shadowColor = "rgba(0,0,0,0.75)";
      ctx.shadowBlur = 14;
      ctx.shadowOffsetY = 6;

      var cg = ctx.createLinearGradient(-75, -55, 75, 20);
      cg.addColorStop(0, "#fef08a");
      cg.addColorStop(0.5, "#ffd700");
      cg.addColorStop(1, "#b45309");
      ctx.fillStyle = cg;

      // جسم التاج الملكي الخماسي
      ctx.beginPath();
      ctx.moveTo(-64, 14);
      ctx.lineTo(-76, -26);
      ctx.lineTo(-38, -6);
      ctx.lineTo(-22, -40);
      ctx.lineTo(0, -14);
      ctx.lineTo(22, -40);
      ctx.lineTo(38, -6);
      ctx.lineTo(76, -26);
      ctx.lineTo(64, 14);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = "#fffbeb";
      ctx.lineWidth = 2.5;
      ctx.stroke();

      // قمة التاج والياقوتة الملكية
      ctx.beginPath();
      ctx.moveTo(-16, -12);
      ctx.lineTo(0, -54);
      ctx.lineTo(16, -12);
      ctx.closePath();
      ctx.fill();

      // شريط التاج السفلي
      ctx.fillStyle = "#7f1d1d";
      ctx.fillRect(-62, 6, 124, 12);
      ctx.strokeStyle = "#ffd700";
      ctx.lineWidth = 2;
      ctx.strokeRect(-62, 6, 124, 12);

      // جواهر التاج الثابت
      drawGem(0, -24, 11, tier >= 7, t);
      drawGem(-44, -14, 7, false, t);
      drawGem(44, -14, 7, false, t);
      ctx.restore();
    }

    var start = performance.now();
    function frame(now){
      var t = (now - start) * 0.001;
      ctx.clearRect(0, 0, W, H);

      // زاوية الدوران 3D الأفقية الناعمة للدرع تحت التاج الثابت
      var yaw = Math.sin(t * 1.15) * 0.42;
      var scaleX = Math.cos(yaw);
      var depthOffset = Math.sin(yaw) * 18;

      // 1. هالة ضوئية خلفية ناعمة
      var halo = ctx.createRadialGradient(cx, cy, R * 0.3, cx, cy, R * 1.25);
      halo.addColorStop(0, tier >= 7 ? "rgba(239,68,68,0.28)" : "rgba(255,215,0,0.22)");
      halo.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = halo;
      ctx.beginPath();
      ctx.arc(cx, cy, R * 1.25, 0, Math.PI * 2);
      ctx.fill();

      // 2. رسم الدرع الدائري بعمق 3D (سُمك معدني + وجه الدرع + الرصائع + حرف ش + الماسات)
      ctx.save();
      ctx.translate(cx, cy);
      ctx.scale(scaleX, 1);

      // سُمك المعدن الجانبي ثلاثي الأبعاد (3D Extrusion)
      ctx.fillStyle = cfg.rim2;
      ctx.beginPath();
      ctx.arc(-depthOffset, 0, R + 12, 0, Math.PI * 2);
      ctx.fill();

      // الإطار المعدني الذهبي البارز
      var rimGrad = ctx.createLinearGradient(-R, -R, R, R);
      rimGrad.addColorStop(0, "#fffbeb");
      rimGrad.addColorStop(0.3, cfg.rim1);
      rimGrad.addColorStop(0.7, cfg.rim2);
      rimGrad.addColorStop(1, cfg.rim1);
      ctx.fillStyle = rimGrad;
      ctx.beginPath();
      ctx.arc(0, 0, R + 10, 0, Math.PI * 2);
      ctx.fill();

      // 12 رصيعة ذهبية ثلاثية الأبعاد على محيط الإطار
      for(var i = 0; i < 12; i++){
        var a = (i / 12) * Math.PI * 2 + t * 0.25;
        var rx = Math.cos(a) * (R - 5);
        var ry = Math.sin(a) * (R - 5);
        var sg = ctx.createRadialGradient(rx - 3, ry - 3, 2, rx, ry, 11);
        sg.addColorStop(0, "#ffffff");
        sg.addColorStop(0.5, "#ffd700");
        sg.addColorStop(1, "#78350f");
        ctx.fillStyle = sg;
        ctx.beginPath();
        ctx.arc(rx, ry, 10, 0, Math.PI * 2);
        ctx.fill();
      }

      // قلب الدرع الداخلي
      var coreGrad = ctx.createRadialGradient(0, -20, 15, 0, 0, R - 20);
      coreGrad.addColorStop(0, cfg.core1);
      coreGrad.addColorStop(1, cfg.core2);
      ctx.fillStyle = coreGrad;
      ctx.beginPath();
      ctx.arc(0, 0, R - 20, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#ffd700";
      ctx.lineWidth = 3;
      ctx.stroke();

      // حرف "ش" الذهبي ثلاثي الأبعاد البارز
      ctx.save();
      ctx.shadowColor = "rgba(0,0,0,0.85)";
      ctx.shadowBlur = 14;
      ctx.shadowOffsetY = 7;
      var tg = ctx.createLinearGradient(-60, -40, 60, 95);
      tg.addColorStop(0, "#fef9c3");
      tg.addColorStop(0.45, "#ffd700");
      tg.addColorStop(1, "#b45309");
      ctx.fillStyle = tg;
      ctx.font = "900 155px Tahoma, Arial, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText("ش", 0, 26);
      ctx.restore();

      // الياقوتة الحمراء والماسات البارزة داخل الدرع
      if(cfg.ruby){
        drawGem(0, -82, 18, true, t);
      }
      var gc = cfg.gems;
      for(var g = 0; g < gc; g++){
        var sp = gc === 1 ? 0 : ((g / (gc - 1)) - 0.5) * 116;
        var gy = cfg.ruby ? (-54 + Math.abs(sp) * 0.25) : (-74 + Math.abs(sp) * 0.25);
        drawGem(sp, gy, 12, false, t);
      }

      ctx.restore();

      // 3. رسم التاج الملكي الثابت في الأعلى فوق الدرع
      drawFixedCrown(t);

      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  function initAll3D(){
    var txt = document.body.innerText || "";
    var is111 = /PIN:\s*111/.test(txt);
    var is10 = /PIN:\s*10/.test(txt);
    var tier = 1;
    if(is111 || /قمة ش|المستوى\s*200/.test(txt)) tier = 8;
    else if(is10 || /عميد ش|المستوى\s*1[4-9]\d/.test(txt)) tier = 7;
    else if(/زعيم ش|المستوى\s*(9\d|1[0-3]\d)/.test(txt)) tier = 6;
    else if(/نخبة ش|المستوى\s*(5[5-9]|[6-8]\d)/.test(txt)) tier = 5;
    else if(/متألق ش|المستوى\s*(3\d|4\d|5[0-4])/.test(txt)) tier = 4;
    else if(/نجم ش|المستوى\s*(1[5-9]|2\d)/.test(txt)) tier = 3;
    else if(/فضي ش|المستوى\s*([7-9]|1[0-4])/.test(txt)) tier = 2;

    if(is111){
      document.querySelectorAll("*").forEach(function(el){
        if(el.children.length === 0 && /عميد ش\s*•\s*المستوى\s*150/.test(el.textContent)){
          el.textContent = "👑 قمة ش • المستوى 200 👑";
          el.style.color = "#ffd700";
          el.style.borderColor = "#ef4444";
          el.style.background = "linear-gradient(180deg,#450a0a,#1f070c)";
        }
        if(el.children.length === 0 && el.textContent.indexOf("متبقي 1,000,000") !== -1){
          el.textContent = "الحد الأقصى 👑 • أعلى رتبة ملكية في شابك 💎 | 🏆 الترتيب #1";
        }
      });
    }

    document.querySelectorAll("div, span").forEach(function(el){
      if(el.children.length === 0 && /(بداية ش|فضي ش|نجم ش|متألق ش|نخبة ش|زعيم ش|عميد ش|قمة ش)\s*•\s*المستوى/.test(el.textContent)){
        var card = el.parentElement;
        if(card && !card.querySelector(".sh-local-3d-canvas")){
          var cv = document.createElement("canvas");
          cv.className = "sh-local-3d-canvas";
          cv.style.width = "235px";
          cv.style.height = "235px";
          cv.style.display = "block";
          cv.style.margin = "0 auto 4px";
          card.insertBefore(cv, el);
          render3DShield(cv, tier);
        }
      }
    });
  }

  setTimeout(initAll3D, 100);
  setTimeout(initAll3D, 600);
  setInterval(initAll3D, 1500);
})();
