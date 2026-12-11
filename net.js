/* Effetto rete con parole della salute mentale, sullo sfondo di ogni pagina.
   Uso: <script defer src="net.js"></script> prima di </body>. */
(() => {
  const WORDS = ["ascolto","cura","comunità","dati","rete","speranza","fiducia","famiglia","diritti","prevenzione",
    "visibilità","giovani","resilienza","accesso","silenzio","relazione","territorio","servizi","dignità","tempo",
    "attesa","empatia","inclusione","parola","recovery","Itaca","CSM","stigma","solitudine","pari","ODASM"];
  const COLORS = ["#d9480f", "#0e7490", "#5a79c8", "#3c339a", "#c92a2a"];
  const LINK = 18000;               /* distanza (al quadrato) entro cui due nodi si collegano */
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  const c = document.createElement("canvas");
  c.id = "net";
  c.setAttribute("aria-hidden", "true");
  c.style.cssText = "position:fixed;inset:0;width:100%;height:100%;z-index:0;pointer-events:none";
  document.body.prepend(c);
  const x = c.getContext("2d");
  let w, h, N = [], raf;

  const make = () => ({
    x: Math.random() * w, y: Math.random() * h,
    vx: (Math.random() - .5) * .25, vy: (Math.random() - .5) * .25,
    t: WORDS[Math.random() * WORDS.length | 0],
    c: COLORS[Math.random() * COLORS.length | 0],
    r: 2 + Math.random() * 2.5
  });

  function size() {
    const dpr = Math.min(devicePixelRatio || 1, 2);
    w = innerWidth; h = innerHeight;
    c.width = w * dpr; c.height = h * dpr;
    x.setTransform(dpr, 0, 0, dpr, 0, 0);
    const n = Math.round(Math.min(46, Math.max(14, w * h / 26000)));   /* meno nodi su telefono */
    while (N.length < n) N.push(make());
    N.length = n;
  }

  function draw() {
    x.clearRect(0, 0, w, h);
    x.font = "500 11px 'JetBrains Mono', ui-monospace, monospace";
    for (let i = 0; i < N.length; i++) {
      const a = N[i];
      for (let j = i + 1; j < N.length; j++) {
        const b = N[j], dx = a.x - b.x, dy = a.y - b.y, d = dx * dx + dy * dy;
        if (d < LINK) {
          x.globalAlpha = (1 - d / LINK) * .22;
          x.strokeStyle = "#0a0a0a"; x.lineWidth = .6;
          x.beginPath(); x.moveTo(a.x, a.y); x.lineTo(b.x, b.y); x.stroke();
        }
      }
      x.globalAlpha = .75; x.fillStyle = a.c;
      x.beginPath(); x.arc(a.x, a.y, a.r, 0, 7); x.fill();
      x.globalAlpha = .38; x.fillStyle = "#0a0a0a";
      x.fillText(a.t, a.x + 7, a.y + 3);
    }
    x.globalAlpha = 1;
  }

  function step() {
    for (const a of N) {
      a.x += a.vx; a.y += a.vy;
      if (a.x < -60) a.x = w + 20; if (a.x > w + 60) a.x = -20;
      if (a.y < -20) a.y = h + 20; if (a.y > h + 20) a.y = -20;
    }
  }

  const loop = () => { step(); draw(); raf = requestAnimationFrame(loop); };
  size(); draw();
  if (!reduce) {
    loop();
    document.addEventListener("visibilitychange", () => {   /* ferma l'animazione se la scheda è nascosta */
      cancelAnimationFrame(raf);
      if (!document.hidden) loop();
    });
  }
  addEventListener("resize", () => { size(); draw(); });
})();
