/* ==========================================================================
   Illuscence Labs — objects.js
   Procedural imagery: tiny WebGL raymarcher for the floating lab objects and
   a soft particle field for hero / dark sections. No dependencies, no images.
   ========================================================================== */

(function () {
  "use strict";

  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ------------------------------------------------------------------------
     WebGL objects
     ------------------------------------------------------------------------ */

  var VERT = [
    "attribute vec2 a_pos;",
    "void main(){ gl_Position = vec4(a_pos, 0.0, 1.0); }"
  ].join("\n");

  var FRAG = [
    "precision highp float;",
    "uniform vec2 u_res;",
    "uniform float u_time;",
    "uniform vec2 u_rot;",
    "uniform vec3 u_accent;",
    "",
    "mat2 rot(float a){ float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }",
    "float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }",
    "float sdSphere(vec3 p, float r){ return length(p) - r; }",
    "float sdTorusXZ(vec3 p, vec2 t){ vec2 q = vec2(length(p.xz) - t.x, p.y); return length(q) - t.y; }",
    "float sdTorusXY(vec3 p, vec2 t){ vec2 q = vec2(length(p.xy) - t.x, p.z); return length(q) - t.y; }",
    "float sdCapsule(vec3 p, vec3 a, vec3 b, float r){ vec3 pa = p - a, ba = b - a; float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0); return length(pa - ba * h) - r; }",
    "float smin(float a, float b, float k){ float h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0); return mix(b, a, h) - k * h * (1.0 - h); }",
    "",
    "#if SCENE == 0",
    "/* knot: twisted obsidian torus with an emissive seam */",
    "float map(vec3 p){",
    "  p.xz *= rot(u_time * 0.22 + 0.4 + u_rot.x * 0.9);",
    "  p.yz *= rot(0.52 + 0.1 * sin(u_time * 0.25) + u_rot.y * 0.55);",
    "  p.xy *= rot(0.26 + 0.08 * sin(u_time * 0.2));",
    "  float a = atan(p.z, p.x);",
    "  float R = 1.02 + 0.08 * sin(a * 3.0 + u_time * 0.5);",
    "  float tube = 0.33 + 0.075 * sin(a * 5.0 - u_time * 0.7);",
    "  float d = sdTorusXZ(p, vec2(R, tube));",
    "  vec3 q = p;",
    "  q.xz *= rot(u_time * 0.42);",
    "  float bead = sdSphere(q - vec3(0.62, 1.0, 0.58), 0.135);",
    "  float bead2 = sdSphere(q * vec3(1.0, 1.0, -1.0) - vec3(1.28, 0.2, 0.3), 0.085);",
    "  return min(d, min(bead, bead2));",
    "}",
    "float emis(vec3 p){",
    "  p.xz *= rot(u_time * 0.22 + 0.4 + u_rot.x * 0.9);",
    "  p.yz *= rot(0.52 + 0.1 * sin(u_time * 0.25) + u_rot.y * 0.55);",
    "  p.xy *= rot(0.26 + 0.08 * sin(u_time * 0.2));",
    "  float a = atan(p.z, p.x);",
    "  float R = 1.02 + 0.08 * sin(a * 3.0 + u_time * 0.5);",
    "  float groove = abs(fract(a * 0.7958 + 0.5) - 0.5);",
    "  float seam = max(abs(length(p.xz) - R) - 0.018, abs(p.y - 0.0) - 0.42);",
    "  return max(abs(p.y) - 0.02, abs(length(p.xz) - R) - 0.37) + groove * 0.55;",
    "}",
    "#elif SCENE == 1",
    "/* gate: standing ring with a glowing vertical seam */",
    "float map(vec3 p){",
    "  p.xz *= rot(0.42 + u_time * 0.16 + u_rot.x * 0.85);",
    "  p.yz *= rot(0.1 * sin(u_time * 0.3) + u_rot.y * 0.3);",
    "  float ring = sdTorusXY(p, vec2(1.12, 0.235));",
    "  float base1 = sdSphere(p - vec3(0.0, -1.3, 0.0), 0.16);",
    "  float pin = sdCapsule(p, vec3(0.0, -1.18, 0.0), vec3(0.0, 1.22, 0.0), 0.035);",
    "  p.xy *= rot(-0.35);",
    "  float halo = sdTorusXY(p, vec2(1.52, 0.028));",
    "  return min(min(ring, pin), min(halo, base1));",
    "}",
    "float emis(vec3 p){",
    "  p.xz *= rot(0.42 + u_time * 0.16 + u_rot.x * 0.85);",
    "  p.yz *= rot(0.1 * sin(u_time * 0.3) + u_rot.y * 0.3);",
    "  return sdTorusXY(p, vec2(1.12, 0.085));",
    "}",
    "#elif SCENE == 2",
    "/* bell: honey-glass bell with a hovering halo */",
    "float map(vec3 p){",
    "  p.xz *= rot(0.35 + u_time * 0.2 + u_rot.x * 0.8);",
    "  p.yz *= rot(0.08 * sin(u_time * 0.3) + u_rot.y * 0.3);",
    "  float body = sdSphere(p - vec3(0.0, -0.12, 0.0), 0.56);",
    "  float crown = sdCapsule(p, vec3(0.0, 0.36, 0.0), vec3(0.0, 1.08, 0.0), 0.15);",
    "  float loopTop = sdTorusXY(p - vec3(0.0, 1.28, 0.0), vec2(0.16, 0.05));",
    "  float clap = sdSphere(p - vec3(0.0, -0.82, 0.0), 0.17);",
    "  float d = smin(body, crown, 0.32);",
    "  d = smin(d, clap, 0.16);",
    "  d = min(d, loopTop);",
    "  p.xy *= rot(0.5);",
    "  float halo = sdTorusXY(p - vec3(0.0, 0.05, 0.0), vec2(1.5, 0.03));",
    "  return min(d, halo);",
    "}",
    "float emis(vec3 p){ return 1.0; }",
    "#elif SCENE == 3",
    "/* links: two interlocking glass links */",
    "float map(vec3 p){",
    "  p.xy *= rot(0.34 + 0.12 * sin(u_time * 0.3) + u_rot.y * 0.5);",
    "  p.xz *= rot(0.24 + u_time * 0.14 + u_rot.x * 0.7);",
    "  vec3 a = p + vec3(0.47, 0.0, 0.0);",
    "  vec3 b = p - vec3(0.47, 0.0, 0.0);",
    "  b.xz *= rot(1.05);",
    "  b.xy *= rot(0.28);",
    "  float l1 = sdTorusXY(a, vec2(0.62, 0.2));",
    "  float l2 = sdTorusXY(b, vec2(0.62, 0.2));",
    "  vec3 q = p;",
    "  q.xy *= rot(u_time * 0.3);",
    "  float bead = sdSphere(q - vec3(0.0, 1.38, 0.0), 0.11);",
    "  return min(min(l1, l2), bead);",
    "}",
    "float emis(vec3 p){ return 1.0; }",
    "#else",
    "/* lens: scanning lens with a coral core */",
    "float map(vec3 p){",
    "  p.xz *= rot(0.4 + u_time * 0.16 + u_rot.x * 0.8);",
    "  p.yz *= rot(0.36 + 0.1 * sin(u_time * 0.3) + u_rot.y * 0.5);",
    "  float outer = sdTorusXY(p, vec2(1.08, 0.24));",
    "  float pupil = sdSphere(p, 0.5);",
    "  float d = smin(outer, pupil, 0.18);",
    "  vec3 s = p;",
    "  s.xy *= rot(u_time * 0.55);",
    "  float sat = sdTorusXY(s, vec2(1.52, 0.026));",
    "  return min(d, sat);",
    "}",
    "float emis(vec3 p){",
    "  p.xz *= rot(0.4 + u_time * 0.16 + u_rot.x * 0.8);",
    "  p.yz *= rot(0.36 + 0.1 * sin(u_time * 0.3) + u_rot.y * 0.5);",
    "  return sdTorusXY(p, vec2(0.72, 0.04));",
    "}",
    "#endif",
    "",
    "vec3 calcNormal(vec3 p){",
    "  vec2 e = vec2(0.0016, 0.0);",
    "  return normalize(vec3(",
    "    map(p + e.xyy) - map(p - e.xyy),",
    "    map(p + e.yxy) - map(p - e.yxy),",
    "    map(p + e.yyx) - map(p - e.yyx)));",
    "}",
    "",
    "void main(){",
    "  vec2 uv = (gl_FragCoord.xy - 0.5 * u_res) / min(u_res.x, u_res.y);",
    "  vec3 ro = vec3(0.0, 0.16, 5.0);",
    "  vec3 rd = normalize(vec3(uv * 2.55, -2.9));",
    "  ro.xz *= rot(u_rot.x * 0.22);",
    "  ro.yz *= rot(-u_rot.y * 0.16);",
    "  vec3 ro0 = ro;",
    "  float t = 0.0;",
    "  float hit = 0.0;",
    "  float md = 1e5;",
    "  vec3 mp = vec3(0.0);",
    "  for (int i = 0; i < 96; i++) {",
    "    vec3 p = ro + rd * t;",
    "    float d = map(p);",
    "    if (d < md) { md = d; mp = p; }",
    "    if (d < 0.0013) { hit = 1.0; break; }",
    "    t += d * 0.92;",
    "    if (t > 14.0) break;",
    "  }",
    "  vec3 col = vec3(0.0);",
    "  float alpha = 0.0;",
    "  if (hit > 0.5) {",
    "    vec3 p = ro + rd * t;",
    "    vec3 n = calcNormal(p);",
    "    vec3 v = -rd;",
    "    vec3 l1 = normalize(vec3(0.55, 0.82, 0.62));",
    "    vec3 l2 = normalize(vec3(-0.72, 0.28, 0.42));",
    "    float dif = clamp(dot(n, l1), 0.0, 1.0);",
    "    float dif2 = clamp(dot(n, l2), 0.0, 1.0);",
    "    vec3 h = normalize(l1 + v);",
    "    float spec = pow(clamp(dot(n, h), 0.0, 1.0), 72.0);",
    "    float fre = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 2.3);",
    "    float ao = 0.0;",
    "    float w = 1.0;",
    "    for (int i = 1; i <= 3; i++) {",
    "      float hh = 0.035 * float(i) * float(i);",
    "      ao += w * (hh - map(p + n * hh));",
    "      w *= 0.55;",
    "    }",
    "    ao = clamp(1.0 - 2.4 * ao, 0.0, 1.0);",
    "    #if SCENE == 2",
    "      col = u_accent * (0.24 + 0.72 * dif) + u_accent * dif2 * 0.34 + vec3(1.0, 0.94, 0.82) * spec * 0.95 + u_accent * fre * 1.1;",
    "    #elif SCENE == 3 || SCENE == 4",
    "      col = u_accent * (0.3 + 0.62 * dif) + u_accent * dif2 * 0.3 + vec3(1.0) * spec * 0.85 + mix(u_accent, vec3(1.0), 0.5) * fre * 0.9;",
    "    #else",
    "      col = vec3(0.032, 0.046, 0.04) + u_accent * (0.05 + 0.08 * dif) + u_accent * fre * 1.25 + vec3(1.0) * spec * 0.65 + u_accent * dif2 * 0.1;",
    "    #endif",
    "    #if SCENE != 2",
    "      float em = smoothstep(0.075, 0.02, emis(p));",
    "      col = mix(col, u_accent * 1.85 + vec3(0.22), em);",
    "    #endif",
    "    col *= 0.5 + 0.5 * ao;",
    "    col = pow(col, vec3(0.92));",
    "    alpha = 1.0;",
    "  } else {",
    "    float glow = exp(-md * 3.6) * 0.3;",
    "    col = u_accent * glow;",
    "    alpha = glow;",
    "  }",
    "  gl_FragColor = vec4(col, clamp(alpha, 0.0, 1.0));",
    "}"
  ].join("\n");

  var SCENES = { knot: 0, gate: 1, canary: 2, links: 3, lens: 4 };

  function hexToRgb(hex) {
    var h = (hex || "#7cf2b0").replace("#", "");
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    return [parseInt(h.slice(0, 2), 16) / 255, parseInt(h.slice(2, 4), 16) / 255, parseInt(h.slice(4, 6), 16) / 255];
  }

  function compile(gl, type, src) {
    var sh = gl.createShader(type);
    gl.shaderSource(sh, src);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
      if (window.console) console.warn("object shader:", gl.getShaderInfoLog(sh));
      return null;
    }
    return sh;
  }

  function initObject(host) {
    var preset = host.getAttribute("data-obj") || "knot";
    var scene = SCENES[preset] == null ? 0 : SCENES[preset];
    var canvas = host.querySelector("canvas");
    if (!canvas) {
      canvas = document.createElement("canvas");
      host.insertBefore(canvas, host.firstChild);
    }
    var gl = null;
    try {
      gl = canvas.getContext("webgl", { alpha: true, antialias: true, premultipliedAlpha: false, powerPreference: "default" }) ||
           canvas.getContext("experimental-webgl", { alpha: true, antialias: true, premultipliedAlpha: false });
    } catch (err) { gl = null; }
    if (!gl) { host.classList.add("is-fallback"); return; }

    var vs = compile(gl, gl.VERTEX_SHADER, VERT);
    var fs = compile(gl, gl.FRAGMENT_SHADER, "#define SCENE " + scene + "\n" + FRAG);
    if (!vs || !fs) { host.classList.add("is-fallback"); return; }
    var prog = gl.createProgram();
    gl.attachShader(prog, vs);
    gl.attachShader(prog, fs);
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) {
      if (window.console) console.warn("object link:", gl.getProgramInfoLog(prog));
      host.classList.add("is-fallback");
      return;
    }
    gl.useProgram(prog);
    var buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    var loc = gl.getAttribLocation(prog, "a_pos");
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);

    var uRes = gl.getUniformLocation(prog, "u_res");
    var uTime = gl.getUniformLocation(prog, "u_time");
    var uRot = gl.getUniformLocation(prog, "u_rot");
    var uAccent = gl.getUniformLocation(prog, "u_accent");
    var rgb = hexToRgb(host.getAttribute("data-accent"));
    gl.uniform3f(uAccent, rgb[0], rgb[1], rgb[2]);
    gl.clearColor(0, 0, 0, 0);
    gl.disable(gl.DEPTH_TEST);

    var visible = true;
    var w = 0, h = 0;
    function resize() {
      var dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      var cw = host.clientWidth || 480;
      var ch = host.clientHeight || 480;
      var nw = Math.max(1, Math.round(cw * dpr));
      var nh = Math.max(1, Math.round(ch * dpr));
      if (nw !== w || nh !== h) {
        w = nw; h = nh;
        canvas.width = w; canvas.height = h;
        gl.viewport(0, 0, w, h);
      }
    }

    var rotX = 0, rotY = 0, tX = 0, tY = 0;
    var clock = scene === 2 ? 3.2 : scene === 4 ? 1.4 : 0.6;
    var last = 0;
    var raf = 0;

    function frame(now) {
      raf = 0;
      if (!last) last = now;
      var dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      if (!reduceMotion) clock += dt;
      rotX += (tX - rotX) * Math.min(1, dt * 3.2);
      rotY += (tY - rotY) * Math.min(1, dt * 3.2);
      resize();
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.uniform2f(uRes, w, h);
      gl.uniform1f(uTime, clock);
      gl.uniform2f(uRot, rotX, rotY);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      if (visible && !reduceMotion) raf = requestAnimationFrame(frame);
    }
    function request() {
      if (!raf) raf = requestAnimationFrame(frame);
    }

    host.addEventListener("pointermove", function (ev) {
      var r = host.getBoundingClientRect();
      if (!r.width || !r.height) return;
      tX = ((ev.clientX - r.left) / r.width - 0.5) * 2;
      tY = ((ev.clientY - r.top) / r.height - 0.5) * 2;
      if (reduceMotion) { rotX = tX; rotY = tY; request(); }
    });
    host.addEventListener("pointerleave", function () {
      tX = 0; tY = 0;
    });

    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          visible = en.isIntersecting;
          if (visible) request();
        });
      }, { rootMargin: "120px" });
      io.observe(host);
    }
    if ("ResizeObserver" in window) {
      new ResizeObserver(function () { resize(); request(); }).observe(host);
    } else {
      window.addEventListener("resize", request);
    }
    resize();
    request();
  }

  var hosts = Array.prototype.slice.call(document.querySelectorAll("[data-obj]"));
  hosts.forEach(initObject);

  /* ------------------------------------------------------------------------
     Ambient particle field (hero + dark sections)
     ------------------------------------------------------------------------ */

  function initParticles(canvas) {
    var ctx = canvas.getContext("2d");
    if (!ctx) return;
    var mode = canvas.getAttribute("data-particles") || "dust";
    var colors = mode === "stars"
      ? ["rgba(238,243,239,", "rgba(124,242,176,", "rgba(167,184,255,"]
      : ["rgba(12,18,16,", "rgba(10,122,77,", "rgba(58,79,192,"];
    var host = canvas.parentElement || document.body;
    var W = 0, H = 0, dpr = 1, pts = [], raf = 0, vis = true;
    var pointer = { x: -9999, y: -9999 };
    var count = mode === "stars" ? 70 : 42;

    function seed() {
      pts = [];
      var n = Math.round(count * Math.min(1.4, Math.max(0.6, W / 1200)));
      for (var i = 0; i < n; i++) {
        pts.push({
          x: Math.random() * W,
          y: Math.random() * H,
          r: Math.random() * (mode === "stars" ? 1.7 : 2.4) + 0.5,
          vx: (Math.random() - 0.5) * (mode === "stars" ? 0.12 : 0.22),
          vy: (Math.random() - 0.5) * (mode === "stars" ? 0.1 : 0.18) - 0.05,
          a: Math.random() * 0.45 + (mode === "stars" ? 0.2 : 0.14),
          c: colors[Math.floor(Math.random() * colors.length)],
          ph: Math.random() * 6.28
        });
      }
    }

    function resize() {
      dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      W = host.clientWidth || window.innerWidth;
      H = host.clientHeight || 600;
      canvas.width = Math.round(W * dpr);
      canvas.height = Math.round(H * dpr);
      canvas.style.width = W + "px";
      canvas.style.height = H + "px";
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function draw(t) {
      raf = 0;
      ctx.clearRect(0, 0, W, H);
      for (var i = 0; i < pts.length; i++) {
        var p = pts[i];
        if (!reduceMotion) {
          p.x += p.vx;
          p.y += p.vy;
          if (p.x < -12) p.x = W + 12; else if (p.x > W + 12) p.x = -12;
          if (p.y < -12) p.y = H + 12; else if (p.y > H + 12) p.y = -12;
        }
        var dx = p.x - pointer.x, dy = p.y - pointer.y;
        var d2 = dx * dx + dy * dy;
        if (d2 < 14000 && d2 > 0.01) {
          var f = (1 - d2 / 14000) * 16;
          var d = Math.sqrt(d2);
          dx += (dx / d) * f; dy += (dy / d) * f;
        }
        var tw = 0.72 + 0.28 * Math.sin(t * 0.0012 + p.ph);
        ctx.fillStyle = p.c + (p.a * tw).toFixed(3) + ")";
        ctx.beginPath();
        ctx.arc(p.x + dx, p.y + dy, p.r, 0, 6.2832);
        ctx.fill();
      }
      if (!reduceMotion && vis) raf = requestAnimationFrame(draw);
    }
    function request() {
      if (!raf) raf = requestAnimationFrame(draw);
    }

    host.addEventListener("pointermove", function (ev) {
      var r = canvas.getBoundingClientRect();
      pointer.x = ev.clientX - r.left;
      pointer.y = ev.clientY - r.top;
    });
    host.addEventListener("pointerleave", function () { pointer.x = -9999; pointer.y = -9999; });

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          vis = en.isIntersecting;
          if (vis) request();
        });
      }, { rootMargin: "80px" }).observe(canvas);
    }
    window.addEventListener("resize", function () { resize(); seed(); request(); });
    resize();
    seed();
    request();
  }

  Array.prototype.slice.call(document.querySelectorAll("canvas[data-particles]")).forEach(initParticles);
})();
