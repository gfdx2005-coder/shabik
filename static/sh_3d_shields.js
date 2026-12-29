(function(){
  if(window.__SH_3D_INIT) return;
  window.__SH_3D_INIT = true;

  function loadThree(cb){
    if(window.THREE) return cb();
    var sc = document.createElement("script");
    sc.src = "https://cloudflare.com";
    sc.onload = cb;
    document.head.appendChild(sc);
  }

  function makeShinTexture(){
    var c = document.createElement("canvas");
    c.width = 512; c.height = 512;
    var ctx = c.getContext("2d");
    ctx.clearRect(0, 0, 512, 512);
    var g = ctx.createLinearGradient(120, 100, 390, 420);
    g.addColorStop(0, "#fff3b0");
    g.addColorStop(0.35, "#ffd700");
    g.addColorStop(0.7, "#d97706");
    g.addColorStop(1, "#fef08a");
    ctx.fillStyle = g;
    ctx.shadowColor = "rgba(0,0,0,0.75)";
    ctx.shadowBlur = 18;
    ctx.shadowOffsetY = 8;
    ctx.font = "900 265px Tahoma, Arial, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("ش", 256, 285);
    var tex = new THREE.CanvasTexture(c);
    tex.needsUpdate = true;
    return tex;
  }

  function build3DShield(container, tier){
    if(!container || container.getAttribute("data-3d-ready") === "1") return;
    container.setAttribute("data-3d-ready", "1");
    container.innerHTML = "";
    container.style.width = "240px";
    container.style.height = "240px";
    container.style.margin = "0 auto";
    container.style.position = "relative";

    var scene = new THREE.Scene();
    var camera = new THREE.PerspectiveCamera(36, 1, 0.1, 100);
    camera.position.set(0, 0.15, 6.2);

    var renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    renderer.setSize(240, 240);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.25;
    container.appendChild(renderer.domElement);

    // إضاءة استوديو معدنية واقعية
    scene.add(new THREE.AmbientLight(0xffffff, 0.75));
    var keyLight = new THREE.DirectionalLight(0xfff5d6, 2.2);
    keyLight.position.set(4, 6, 7);
    scene.add(keyLight);
    var rimLight = new THREE.DirectionalLight(0x38bdf8, 1.1);
    rimLight.position.set(-5, -3, 5);
    scene.add(rimLight);
    var rubyLight = new THREE.PointLight(tier >= 7 ? 0xef4444 : 0xffd700, 1.6, 12);
    rubyLight.position.set(0, 1.2, 3.2);
    scene.add(rubyLight);

    var palettes = {
      1: { rim: 0xb45309, inner: 0x29150b, core: 0x1c0f08, gems: 0, ruby: false },
      2: { rim: 0xe2e8f0, inner: 0x1e293b, core: 0x0f172a, gems: 0, ruby: false },
      3: { rim: 0xfbbf24, inner: 0x1e3a8a, core: 0x0f172a, gems: 1, ruby: false },
      4: { rim: 0xffd700, inner: 0x1d4ed8, core: 0x0f172a, gems: 2, ruby: false },
      5: { rim: 0xffd700, inner: 0x3b0764, core: 0x140826, gems: 3, ruby: false },
      6: { rim: 0xf59e0b, inner: 0x4c0519, core: 0x190814, gems: 4, ruby: false },
      7: { rim: 0xffd700, inner: 0x7f1d1d, core: 0x1f070c, gems: 4, ruby: true },
      8: { rim: 0xffd700, inner: 0x991b1b, core: 0x24050a, gems: 5, ruby: true }
    };
    var cfg = palettes[tier] || palettes[8];

    var metalMat = new THREE.MeshStandardMaterial({
      color: cfg.rim, metalness: 0.88, roughness: 0.22
    });
    var darkGoldMat = new THREE.MeshStandardMaterial({
      color: 0xb45309, metalness: 0.85, roughness: 0.3
    });
    var coreMat = new THREE.MeshStandardMaterial({
      color: cfg.core, metalness: 0.45, roughness: 0.45
    });

    // مجموعة الدرع الدوّار (تحت التاج الثابت)
    var spinGroup = new THREE.Group();
    spinGroup.position.y = -0.22;
    scene.add(spinGroup);

    // 1. الحلقة المعدنية الخارجية البارزة
    var outerTorus = new THREE.Mesh(new THREE.TorusGeometry(1.48, 0.14, 24, 64), metalMat);
    spinGroup.add(outerTorus);

    var innerBezel = new THREE.Mesh(new THREE.TorusGeometry(1.12, 0.07, 18, 64), darkGoldMat);
    innerBezel.position.z = 0.06;
    spinGroup.add(innerBezel);

    // 2. القرص الداخلي العميق
    var discMesh = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.15, 0.16, 48), coreMat);
    discMesh.rotation.x = Math.PI / 2;
    spinGroup.add(discMesh);

    // 3. 12 رصيعة ذهبية محيطة بالإطار
    for(var i = 0; i < 12; i++){
      var ang = (i / 12) * Math.PI * 2;
      var stud = new THREE.Mesh(new THREE.OctahedronGeometry(0.11, 1), metalMat);
      stud.position.set(Math.cos(ang) * 1.3, Math.sin(ang) * 1.3, 0.1);
      spinGroup.add(stud);
    }

    // 4. حرف "ش" الذهبي البارز في المنتصف (وجه أمامي وخلفي)
    var shinTex = makeShinTexture();
    var shinMat = new THREE.MeshBasicMaterial({ map: shinTex, transparent: true });
    var shinFront = new THREE.Mesh(new THREE.PlaneGeometry(1.55, 1.55), shinMat);
    shinFront.position.set(0, -0.1, 0.12);
    spinGroup.add(shinFront);
    var shinBack = new THREE.Mesh(new THREE.PlaneGeometry(1.55, 1.55), shinMat);
    shinBack.position.set(0, -0.1, -0.12);
    shinBack.rotation.y = Math.PI;
    spinGroup.add(shinBack);

    // 5. الماسات الكريستالية البارزة والياقوتة الحمراء
    var diaMat = new THREE.MeshPhysicalMaterial({
      color: 0xe0f2fe, emissive: 0x0284c7, emissiveIntensity: 0.25,
      metalness: 0.1, roughness: 0.05, clearcoat: 1.0
    });
    var rubyMat = new THREE.MeshPhysicalMaterial({
      color: 0xef4444, emissive: 0x991b1b, emissiveIntensity: 0.4,
      metalness: 0.15, roughness: 0.08, clearcoat: 1.0
    });

    var gemNodes = [];
    if(cfg.ruby){
      var ruby = new THREE.Mesh(new THREE.OctahedronGeometry(0.21, 0), rubyMat);
      ruby.position.set(0, 0.68, 0.18);
      spinGroup.add(ruby);
      gemNodes.push(ruby);
    }
    var gCount = cfg.gems;
    for(var g = 0; g < gCount; g++){
      var spread = gCount === 1 ? 0 : ((g / (gCount - 1)) - 0.5) * 1.15;
      var gy = cfg.ruby ? (0.44 - Math.abs(spread) * 0.22) : (0.62 - Math.abs(spread) * 0.22);
      var gem = new THREE.Mesh(new THREE.OctahedronGeometry(0.135, 0), diaMat);
      gem.position.set(spread, gy, 0.19);
      spinGroup.add(gem);
      gemNodes.push(gem);
    }

    // 6. التاج الملكي الثابت في الأعلى (لا يدور)
    var crownGroup = new THREE.Group();
    crownGroup.position.set(0, 1.44, 0.08);
    scene.add(crownGroup);

    var crownBase = new THREE.Mesh(new THREE.CylinderGeometry(0.56, 0.48, 0.22, 24), metalMat);
    crownGroup.add(crownBase);

    var spikes = [-0.42, -0.21, 0, 0.21, 0.42];
    spikes.forEach(function(sx, idx){
      var h = idx === 2 ? 0.48 : (idx === 1 || idx === 3 ? 0.36 : 0.28);
      var cone = new THREE.Mesh(new THREE.ConeGeometry(0.11, h, 12), metalMat);
      cone.position.set(sx, 0.11 + h / 2, 0);
      crownGroup.add(cone);
      var orb = new THREE.Mesh(new THREE.SphereGeometry(0.055, 12, 12), idx === 2 && tier >= 7 ? rubyMat : diaMat);
      orb.position.set(sx, 0.13 + h, 0.02);
      crownGroup.add(orb);
    });

    // تحريك ناعم: الدرع يدور حول محوره بعمق 3D والتاج ثابت بشموخ
    var clock = new THREE.Clock();
    function animate(){
      requestAnimationFrame(animate);
      var t = clock.getElapsedTime();
      spinGroup.rotation.y = Math.sin(t * 0.85) * 0.52;
      spinGroup.rotation.x = Math.cos(t * 0.65) * 0.08;
      gemNodes.forEach(function(gn, idx){
        gn.rotation.y = t * 1.8 + idx;
      });
      renderer.render(scene, camera);
    }
    animate();
  }

  function scanAndMount3D(){
    var txt = document.body.innerText || "";
    var tier = 1;
    if(/قمة ش|المستوى\\s*200|PIN:\s*111/.test(txt)) tier = 8;
    else if(/عميد ش|المستوى\\s*1[4-9]\\d|PIN:\s*10/.test(txt)) tier = 7;
    else if(/زعيم ش|المستوى\s*(9\d|1[0-3]\d)/.test(txt)) tier = 6;
    else if(/نخبة ش|المستوى\s*(5[5-9]|[6-8]\d)/.test(txt)) tier = 5;
    else if(/متألق ش|المستوى\s*(3\d|4\d|5[0-4])/.test(txt)) tier = 4;
    else if(/نجم ش|المستوى\s*(1[5-9]|2\d)/.test(txt)) tier = 3;
    else if(/فضي ش|المستوى\s*([7-9]|1[0-4])/.test(txt)) tier = 2;

    // البحث عن موضع الدرع فوق اللافتة الملكية في البروفايل وصفحة الزيارة
    document.querySelectorAll(".rank-banner, div, span").forEach(function(el){
      if(el.children.length === 0 && /(بداية ش|فضي ش|نجم ش|متألق ش|نخبة ش|زعيم ش|عميد ش|قمة ش)\\s*•\\s*المستوى/.test(el.textContent)){
        var card = el.parentElement;
        if(card && !card.querySelector(".sh-3d-shield-slot")){
          var slot = document.createElement("div");
          slot.className = "sh-3d-shield-slot";
          card.insertBefore(slot, el);
          build3DShield(slot, tier);
        }
      }
    });
  }

  loadThree(function(){
    setTimeout(scanAndMount3D, 150);
    setTimeout(scanAndMount3D, 800);
  });
})();
