// With scripts off the section list stays open and the revised coops are still linked.
const menu = document.querySelector(".menu");
const chapters = document.querySelector("#chapters");
const links = [...chapters.querySelectorAll("a"), document.querySelector(".sources-link")];
const sections = links.map(link => document.querySelector(link.hash));
menu.hidden = false;
menu.addEventListener("click", () => {
  const open = menu.getAttribute("aria-expanded") !== "true";
  menu.setAttribute("aria-expanded", String(open));
  if (open) links[0].focus({ preventScroll: true });
});
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
    menu.setAttribute("aria-expanded", "false");
    menu.focus();
  }
});
document.addEventListener("click", event => {
  if (!menu.contains(event.target)) menu.setAttribute("aria-expanded", "false");
});
function markChapter() {
  const current = sections.findLastIndex(section => section.getBoundingClientRect().top <= window.innerHeight * .35 + 75);
  links.forEach((link, index) => {
    if (index === current) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  });
}
window.addEventListener("scroll", markChapter, { passive: true });
window.addEventListener("resize", markChapter);
markChapter();

const state = { round: "r2c", build: "final", view: "open" };
const names = { astra: "Astra", opus: "Opus" };
const roundNumbers = { r2: 1, r2b: 2, r2c: 3 };
const verdicts = {
  r2: {
    first: "Both ramps failed the slope check. Astra's roof failed the lift and return checks; Opus also missed the ramp connections and the hen's exit check.",
    final: "Astra passed every engineering check. Opus passed the hen's route test, but its ramp still stopped 1 mm short of the doorway.",
  },
  r2b: {
    first: "Both ramps had steep spots. At five sample points on each ramp, the script found no surface underfoot. Marigold also failed the exit test in the Opus coop.",
    final: "Both fixed their ramps and passed every engineering check. They tied at 98.",
  },
  r2c: {
    first: "Astra missed only the ramp slope check. Opus failed ramp, exit, nest and support checks. It also lost 10 roof points for a collision we couldn't reproduce as a real overlap; the recorded score stands.",
    final: "Both passed the hen's route test. Opus scored higher on looks but lost three points for its wood-on-stone legs: the scorer required one connected piece from ground to floor, a rule the brief didn't spell out. Astra finished one point ahead in this round.",
  },
};
const viewText = { front: "front", open: "door open", side: "side", rear: "rear", interior: "inside", "roof-off": "roof off", nestA: "nest A", nestB: "nest B", under: "underneath" };
const tbody = document.querySelector("#parts tbody");
const coopBase = document.querySelector("#coops").dataset.coopBase;

for (const [part, max] of Object.entries(COOPS.maximum)) {
  const row = tbody.insertRow();
  row.innerHTML = `<th scope="row">${part}</th>` + ["astra", "opus"].map((m) =>
    `<td><div class="bar" data-bar="${m}-${part}" style="--c:var(--${m === "astra" ? "straw" : "comb"})"><i></i><span></span></div></td>`).join("");
  row.dataset.max = max;
}

function render() {
  const { round, build, view } = state;
  for (const model of ["astra", "opus"]) {
    const run = COOPS.rounds[round][model][build];
    document.querySelector(`[data-total=${model}]`).textContent = run.total;
    const img = document.querySelector(`img[data-view=${model}]`);
    const photo = `views/${round}-${model}-${build}-${view}.jpg`;
    img.src = photo;
    img.alt = `${names[model]}'s coop, round ${roundNumbers[round]}, ${build} build, ${viewText[view]}`;
    if (img.parentElement.matches("a")) img.parentElement.href = photo;
    if (coopBase) {
      const runBase = `${coopBase}${round}/${model}/${build}/`;
      document.querySelector(`a[data-score-link=${model}]`).href = `${runBase}score.json`;
      document.querySelector(`a[data-script-link=${model}]`).href = `${runBase}coop.py`;
    }
    for (const [part, points] of Object.entries(run.parts)) {
      const bar = document.querySelector(`[data-bar="${model}-${part}"]`);
      bar.style.setProperty("--p", (100 * points) / COOPS.maximum[part]);
      bar.lastChild.textContent = `${points}/${COOPS.maximum[part]}`;
    }
  }
  document.querySelector("#verdict").textContent = verdicts[round][build];
}

document.querySelectorAll("[data-key]").forEach((group) => {
  group.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", b.value === state[group.dataset.key]));
  group.addEventListener("click", (e) => {
    const button = e.target.closest("button");
    if (!button) return;
    state[group.dataset.key] = button.value;
    group.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", b === button));
    render();
  });
});
render();
document.querySelectorAll(".controls, .views, #parts").forEach(element => { element.hidden = false; });

const play = (video) => video.play()?.catch(() => {});

