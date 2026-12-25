// Underlines the section you are reading in the top bar.
const links = new Map(
  [...document.querySelectorAll("header nav a")].map((a) => [a.hash.slice(1), a]),
);

const watcher = new IntersectionObserver(
  (entries) => {
    for (const { target, isIntersecting } of entries) {
      const link = links.get(target.id);
      if (isIntersecting) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    }
  },
  { rootMargin: "-40% 0px -60% 0px" },
);

for (const id of links.keys()) watcher.observe(document.getElementById(id));
