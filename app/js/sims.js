/* Vidya Open: interactive simulations (offline, all numbers computed by code)
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
     Brunel University London, UK; (2) KP26 Research Lab, London, UK
   Conducted independently; not an official Brunel University London project.
   Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners. */
(function (g) {
  "use strict";
  const NS = "http://www.w3.org/2000/svg";
  const label = (t) => `<label class="sim-l">${t}</label>`;

  const SIMS = {
    // Fractions: choose top and bottom numbers, see the pie and the decimal.
    fractions_intro: {
      title: "Fraction builder",
      html: `${label('Top (numerator) <input type="range" id="sn" min="0" max="12" value="3">')}${label('Bottom (denominator) <input type="range" id="sd" min="1" max="12" value="4">')}
             <svg id="sv" viewBox="0 0 220 140" role="img" aria-label="fraction pie"></svg><p id="so" aria-live="polite"></p>`,
      run(root) {
        const n = root.querySelector("#sn"), d = root.querySelector("#sd"), sv = root.querySelector("#sv"), so = root.querySelector("#so");
        const draw = () => {
          let num = +n.value, den = +d.value; if (num > den) { n.value = den; num = den; }
          let b = "";
          for (let k = 0; k < den; k++) {
            const a0 = 2 * Math.PI * k / den - Math.PI / 2, a1 = 2 * Math.PI * (k + 1) / den - Math.PI / 2;
            const big = den === 1 ? 1 : 0;
            b += den === 1 ? `<circle cx="70" cy="70" r="60" fill="${num ? "#e8892b" : "#fff"}" stroke="#333" stroke-width="2"/>`
              : `<path d="M70 70 L${70 + 60 * Math.cos(a0)} ${70 + 60 * Math.sin(a0)} A60 60 0 ${big} 1 ${70 + 60 * Math.cos(a1)} ${70 + 60 * Math.sin(a1)} Z" fill="${k < num ? "#e8892b" : "#fff"}" stroke="#333" stroke-width="2"/>`;
          }
          sv.innerHTML = b + `<text x="150" y="78" font-size="26" font-weight="bold">${num}/${den}</text>`;
          const q = new g.VidyaMath.Q(BigInt(num), BigInt(den));
          so.textContent = `${num}/${den} = ${q.toString()} in simplest form = ${(num / den).toFixed(3)} as a decimal = ${(100 * num / den).toFixed(1)}%`;
        };
        n.oninput = d.oninput = draw; draw();
      },
    },
    // Binary: tap the bits to switch them; the decimal value updates.
    binary: {
      title: "Binary flipper",
      html: `<div class="bits" id="bits"></div><p id="bo" aria-live="polite" class="big-num"></p>`,
      run(root) {
        const bits = [0, 1, 0, 1, 0, 0, 0, 0].reverse(), box = root.querySelector("#bits"), out = root.querySelector("#bo");
        const draw = () => {
          box.innerHTML = bits.map((b, i) => `<button class="bit ${b ? "on" : ""}" data-i="${i}" aria-pressed="${!!b}" aria-label="bit worth ${2 ** (7 - i)}">${b}<small>${2 ** (7 - i)}</small></button>`).join("");
          const v = bits.reduce((a, b, i) => a + b * 2 ** (7 - i), 0);
          out.textContent = `${bits.join("")} in binary = ${v} in decimal`;
          box.querySelectorAll("button").forEach((x) => (x.onclick = () => { bits[+x.dataset.i] ^= 1; draw(); }));
        };
        draw();
      },
    },
    // Pendulum: period T = 2π √(L/g), computed exactly by code.
    forces: {
      title: "Pendulum and gravity",
      html: `${label('String length (m) <input type="range" id="pl" min="0.1" max="3" step="0.1" value="1">')}${label('Gravity <select id="pg"><option value="9.81">Earth (9.81 m/s²)</option><option value="1.62">Moon (1.62 m/s²)</option><option value="24.79">Jupiter (24.79 m/s²)</option></select>')}
             <svg viewBox="0 0 220 170" role="img" aria-label="a swinging pendulum"><line x1="60" y1="10" x2="160" y2="10" stroke="#333" stroke-width="4"/><line id="ps" x1="110" y1="10" x2="110" y2="120" stroke="#5a6577" stroke-width="2"/><circle id="pb" cx="110" cy="120" r="12" fill="#1f4fa8"/></svg><p id="po" aria-live="polite"></p>`,
      run(root) {
        const L = root.querySelector("#pl"), G = root.querySelector("#pg"), s = root.querySelector("#ps"), b = root.querySelector("#pb"), o = root.querySelector("#po");
        let t0 = performance.now(), raf;
        const calm = document.body.classList.contains("calm") || matchMedia("(prefers-reduced-motion: reduce)").matches;
        const period = () => 2 * Math.PI * Math.sqrt(+L.value / +G.value);
        const tick = (t) => {
          const len = 30 + 40 * +L.value, ang = calm ? 0.35 : 0.35 * Math.cos(2 * Math.PI * ((t - t0) / 1000) / period());
          const x = 110 + len * Math.sin(ang), y = 10 + len * Math.cos(ang);
          s.setAttribute("x2", x); s.setAttribute("y2", y); b.setAttribute("cx", x); b.setAttribute("cy", y);
          if (!calm && root.isConnected) raf = requestAnimationFrame(tick);
        };
        const upd = () => { o.textContent = `One full swing takes T = 2π√(L/g) = ${period().toFixed(2)} seconds. Longer string → slower swing. Weaker gravity → slower swing.`; tick(performance.now()); };
        L.oninput = G.onchange = upd; upd(); if (!calm) raf = requestAnimationFrame(tick);
      },
    },
    // States of matter: temperature slider; water changes state at 0 °C and 100 °C (at sea level).
    states_matter: {
      title: "Heat it up: ice, water, steam",
      html: `${label('Temperature (°C) <input type="range" id="tt" min="-30" max="130" value="20">')}<svg id="tv" viewBox="0 0 220 120" role="img" aria-label="water particles"></svg><p id="to" aria-live="polite"></p>`,
      run(root) {
        const t = root.querySelector("#tt"), v = root.querySelector("#tv"), o = root.querySelector("#to");
        const draw = () => {
          const T = +t.value, st = T < 0 ? "solid (ice)" : T < 100 ? "liquid (water)" : "gas (steam)";
          let b = "";
          for (let k = 0; k < 16; k++) {
            const x = T < 0 ? 60 + (k % 4) * 22 : T < 100 ? 40 + (k % 6) * 24 + (k % 2) * 6 : 15 + (k * 53) % 190;
            const y = T < 0 ? 15 + Math.floor(k / 4) * 22 : T < 100 ? 60 + Math.floor(k / 6) * 18 : 10 + (k * 37) % 100;
            b += `<circle cx="${x}" cy="${y}" r="8" fill="#3e9fff"/>`;
          }
          v.innerHTML = b; o.textContent = `${T} °C: water is a ${st}. It melts at 0 °C and boils at 100 °C at sea level.`;
        };
        t.oninput = draw; draw();
      },
    },
    // Water cycle stepper.
    water_cycle: {
      title: "Step through the water cycle",
      html: `<div class="row"><button class="small" id="wb">Next step ▶</button></div><p id="wo" class="big-num" aria-live="polite"></p>`,
      run(root) {
        const steps = ["☀️ The Sun heats the sea. Water evaporates into water vapour.", "☁️ The vapour rises, cools and condenses into clouds.",
          "🌧️ Water falls as precipitation: rain, snow or hail.", "🏞️ Water flows in rivers back to the sea, and the cycle repeats."];
        let i = 0; const o = root.querySelector("#wo");
        const show = () => { o.textContent = `${i + 1}/4 · ${steps[i]}`; };
        root.querySelector("#wb").onclick = () => { i = (i + 1) % 4; show(); }; show();
      },
    },
    // Money: compound interest calculator (exact to the cent).
    interest: {
      title: "Watch savings grow",
      html: `${label('Savings <input type="number" id="ia" value="100" min="0" step="10">')}${label('Interest rate % per year <input type="range" id="ir" min="0" max="20" value="10">')}${label('Years <input type="range" id="iy" min="1" max="20" value="3">')}<p id="io" aria-live="polite"></p>`,
      run(root) {
        const a = root.querySelector("#ia"), r = root.querySelector("#ir"), y = root.querySelector("#iy"), o = root.querySelector("#io");
        const upd = () => {
          let v = Math.round(+a.value * 100); const rows = [];
          for (let k = 1; k <= +y.value; k++) { v = Math.round(v * (100 + +r.value) / 100); if (k <= 5 || k === +y.value) rows.push(`year ${k}: ${(v / 100).toFixed(2)}`); }
          o.textContent = `At ${r.value}% compound interest → ${rows.join(" · ")}`;
        };
        a.oninput = r.oninput = y.oninput = upd; upd();
      },
    },
  };
  SIMS.binary_lesson = SIMS.binary;
  g.VidyaSims = { has: (id) => !!SIMS[id], mount(root, id) { const s = SIMS[id]; root.innerHTML = `<h3>🔬 ${s.title}</h3>${s.html}`; s.run(root); } };
})(window);
