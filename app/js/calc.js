/* Vidya Open: safety mode calculator disguise (a real, working calculator)
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
     Brunel University London, UK; (2) KP26 Research Lab, London, UK
   Conducted independently; not an official Brunel University London project.
   Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
   To open Vidya Open from the calculator: type your PIN, then press "=". */
(function (g) {
  "use strict";
  function renderCalculator(root, onPin) {
    document.title = "Calculator";
    root.innerHTML = `<div class="calc" role="application" aria-label="Calculator">
      <div class="screen" id="cscreen" aria-live="polite">0</div>
      <div class="keys">${["C", "(", ")", "÷", "7", "8", "9", "×", "4", "5", "6", "−", "1", "2", "3", "+", "0", ".", "⌫", "="]
        .map((k) => `<button class="${"÷×−+=".includes(k) ? "op" : ""}" data-k="${k}">${k}</button>`).join("")}</div></div>`;
    let buf = "";
    const scr = root.querySelector("#cscreen");
    const show = (s) => { scr.textContent = s || "0"; };
    root.querySelectorAll("button").forEach((b) => b.addEventListener("click", async () => {
      const k = b.dataset.k;
      if (k === "C") buf = "";
      else if (k === "⌫") buf = buf.slice(0, -1);
      else if (k === "=") {
        if (/^\d{4,8}$/.test(buf) && (await onPin(buf))) return;  // PIN unlock
        try { const v = g.VidyaMath.evaluate(buf.replace(/−/g, "-")); buf = v.d === 1n ? v.toString() : String(+v.toNumber().toFixed(10)); }
        catch (e) { buf = ""; show("Error"); return; }
      } else buf += k;
      show(buf);
    }));
  }
  g.VidyaCalc = { renderCalculator };
})(typeof window !== "undefined" ? window : globalThis);
