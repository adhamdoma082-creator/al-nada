"use strict";
/* ===== المشي داخل الشقة =====
   مجسم مبسّط بمقاسات المخطط (متر، x لليمين و y لأسفل المخطط و z للأعلى)، وصور 360 مُسقطة عليه من نقاط تصويرها.
   B = صناديق [x0,y0,z0,x1,y1,z1]، C = أسطوانات [x,y,نصف القطر,z0,z1] */
const Walk = (() => {
  const H = 3, D = 2.34;
  const B = [
    /* الأرضية والسقف */
    [0, 0, -.2, 8.2, 11.1, 0], [0, 0, H, 8.2, 11.1, H + .2], [5, 3.39, 2.65, 7.19, 4.8, H],
    /* الجدران */
    [0, 0, 0, .2, 11.1, H], [.2, 0, 0, 8.2, .2, H], [.2, 10.88, 0, 5.4, 11.1, H], [3.4, .2, 0, 3.6, 3.99, H],
    [.2, 3.8, 0, 2.4, 3.99, H], [3.3, 3.8, 0, 3.4, 3.99, H], [2.4, 3.8, D, 3.3, 3.99, H],
    [3.6, 3.19, 0, 3.76, 3.39, H], [4.55, 3.19, 0, 5.14, 3.39, H], [5.85, 3.19, 0, 8, 3.39, H], [3.76, 3.19, D, 4.55, 3.39, H], [5.14, 3.19, D, 5.85, 3.39, H],
    [7.99, .2, 0, 8.2, 3.39, H], [7.19, 3.39, 0, 7.4, 7.29, H], [4.8, 3.39, 0, 5, 4.99, H], [5, 4.8, 0, 7.19, 4.99, H],
    [5.19, 7.09, 0, 7.19, 7.29, H], [5.19, 7.29, 0, 5.4, 10.88, H], [2.1, 3.99, 0, 2.3, 5.3, H], [.2, 5.29, 0, 3.39, 5.49, H], [3.39, 4.8, 0, 3.6, 5.49, H],
    /* الأبواب المفتوحة */
    [3.34, 2.88, 0, 3.4, 3.8, D], [3.72, 2.42, 0, 3.78, 3.19, D], [5, 3.4, 0, 5.13, 4.19, D],
    /* الصالة: الكنبة، وحدة التلفزيون، الكرسي، الأباجورة، طاولة المدخل، الرف */
    [1.35, 8.22, .06, 4.2, 9.1, .45], [1.35, 8.22, .45, 4.2, 8.44, .72], [1.55, 8.44, .45, 4, 8.7, .9], [1.35, 8.46, .45, 1.56, 9.1, .62], [3.99, 8.46, .45, 4.2, 9.1, .62],
    [.95, 10.45, .3, 4.4, 10.88, .72], [.45, 9.3, .1, 1.15, 10, .42], [.45, 9.3, .42, .62, 10, .85], [.33, 8.9, 1.33, .65, 9.22, 1.67], [4.84, 8.54, .74, 5.19, 9.12, .8], [1.4, 5.49, 1.14, 3.25, 5.69, 1.19],
    /* كراسي السفرة */
    [2.38, 7.68, .48, 2.72, 7.75, .73], [3.4, 6.68, .48, 3.46, 7.02, .73], [1.63, 6.68, .48, 1.7, 7.02, .73], [2.38, 5.95, .48, 2.72, 6.02, .73],
    /* المطبخ */
    [6.58, 4.99, 0, 7.19, 5.65, 2.75], [6.59, 5.65, 0, 7.19, 6.54, .9], [5.36, 6.54, 0, 7.19, 7.09, .9], [6.85, 5.65, 1.5, 7.19, 7.09, 2.6],
    /* المجلس */
    [.25, 1, .05, 1.05, 3.35, .45], [.25, 1, .45, .52, 3.35, .82], [.52, 1, .45, 1.05, 1.2, .6], [.52, 3.15, .45, 1.05, 3.35, .6],
    [2.55, .9, .05, 3.36, 3.1, .45], [3.1, .9, .45, 3.36, 3.1, .82], [2.55, .9, .45, 3.1, 1.1, .58], [2.55, 2.9, .45, 3.1, 3.1, .58],
    [1.5, 1.68, .06, 2.1, 2.78, .4], [1.5, .4, .12, 2.12, 1, .42], [1.5, .34, .42, 2.12, .5, .85],
    /* غرفة النوم */
    [3.6, .2, 0, 4.19, 2.46, 2.96], [5.9, .72, .08, 7.95, 2.56, .58], [7.8, .72, .58, 7.99, 2.56, 1.15], [7.3, .95, .58, 7.8, 2.3, .82], [5.33, 1, .1, 5.78, 2.3, .46],
    [7.55, .2, .25, 7.99, .64, .5], [7.55, 2.68, .25, 7.99, 3.12, .5],
    /* الحمام */
    [5.1, 4.35, .42, 5.97, 4.8, .8], [6.07, 4.25, .15, 6.42, 4.8, .42]
  ];
  const C = [[2.52, 9.93, .43, 0, .38], [2.55, 6.85, .5, .7, .76], [2.55, 6.85, .07, .05, .7], [2.55, 6.85, .24, 0, .05], [2.55, 7.5, .25, .36, .48], [3.22, 6.85, .25, .36, .48], [1.88, 6.85, .25, .36, .48], [2.55, 6.2, .25, .36, .48],
    [4.98, 8.68, .08, .8, 1.2], [5.55, 4.58, .2, .8, .93], [7.75, .42, .09, .5, .9], [7.75, 2.9, .09, .5, .9]];
  /* نقاط تصوير 360 */
  const NODE = { living: [4.35, 8.15, 1.5], dining: [4.35, 6.15, 1.5], hall: [4, 4.55, 1.5], majlis: [2.1, 3.2, 1.45], bed: [4.8, 1.65, 1.45], bath: [5.75, 3.85, 1.5] }, IDS = Object.keys(NODE), K = IDS.length;
  /* المسار: [موضع التمرير بالشاشات, x, y, z, اتجاه النظر, ميل] والاتجاه 0 = أعلى المخطط */
  const PATH = [
    [0, 4.15, 6, 1.54, -162, -5], [.8, 4.3, 6.35, 1.51, -158, -6], [1.7, 4.4, 7.35, 1.5, -143, -7], [2.5, 4.45, 8, 1.5, -122, -6], [3.3, 4.45, 8, 1.5, -72, -6], [4.1, 4.4, 7.2, 1.5, -22, -4],
    [4.9, 4.4, 6.35, 1.5, 52, -8], [5.6, 4.5, 6, 1.5, 96, -9], [6.4, 4.3, 5.6, 1.5, 22, -5], [7.2, 4, 4.75, 1.5, -40, -4], [7.9, 3.1, 4.3, 1.5, -28, -5], [8.6, 2.85, 3.7, 1.48, -22, -7], [9.4, 2.3, 3.3, 1.45, -8, -9],
    [10.1, 2.35, 3.25, 1.45, 60, -7], [10.8, 2.75, 3.55, 1.48, 135, -4], [11.5, 3.15, 4.25, 1.5, 92, -4], [12.2, 3.95, 4.3, 1.5, 22, -4], [12.9, 4.15, 3.4, 1.5, 6, -5], [13.6, 4.5, 2.5, 1.47, 42, -7], [14.4, 4.72, 1.85, 1.45, 78, -9],
    [15.2, 4.85, 2.3, 1.46, 138, -6], [15.9, 5.4, 2.85, 1.48, 170, -5], [16.6, 5.5, 3.5, 1.5, 158, -8], [17.4, 5.68, 3.72, 1.5, 138, -12], [17.8, 5.7, 3.74, 1.5, 134, -12]
  ];
  const LEN = PATH[PATH.length - 1][0], R = Math.PI / 180;
  /* استيفاء ناعم بلا تجاوز (PCHIP) */
  const slope = PATH.map((k, i) => k.map((_, c) => {
    if (!c || !i || i === PATH.length - 1) return 0;
    const a = PATH[i - 1], b = PATH[i + 1], h0 = k[0] - a[0], h1 = b[0] - k[0], d0 = (k[c] - a[c]) / h0, d1 = (b[c] - k[c]) / h1;
    return d0 * d1 <= 0 ? 0 : (h0 + h1) * 3 / ((2 * h1 + h0) / d0 + (h1 + 2 * h0) / d1);
  }));
  function at(s) {
    s = Math.min(LEN, Math.max(0, s)); let i = 0; while (i < PATH.length - 2 && PATH[i + 1][0] <= s) i++;
    const a = PATH[i], b = PATH[i + 1], h = b[0] - a[0], u = (s - a[0]) / h, u2 = u * u, u3 = u2 * u;
    return a.map((v, c) => c ? v * (2 * u3 - 3 * u2 + 1) + slope[i][c] * h * (u3 - 2 * u2 + u) + b[c] * (3 * u2 - 2 * u3) + slope[i + 1][c] * h * (u3 - u2) : s);
  }

  const cv = document.querySelector("#walk"), gl = cv && cv.getContext("webgl2", { antialias: true, alpha: false, powerPreference: "high-performance" });
  const api = { ok: !!gl, LEN, at, NODE, ready: 0, change: () => {} }; if (!gl) return api;
  const f = n => { const s = String(+n.toFixed(4)); return s.includes(".") ? s : s + ".0"; }, v3 = a => `vec3(${a.map(f).join()})`;
  const prog = (vs, fs) => {
    const p = gl.createProgram();
    for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(t); gl.shaderSource(o, "#version 300 es\nprecision highp float;\n" + s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS) && !gl.isContextLost()) console.error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); }
    gl.bindAttribLocation(p, 0, "a"); gl.bindAttribLocation(p, 1, "n"); gl.linkProgram(p); return p;
  };
  /* تجهيز الصورة: زيادة الحدة، وتخزين بُعد كل نقطة في قناة الشفافية لمعرفة ما يراه كل موضع تصوير */
  const bake = prog("in vec2 a;out vec2 v;void main(){v=a*.5+.5;gl_Position=vec4(a,0,1);}", `
uniform sampler2D s;uniform vec3 o;uniform vec2 px;in vec2 v;out vec4 c;float T;vec3 d;
void b(vec3 l,vec3 h){vec3 q=(l-o)/d,r=(h-o)/d,m=min(q,r),x=max(q,r);float n=max(max(m.x,m.y),m.z),f=min(min(x.x,x.y),x.z);if(n<=f&&f>0.){float t=n>0.?n:f;if(t<T)T=t;}}
void y(vec2 p,float r,float l,float h){vec2 e=o.xy-p;float A=dot(d.xy,d.xy),B=dot(e,d.xy),Q=B*B-A*(dot(e,e)-r*r);if(Q<0.)return;Q=sqrt(Q);float z0=(l-o.z)/d.z,z1=(h-o.z)/d.z,n=max((-B-Q)/A,min(z0,z1)),f=min((-B+Q)/A,max(z0,z1));if(n<=f&&n>0.&&n<T)T=n;}
void main(){float O=(v.x-.5)*6.2831853,E=(.5-v.y)*3.1415927;d=vec3(sin(O)*cos(E),-cos(O)*cos(E),sin(E));d+=vec3(lessThan(abs(d),vec3(1e-5)))*1e-5;T=12.;
${B.map(k => `b(${v3(k.slice(0, 3))},${v3(k.slice(3))});`).join("")}${C.map(k => `y(vec2(${f(k[0])},${f(k[1])}),${f(k[2])},${f(k[3])},${f(k[4])});`).join("")}
vec3 m=texture(s,v).rgb,n=(texture(s,v+vec2(px.x,0)).rgb+texture(s,v-vec2(px.x,0)).rgb+texture(s,v+vec2(0,px.y)).rgb+texture(s,v-vec2(0,px.y)).rgb)*.25;
c=vec4(clamp(m+(m-n)*.55,0.,1.),sqrt(T/12.));}`);
  const main = prog("in vec3 a;in vec3 n;uniform mat4 M;out vec3 p;flat out vec3 N;void main(){p=a;N=n;gl_Position=M*vec4(a,1);}", `
uniform sampler2D s[${K}];uniform vec3 o[${K}];uniform float w[${K}];in vec3 p;flat in vec3 N;out vec4 c;vec3 S;float W;vec3 F;float G;
void g(sampler2D t,vec3 o,float w){if(w<=0.)return;vec3 d=p-o;float L=length(d);d/=L;vec4 k=texture(t,vec2(.5+atan(d.x,-d.y)/6.2831853,.5-asin(clamp(d.z,-1.,1.))/3.1415927));
float z=k.a*k.a*12.,f=max(dot(-d,N),0.),v=(1.-smoothstep(.06+.02*L,.16+.05*L,L-z))*step(.001,f),q=w*(f+.04)/(L*L+.4);S+=k.rgb*q*v;W+=q*v;F+=k.rgb*w;G+=w;}
void main(){S=F=vec3(0);W=G=0.;${IDS.map((_, i) => `g(s[${i}],o[${i}],w[${i}]);`).join("")}
float m=smoothstep(0.,2e-4*G,W);c=vec4(mix(F/max(G,1e-9),S/max(W,1e-9),m),1);}`);
  /* الشبكة */
  const V = [], quad = (a, b, c, d, n) => { for (const p of [a, b, c, a, c, d]) V.push(...p, ...n); };
  B.forEach((k, i) => {
    const [x, y, z, X, Y, Z] = k;
    quad([x, y, z], [x, Y, z], [x, Y, Z], [x, y, Z], [-1, 0, 0]); quad([X, y, z], [X, Y, z], [X, Y, Z], [X, y, Z], [1, 0, 0]);
    quad([x, y, z], [X, y, z], [X, y, Z], [x, y, Z], [0, -1, 0]); quad([x, Y, z], [X, Y, z], [X, Y, Z], [x, Y, Z], [0, 1, 0]);
    quad([x, y, z], [X, y, z], [X, Y, z], [x, Y, z], [0, 0, -1]); quad([x, y, Z], [X, y, Z], [X, Y, Z], [x, Y, Z], [0, 0, 1]);
  });
  for (const [x, y, r, z, Z] of C) for (let i = 0, n = 28; i < n; i++) {
    const a = i / n * 2 * Math.PI, b = (i + 1) / n * 2 * Math.PI, p = [x + r * Math.cos(a), y + r * Math.sin(a)], q = [x + r * Math.cos(b), y + r * Math.sin(b)], m = (a + b) / 2;
    quad([...p, z], [...q, z], [...q, Z], [...p, Z], [Math.cos(m), Math.sin(m), 0]); quad([x, y, Z], [...p, Z], [...q, Z], [x, y, Z], [0, 0, 1]);
  }
  const mesh = gl.createVertexArray(); gl.bindVertexArray(mesh); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(V), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 12);
  const tri = gl.createVertexArray(); gl.bindVertexArray(tri); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const U = {}; for (const [k, p] of [["M", main], ["w", main], ["o", main], ["s", main], ["bo", bake], ["bpx", bake]]) U[k] = gl.getUniformLocation(p, p === bake ? k.slice(1) : k);
  const tex = {}, on = new Float32Array(K), fade = new Float32Array(K);
  const blank = (w, h) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h); for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.REPEAT], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return t; };
  const empty = blank(1, 1), W0 = Math.min(3072, gl.getParameter(gl.MAX_TEXTURE_SIZE), Math.min(innerWidth, innerHeight) < 620 ? 2048 : 3072);
  function build(id, img) {
    gl.activeTexture(gl.TEXTURE0); const w = W0, h = W0 / 2, src = blank(img.width, img.height); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, img);
    const out = blank(w, h), fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, out, 0);
    gl.viewport(0, 0, w, h); gl.disable(gl.DEPTH_TEST); gl.useProgram(bake); gl.bindTexture(gl.TEXTURE_2D, src); gl.uniform3fv(U.bo, NODE[id]); gl.uniform2f(U.bpx, 1 / img.width, 1 / img.height); gl.bindVertexArray(tri); gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(fb); gl.deleteTexture(src); tex[id] = out; on[IDS.indexOf(id)] = 1; api.ready++; api.change();
  }
  api.load = async () => { for (const id of IDS) await new Promise(r => { const m = new Image(); m.onload = () => (m.decode ? m.decode() : Promise.resolve()).catch(() => {}).then(() => { build(id, m); r(); }); m.onerror = r; m.src = `pano/${id}.webp`; }); };
  /* يرسم المشهد، ويعيد true إذا بقي ظهور تدريجي لصورة جديدة */
  api.draw = (cam, w, h, dpr) => {
    const cw = Math.round(w * dpr), ch = Math.round(h * dpr); if (cv.width !== cw || cv.height !== ch) { cv.width = cw; cv.height = ch; }
    const [, x, y, z, yaw, pit] = cam, sy = Math.sin(yaw * R), cy = Math.cos(yaw * R), sp = Math.sin(pit * R), cp = Math.cos(pit * R);
    const F = [sy * cp, -cy * cp, sp], X = [cy, sy, 0], Y = [-sy * sp, cy * sp, cp], ty = Math.tan((w > h ? 58 : 74) * R / 2), tx = ty * w / h, n = .04, far = 20, a = (far + n) / (far - n), b = -2 * far * n / (far - n), dt = q => -(q[0] * x + q[1] * y + q[2] * z), e = [dt(X), dt(Y), dt(F)];
    const M = []; for (let c = 0; c < 4; c++) { const g = q => c < 3 ? q[c] : e[q === X ? 0 : q === Y ? 1 : 2]; M.push(g(X) / tx, g(Y) / ty, g(F) * a + (c === 3 ? b : 0), g(F)); }
    let more = false; const wt = new Float32Array(K), os = [];
    IDS.forEach((id, i) => { const p = NODE[id]; os.push(...p); if (fade[i] < on[i]) { fade[i] = Math.min(1, fade[i] + .06); more = true; } const d = Math.hypot(p[0] - x, p[1] - y, p[2] - z); wt[i] = fade[i] / (d * d * d + .03); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tex[id] || empty); });
    gl.viewport(0, 0, cw, ch); gl.enable(gl.DEPTH_TEST); gl.clearColor(.8, .7, .6, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.useProgram(main); gl.uniformMatrix4fv(U.M, false, M); gl.uniform1fv(U.w, wt); gl.uniform3fv(U.o, os); gl.uniform1iv(U.s, IDS.map((_, i) => i)); gl.bindVertexArray(mesh); gl.drawArrays(gl.TRIANGLES, 0, V.length / 6); return more;
  };
  cv.addEventListener("webglcontextlost", () => { location.reload(); }, { once: true });
  return api;
})();
