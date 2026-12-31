(() => {
  const b = document.getElementById("b"), more = document.getElementById("more");
  if (b?.hasAttribute("aria-expanded")) b.addEventListener("click", () => {
    more.hidden = !more.hidden;
    b.setAttribute("aria-expanded", String(!more.hidden));
  });
  if (location.hash.includes("late")) {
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
    setInterval(swap, 700);
  }
})();
