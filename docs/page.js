const state = { round: "r2c", build: "final", view: "open" };
const names = { astra: "Astra", opus: "Opus" };
const verdicts = {
  r2: {
    first: "Astra's roof couldn't lift off: its copper ridge cut 20 mm into the gable. Opus's ramp stopped 3 mm before the floor. Both had raised footholds that were steeper than the rules allow.",
    final: "Astra wins, 98 to 92. Opus's ramp still ends 1 mm short of the doorway. The hen crosses it without trouble, but the ramp test looks for a ramp and finds air.",
  },
  r2b: {
    first: "With live access to Blender, both still missed by a hair. Astra's ramp started 0.9 mm inside the line. Opus's stopped 0.4 mm short of the door.",
    final: "A tie at 98. Both fixed their ramps and passed every engineering test. Opus needed 11 Blender calls to Astra's 23, and about a third less time.",
  },
  r2c: {
    first: "Opus scores 56. Its ramp ends 2 mm short and a strand of straw sticks up 31 mm in nest A. It also lost roof points to a collision that looks like a false alarm in our scorer. We left the score alone.",
    final: "Astra wins by one point, 98 to 97. Opus won on looks, 10 to 8. It lost three points because each leg is wood standing on stone, and our rule wants a single connected piece. The hen had no complaints about either.",
  },
};
const viewText = { front: "front", open: "door open", side: "side", rear: "rear", interior: "inside", "roof-off": "roof off", nestA: "nest A", nestB: "nest B", under: "underneath" };
const tbody = document.querySelector("#parts tbody");

for (const [part, max] of Object.entries(COOPS.maximum)) {
  const row = tbody.insertRow();
  row.innerHTML = `<th scope="row">${part}</th>` + ["astra", "opus"].map((m) =>
    `<td><div class="bar" data-bar="${m}-${part}" style="--c:var(--${m === "astra" ? "straw" : "comb"})"><i></i><span></span></div></td>`).join("");
  row.dataset.max = max;
}

function render() {
  for (const model of ["astra", "opus"]) {
    const run = COOPS.rounds[state.round][model][state.build];
    document.querySelector(`[data-total=${model}]`).textContent = run.total;
    const img = document.querySelector(`[data-view=${model}]`);
    img.src = `views/${state.round}-${model}-${state.build}-${state.view}.jpg`;
    img.alt = `${names[model]}'s coop, ${viewText[state.view]}`;
    for (const [part, points] of Object.entries(run.parts)) {
      const bar = document.querySelector(`[data-bar="${model}-${part}"]`);
      bar.style.setProperty("--p", (100 * points) / COOPS.maximum[part]);
      bar.lastChild.textContent = `${points}/${COOPS.maximum[part]}`;
    }
  }
  document.querySelector("#verdict").textContent = verdicts[state.round][state.build];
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

// Small play and full-screen buttons, so native controls don't cover the footage.
const icon = {
  play: '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="M4 2l12 7-12 7z"/></svg>',
  pause: '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="M3 2h4v14H3zM11 2h4v14h-4z"/></svg>',
  full: '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="M1 1h6v2H3v4H1zM11 1h6v6h-2V3h-4zM1 11h2v4h4v2H1zM15 11h2v6h-6v-2h4z"/></svg>',
};
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

// Films play only while visible. A film the visitor pauses stays paused.
const seen = new IntersectionObserver((entries) => entries.forEach(({ target, isIntersecting }) => {
  if (!isIntersecting) target.pause();
  else if (!still && !target.dataset.stopped) target.play().catch(() => {});
}), { threshold: 0.35 });

document.querySelectorAll("video[data-play]").forEach((video) => {
  video.controls = false;
  const player = document.createElement("div");
  player.className = "player";
  video.replaceWith(player);
  const tools = document.createElement("div");
  tools.className = "tools";
  const toggle = document.createElement("button");
  const full = document.createElement("button");
  full.innerHTML = icon.full;
  full.setAttribute("aria-label", "Full screen");
  tools.append(toggle, full);
  player.append(video, tools);

  const show = () => {
    toggle.innerHTML = video.paused ? icon.play : icon.pause;
    toggle.setAttribute("aria-label", video.paused ? "Play film" : "Pause film");
  };
  toggle.addEventListener("click", () => {
    if (video.paused) { delete video.dataset.stopped; video.play(); }
    else { video.dataset.stopped = "1"; video.pause(); }
  });
  full.addEventListener("click", () => (video.requestFullscreen ? video.requestFullscreen() : video.webkitEnterFullscreen()));
  document.addEventListener("fullscreenchange", () => (video.controls = document.fullscreenElement === video));
  video.addEventListener("play", show);
  video.addEventListener("pause", show);
  video.addEventListener("emptied", show);
  show();
  seen.observe(video);
});

// Games: one player, seven choices.
const stage = document.querySelector(".stage");
const film = stage.querySelector("video");
const clips = stage.querySelector(".clips");
const pickers = [...document.querySelectorAll(".picker button")];

function showFilm(game, index) {
  const { label, file, note } = game.films[index];
  film.poster = `media/${file}.jpg`;
  film.src = `media/${file}.mp4`;
  film.setAttribute("aria-label", `${game.name}: ${label}`);
  stage.querySelector("[data-note]").textContent = note;
  [...clips.children].forEach((b, i) => b.setAttribute("aria-pressed", i === index));
}

function playFilm() {
  delete film.dataset.stopped;
  if (!still) film.play().catch(() => {});
}

function showGame(index) {
  const game = GAMES[index];
  stage.querySelector("h3").textContent = game.name;
  stage.querySelector("[data-about]").textContent = game.about;
  clips.hidden = game.films.length < 2;
  clips.replaceChildren(...game.films.map(({ label }, i) => {
    const button = document.createElement("button");
    button.textContent = label;
    button.addEventListener("click", () => { showFilm(game, i); playFilm(); });
    return button;
  }));
  pickers.forEach((b, i) => b.setAttribute("aria-pressed", i === index));
  showFilm(game, 0);
}

pickers.forEach((button, i) => button.addEventListener("click", () => {
  showGame(i);
  playFilm();
  // On phones the player sits above the list, so bring it back into view.
  if (matchMedia("(max-width: 820px)").matches) stage.scrollIntoView({ behavior: still ? "auto" : "smooth" });
}));
showGame(0);
