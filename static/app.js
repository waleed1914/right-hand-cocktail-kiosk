(() => {
  const loader = document.getElementById("tv-loader");
  if (!loader) return;

  let navigating = false;
  const navigateWithTV = (href) => {
    if (navigating) return;
    navigating = true;
    loader.classList.add("is-active");
    loader.setAttribute("aria-hidden", "false");
    window.setTimeout(() => {
      window.location.href = href;
    }, 1000);
  };

  document.querySelectorAll("a[data-tv-transition]").forEach((link) => {
    link.addEventListener("click", (event) => {
      if (
        event.defaultPrevented ||
        event.button !== 0 ||
        event.metaKey ||
        event.ctrlKey ||
        event.shiftKey ||
        event.altKey
      ) return;

      event.preventDefault();
      navigateWithTV(link.href);
    });
  });

  document.querySelectorAll("[data-back-zone]").forEach((zone) => {
    zone.addEventListener("click", (event) => {
      if (event.target.closest("a, button")) return;
      navigateWithTV(zone.dataset.backHref);
    });
  });

  window.addEventListener("pageshow", () => {
    navigating = false;
    loader.classList.remove("is-active");
    loader.setAttribute("aria-hidden", "true");
  });
})();