const inspection = document.querySelector("dialog#inspection");
const inspectionLink = document.querySelector("a[data-inspection]");
if (inspectionLink && typeof inspection?.showModal === "function") {
  const video = inspection.querySelector("video");
  inspectionLink.addEventListener("click", (e) => {
    if (e.defaultPrevented || e.button !== 0 || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    inspection.showModal();
    e.preventDefault();
    play(video);
  });
  inspection.addEventListener("close", () => video.pause());

  const onBackdrop = (e) => {
    if (e.target !== inspection) return false;
    const { top, right, bottom, left } = inspection.getBoundingClientRect();
    return e.clientX < left || e.clientX >= right || e.clientY < top || e.clientY >= bottom;
  };
  let pressedBackdrop = false;
  // Don't dismiss a drag that started on the video or its controls.
  inspection.addEventListener("pointerdown", (e) => { pressedBackdrop = onBackdrop(e); });
  inspection.addEventListener("click", (e) => {
    if (pressedBackdrop && onBackdrop(e)) inspection.close();
    pressedBackdrop = false;
  });
}

// Small play and full-screen buttons, so native controls don't cover the footage.
const icon = {
  play: '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="M4 2l12 7-12 7z"/></svg>',
  pause: '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="M3 2h4v14H3zM11 2h4v14h-4z"/></svg>',
  full: '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="M1 1h6v2H3v4H1zM11 1h6v6h-2V3h-4zM1 11h2v4h4v2H1zM15 11h2v6h-6v-2h4z"/></svg>',
};
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

// Films play only while visible. A film the visitor pauses stays paused.
const minVisible = 0.35;
const visible = new WeakSet();
const hovered = new WeakSet();
const seen = new IntersectionObserver((entries) => entries.forEach(({ target, intersectionRatio }) => {
  if (intersectionRatio < minVisible) {
    visible.delete(target);
    target.pause();
  } else {
    visible.add(target);
    if (!still && !target.dataset.stopped && ("play" in target.dataset || hovered.has(target))) play(target);
  }
}), { threshold: minVisible });

document.querySelectorAll("video[data-play], video[data-hover], #inspection video").forEach((video) => {
  const isInspection = inspection.contains(video);
  video.controls = false;
  const player = document.createElement("div");
  player.className = isInspection ? "inspection-player" : "player";
  video.replaceWith(player);
  const tools = document.createElement("div");
  tools.className = "tools";
  const toggle = document.createElement("button");
  const full = document.createElement("button");
  full.innerHTML = icon.full;
  full.setAttribute("aria-label", "Full screen");
  tools.append(toggle, full);
  if (isInspection) {
    const seek = document.createElement("input");
    seek.type = "range";
    seek.setAttribute("aria-label", "Inspection film position in seconds");
    seek.step = "0.05";
    seek.value = "0";
    video.addEventListener("loadedmetadata", () => { seek.max = video.duration; });
    video.addEventListener("timeupdate", () => { seek.value = video.currentTime; });
    seek.addEventListener("input", () => { video.currentTime = seek.valueAsNumber; });
    tools.insertBefore(seek, full);
  }
  player.append(video, tools);

  const show = () => {
    toggle.innerHTML = video.paused ? icon.play : icon.pause;
    toggle.setAttribute("aria-label", video.paused ? "Play film" : "Pause film");
  };
  toggle.addEventListener("click", () => {
    if (video.paused) { delete video.dataset.stopped; play(video); }
    else { video.dataset.stopped = "1"; video.pause(); }
  });
  full.addEventListener("click", async () => {
    try {
      if (video.requestFullscreen) await video.requestFullscreen();
      else video.webkitEnterFullscreen?.();
    } catch { /* Full screen may be unavailable. */ }
  });
  document.addEventListener("fullscreenchange", () => (video.controls = document.fullscreenElement === video));
  video.addEventListener("play", show);
  video.addEventListener("pause", show);
  video.addEventListener("emptied", show);
  show();
  if (!isInspection) seen.observe(video);
});

// Games: point at a film to play it, or click to play and pause. One at a time.
const gameFilms = [...document.querySelectorAll("video[data-hover]")];
gameFilms.forEach((video) => {
  const player = video.parentNode;
  video.addEventListener("play", () => gameFilms.forEach((other) => other !== video && other.pause()));
  video.addEventListener("click", () => {
    if (!video.controls) player.querySelector(".tools button").click();
  });
  if (!still) {
    player.addEventListener("pointerenter", (e) => {
      if (e.pointerType !== "mouse") return;
      hovered.add(video);
      if (visible.has(video) && !video.dataset.stopped) play(video);
    });
    player.addEventListener("pointerleave", (e) => {
      if (e.pointerType !== "mouse") return;
      hovered.delete(video);
      if (document.fullscreenElement !== video) video.pause();
    });
  }
  const buttons = [...video.closest(".game").querySelectorAll("[data-film]")];
  buttons.forEach((button) => button.addEventListener("click", () => {
    video.poster = `media/${button.dataset.film}.jpg`;
    video.src = `media/${button.dataset.film}.mp4`;
    buttons.forEach((b) => b.setAttribute("aria-pressed", b === button));
    delete video.dataset.stopped;
    play(video);
  }));
});
