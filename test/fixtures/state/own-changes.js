(() => {
  if (typeof document === "undefined") return;
  const b = document.getElementById("b"), more = document.getElementById("more");
  if (b?.hasAttribute("aria-expanded")) b.addEventListener("click", () => {
    more.hidden = !more.hidden;
    b.setAttribute("aria-expanded", String(!more.hidden));
  });
  if (location.hash.includes("late")) {
    // guess, #1067
    setTimeout(() => { document.querySelector("#x p").textContent = "We use cookies"; }, 2500);
  }
  if (location.hash.includes("swap")) {
    let n = 0;
    const swap = () => {
      const p = document.createElement("p");
      p.textContent = "Quote " + (n++ % 3 + 1);
      document.getElementById("own").replaceChildren(p);
    };
    swap();
    // guess, #1067
    setInterval(swap, 700);
  }
})();
