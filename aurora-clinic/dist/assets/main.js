/* ------------------------------------------------------------------
   Motion + interações — arquivo único, sem build.
   No build Astro os módulos são importados dinamicamente; no dist estático
   os mesmos módulos vêm de window.gsap / window.Lenis (copiados para vendor).
   Sem JS o HTML permanece legível. Com reduced-motion, só fades simples.
-------------------------------------------------------------------*/
// ?reduced=1 permite testar o modo reduzido sem mudar a preferência do sistema
const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches || /[?&]reduced=1/.test(location.search);
const finePointer = window.matchMedia("(pointer: fine)").matches;
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
const clamp = (v, min, max) => Math.min(max, Math.max(min, v));

function track(name, detail = {}) {
  const payload = { event: name, ...detail };
  window.dispatchEvent(new CustomEvent("aurora:analytics", { detail: payload }));
  const w = window;
  (w.dataLayer ??= []).push(payload);
}

/* Header + botão flutuante */
function initScrollChrome() {
  const header = $("#site-header");
  const floating = $("#floating-wa");
  let last = window.scrollY;
  let ticking = false;
  const update = () => {
    const y = window.scrollY;
    const doc = document.documentElement.scrollHeight - window.innerHeight;
    const ratio = doc > 0 ? y / doc : 0;
    if (header) {
      header.classList.toggle("is-scrolled", y > 24);
      if (y > 180 && y > last + 4) header.classList.add("is-hidden");
      if (y < last - 4 || y < 80) header.classList.remove("is-hidden");
    }
    floating?.classList.toggle("is-visible", ratio > 0.3);
    last = y;
    ticking = false;
  };
  window.addEventListener("scroll", () => {
    if (!ticking) {
      ticking = true;
      requestAnimationFrame(update);
    }
  }, { passive: true });
  update();
}

/* Antes e depois */
function initBeforeAfter() {
  const frame = $("[data-ba]");
  const range = $("#ba-range");
  if (!frame || !range) return;
  const set = (value) => {
    const v = clamp(value, 0, 100);
    frame.style.setProperty("--pos", `${v}%`);
    range.value = String(v);
  };
  range.addEventListener("input", () => set(Number(range.value)));
  let dragging = false;
  const move = (e) => {
    if (!dragging) return;
    const rect = frame.getBoundingClientRect();
    set(((e.clientX - rect.left) / rect.width) * 100);
  };
  frame.addEventListener("pointerdown", (e) => {
    if (e.target.tagName === "INPUT") return;
    dragging = true;
    frame.setPointerCapture(e.pointerId);
    move(e);
  });
  frame.addEventListener("pointermove", move);
  frame.addEventListener("pointerup", () => (dragging = false));
  frame.addEventListener("pointercancel", () => (dragging = false));
}

/* Carrossel com arraste, sem autoplay */
function initTestimonials() {
  const track = $("[data-ts-track]");
  if (!track) return;
  const cardWidth = () => {
    const first = $(".ts-card", track);
    return first ? first.getBoundingClientRect().width + 18 : track.clientWidth;
  };
  $("[data-ts-next]")?.addEventListener("click", () =>
    track.scrollBy({ left: cardWidth(), behavior: reduced ? "auto" : "smooth" })
  );
  $("[data-ts-prev]")?.addEventListener("click", () =>
    track.scrollBy({ left: -cardWidth(), behavior: reduced ? "auto" : "smooth" })
  );
  let startX = 0, startScroll = 0, dragging = false;
  track.addEventListener("pointerdown", (e) => {
    if (e.target.closest("button, a")) return;
    dragging = true;
    startX = e.clientX;
    startScroll = track.scrollLeft;
    track.classList.add("is-dragging");
  });
  track.addEventListener("pointermove", (e) => {
    if (dragging) track.scrollLeft = startScroll - (e.clientX - startX);
  });
  const stop = () => {
    if (!dragging) return;
    dragging = false;
    track.classList.remove("is-dragging");
  };
  track.addEventListener("pointerup", stop);
  track.addEventListener("pointercancel", stop);
  track.addEventListener("pointerleave", stop);
}

/* Aberto agora — calculado em tempo real */
function initOpenStatus() {
  const dataEl = $("#hours-data");
  const status = $("[data-open-status]");
  const detail = $("[data-open-detail]");
  if (!dataEl || !status || !detail) return;
  let data;
  try {
    data = JSON.parse(dataEl.textContent || "{}");
  } catch {
    return;
  }
  if (!data.hours?.length) return;
  const weekday = new Intl.DateTimeFormat("pt-BR", { timeZone: data.timezone, weekday: "short" })
    .format(new Date()).replace(".", "").toLowerCase();
  const index = ["dom", "seg", "ter", "qua", "qui", "sex", "sáb"].indexOf(weekday);
  const today = index === 0 ? null : index === 6 ? data.hours[1] : data.hours[0];
  const time = new Intl.DateTimeFormat("pt-BR", {
    timeZone: data.timezone, hour: "2-digit", minute: "2-digit", hour12: false,
  }).format(new Date());
  const open = !!today && time >= today.open && time < today.close;
  status.textContent = open ? data.labels.openLabel : data.labels.closedLabel;
  status.classList.toggle("is-open", open);
  detail.textContent = today ? (open ? `${data.labels.closesAtLabel} ${today.close}` : `${data.labels.opensAtLabel} ${today.open}`) : "";
}

/* Formulário → WhatsApp */
function initForm() {
  const form = $("[data-final-form]");
  if (!form) return;
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const fd = new FormData(form);
    const name = String(fd.get("nome") || "").trim();
    const phone = String(fd.get("telefone") || "").trim();
    const treatment = String(fd.get("tratamento") || "").trim();
    const number = ($(".header-cta")?.href || "").split("?")[0];
    const message = `Olá! Sou ${name} (${phone}) e gostaria de agendar uma consulta sobre ${treatment}.`;
    track("whatsapp_click", { origin: "form" });
    window.location.href = `${number}?text=${encodeURIComponent(message)}`;
  });
}

/* Selo giratório */
function initSeals() {
  $$("[data-seal]").forEach((seal) => {
    const ring = $(".seal-ring", seal);
    if (!ring || reduced) return;
    ring.style.animation = "none";
    const anim = ring.animate([
      { transform: "rotate(0deg)" },
      { transform: "rotate(360deg)" },
    ], { duration: 20000, iterations: Infinity });
    seal.addEventListener("pointerenter", () => (anim.playbackRate = 4));
    seal.addEventListener("pointerleave", () => (anim.playbackRate = 1));
  });
}

/* Magnetismo sutil */
function initMagnetic() {
  if (!finePointer || reduced) return;
  $$("[data-magnetic]").forEach((el) => {
    let frame = 0;
    const apply = (x, y) => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        el.style.transform = `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0)`;
      });
    };
    el.addEventListener("pointermove", (e) => {
      const r = el.getBoundingClientRect();
      const dx = e.clientX - (r.left + r.width / 2);
      const dy = e.clientY - (r.top + r.height / 2);
      apply(clamp(dx * 0.22, -20, 20), clamp(dy * 0.22, -20, 20));
    });
    el.addEventListener("pointerleave", () => apply(0, 0));
  });
}

/* Cursor customizado (desktop) */
function initCursor() {
  const cursor = $("#cursor");
  if (!cursor || !finePointer || reduced) return;
  let frame = 0, x = -100, y = -100;
  window.addEventListener("pointermove", (e) => {
    x = e.clientX; y = e.clientY;
    if (!frame) {
      frame = requestAnimationFrame(() => {
        cursor.style.setProperty("--x", `${x}px`);
        cursor.style.setProperty("--y", `${y}px`);
        frame = 0;
      });
    }
  }, { passive: true });
  document.addEventListener("pointerover", (e) => {
    cursor.classList.toggle("is-large", !!e.target.closest("a, button, [data-cursor]"));
  });
}

/* Contagem do cartão */
function countUp(el, duration = 1100) {
  const target = Number(el.dataset.count);
  const suffix = el.dataset.suffix || "";
  if (!Number.isFinite(target) || reduced) return;
  const start = performance.now();
  const tick = (now) => {
    const p = clamp((now - start) / duration, 0, 1);
    const eased = 1 - Math.pow(1 - p, 4);
    el.textContent = `${Math.round(target * eased)}${suffix}`;
    if (p < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

/* Reveal sem GSAP */
function simpleReveals(ms = 320) {
  const els = $$("[data-reveal], [data-reveal-left], [data-reveal-scale]");
  const io = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      const el = entry.target;
      el.style.transition = `opacity ${ms}ms cubic-bezier(.22,1,.36,1), transform ${ms}ms cubic-bezier(.22,1,.36,1)`;
      el.style.opacity = "1";
      el.style.transform = "none";
      io.unobserve(el);
    });
  }, { rootMargin: "0px 0px -6% 0px" });
  els.forEach((el) => io.observe(el));
}

/* Hero sem GSAP: entrada com WAAPI */
function vanillaHero() {
  const timeline = [
    ["[data-hero-root]", [{ transform: "scale(.96)" }, { transform: "scale(1)" }], 1100, 0],
    ['[data-hero="eyebrow"]', [{ opacity: 0, transform: "translateY(16px)" }, { opacity: 1, transform: "none" }], 600, 80],
    ["[data-hero-line]", [{ transform: "translateY(110%)" }, { transform: "translateY(0)" }], 900, 120],
    ['[data-hero="sub"]', [{ opacity: 0, transform: "translateY(18px)" }, { opacity: 1, transform: "none" }], 700, 420],
    ['[data-hero="actions"]', [{ opacity: 0, transform: "translateY(18px)" }, { opacity: 1, transform: "none" }], 700, 520],
    ['[data-layer="tooth"]', [{ opacity: 0, transform: "translateY(90px) scale(.92)" }, { opacity: 1, transform: "none" }], 1050, 240],
    ['[data-layer^="worker"]', [{ opacity: 0, transform: "translateY(46px)" }, { opacity: 1, transform: "none" }], 700, 560],
    ["[data-blob]", [{ opacity: 0, transform: "translateX(-44px) rotate(-4deg)" }, { opacity: 1, transform: "none" }], 900, 960],
    ["[data-happy]", [{ opacity: 0, transform: "translateY(54px)" }, { opacity: 1, transform: "none" }], 800, 920],
    ["[data-seal]", [{ opacity: 0, transform: "scale(0)" }, { opacity: 1, transform: "none" }], 700, 1120],
  ];
  timeline.forEach(([sel, frames, duration, delay]) => {
    $$(sel).forEach((el, i) => {
      const anim = el.animate(frames, {
        duration, delay: delay + i * (sel.includes("worker") ? 120 : sel.includes("line") ? 90 : 0),
        easing: "cubic-bezier(.22,1,.36,1)", fill: "both",
      });
      anim.finished.then(() => anim.commitStyles()).catch(() => {});
    });
  });
  const card = $("[data-count]");
  if (card) setTimeout(() => countUp(card), 1000);
}

/* GSAP: entrada + cenas de scroll */
async function initMotion() {
  let gsap = window.gsap;
  let ScrollTrigger = window.ScrollTrigger;
  if (!gsap || !ScrollTrigger) {
    try {
      const [gsapMod, stMod] = await Promise.all([import("gsap"), import("gsap/ScrollTrigger")]);
      gsap = gsapMod.gsap;
      ScrollTrigger = stMod.ScrollTrigger;
      gsap.registerPlugin(ScrollTrigger);
    } catch {
      vanillaHero();
      simpleReveals();
      return;
    }
  } else {
    gsap.registerPlugin(ScrollTrigger);
  }

  const ease = "expo.out";
  gsap.timeline({ defaults: { ease } })
    .fromTo("[data-hero-root]", { scale: 0.96 }, { scale: 1, duration: 1.1 }, 0)
    .fromTo('[data-hero="eyebrow"]', { y: 16, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6 }, 0.08)
    .fromTo("[data-hero-line]", { yPercent: 110, y: 0 }, { yPercent: 0, y: 0, duration: 0.9, stagger: 0.09 }, 0.12)
    .fromTo('[data-hero="sub"]', { y: 18, opacity: 0 }, { y: 0, opacity: 1, duration: 0.7 }, 0.42)
    .fromTo('[data-hero="actions"]', { y: 18, opacity: 0 }, { y: 0, opacity: 1, duration: 0.7 }, 0.52)
    .fromTo('[data-layer="tooth"]', { y: 90, opacity: 0, scale: 0.92 }, { y: 0, opacity: 1, scale: 1, duration: 1.05, ease: "back.out(1.4)" }, 0.24)
    .fromTo('[data-layer^="worker"]', { y: 46, opacity: 0 }, { y: 0, opacity: 1, duration: 0.7, stagger: 0.12, ease: "back.out(1.5)" }, 0.56)
    .fromTo(".avatars img", { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.5, stagger: 0.08, ease: "back.out(2)" }, 0.86)
    .fromTo("[data-blob]", { x: -44, rotation: -4, opacity: 0 }, { x: 0, rotation: 0, opacity: 1, duration: 0.9 }, 0.96)
    .fromTo("[data-happy]", { y: 54, opacity: 0 }, { y: 0, opacity: 1, duration: 0.8 }, 0.92)
    .fromTo("[data-seal]", { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.7, ease: "back.out(1.7)" }, 1.12)
    .fromTo("[data-calm-media]", { clipPath: "inset(0 0 100% 0)" }, { clipPath: "inset(0 0 0% 0)", duration: 1.1 }, 0.2)
    .add(() => {
      const card = $("[data-count]");
      if (card) countUp(card);
    }, 1.0);

  if ($("[data-tooth-parallax]")) {
    gsap.to('[data-layer="tooth"]', {
      y: -70, scale: 0.9, ease: "none",
      scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true },
    });
    gsap.to(".hero-copy", {
      y: 70, opacity: 0.25, ease: "none",
      scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true },
    });
  }

  if (finePointer) {
    const hero = $("[data-hero-root]");
    if (hero) {
      const quick = (sel, dist) => $$(sel).map((el) => ({
        x: gsap.quickTo(el, "x", { duration: 0.6, ease: "power3.out" }),
        y: gsap.quickTo(el, "y", { duration: 0.6, ease: "power3.out" }),
        dist,
      }));
      const targets = [
        ...quick('[data-layer^="worker"]', 12),
        ...quick('[data-layer="particles"]', 20),
      ];
      hero.addEventListener("pointermove", (e) => {
        const r = hero.getBoundingClientRect();
        const nx = (e.clientX - r.left) / r.width - 0.5;
        const ny = (e.clientY - r.top) / r.height - 0.5;
        targets.forEach((t) => { t.x(nx * t.dist * 2); t.y(ny * t.dist * 2); });
      });
    }
  }

  $$("[data-reveal], [data-reveal-left], [data-reveal-scale]").forEach((el) => {
    gsap.to(el, {
      opacity: 1, x: 0, y: 0, scale: 1, duration: 0.76, ease,
      scrollTrigger: { trigger: el, start: "top 88%", once: true },
    });
  });

  const cards = $$("[data-treat-card]");
  cards.slice(0, -1).forEach((card, i) => {
    gsap.to(card, {
      scale: 0.95, opacity: 0.45, ease: "none",
      scrollTrigger: { trigger: cards[i + 1], start: "top 90%", end: "top 25%", scrub: true },
    });
  });

  const section = $("[data-first-visit]");
  const items = $$("[data-fv-item]");
  const dots = $$("[data-fv-progress] span");
  if (section && items.length > 1 && window.innerWidth > 800) {
    const sequence = gsap.timeline({
      scrollTrigger: {
        trigger: section, start: "top top", end: `+=${items.length * 620}`,
        pin: true, scrub: 1, snap: 1 / (items.length - 1),
        onUpdate: (self) => {
          const active = Math.round(self.progress * (items.length - 1));
          dots.forEach((d, i) => d.classList.toggle("is-active", i === active));
        },
      },
    });
    items.slice(1).forEach((item, i) => {
      sequence
        .to(items[i], { opacity: 0, y: -28, duration: 0.22 }, i + 0.78)
        .fromTo(item, { opacity: 0, y: 38 }, { opacity: 1, y: 0, duration: 0.3 }, i + 0.86);
    });
  }

  $$("[data-team-photo] img").forEach((img) => {
    gsap.fromTo(img, { y: -30 }, {
      y: 30, ease: "none",
      scrollTrigger: { trigger: img.closest(".team-card"), start: "top bottom", end: "bottom top", scrub: true },
    });
  });

  const finalCta = $("[data-final-cta]");
  if (finalCta) {
    gsap.fromTo(finalCta, { scale: 0.94, opacity: 0.6 }, {
      scale: 1, opacity: 1, duration: 1.1, ease,
      scrollTrigger: { trigger: finalCta, start: "top 92%", once: true },
    });
  }

  if (finePointer && window.Lenis) {
    const lenis = new window.Lenis({ duration: 1.05, smoothWheel: true, syncTouch: false });
    lenis.on("scroll", ScrollTrigger.update);
    gsap.ticker.add((time) => lenis.raf(time * 1000));
    gsap.ticker.lagSmoothing(0);
  }

  ScrollTrigger.refresh();
}

function boot() {
  initScrollChrome();
  initBeforeAfter();
  initTestimonials();
  initOpenStatus();
  initForm();
  initSeals();
  initMagnetic();
  initCursor();

  document.addEventListener("click", (e) => {
    const el = e.target.closest("[data-track]");
    if (el) track(el.dataset.track || "interaction", { origin: el.dataset.origin || "page" });
  });
  const treatmentsSection = $("[data-section='treatments']");
  if (treatmentsSection) {
    const io = new IntersectionObserver((entries) => {
      if (entries.some((x) => x.isIntersecting)) {
        track("treatments_view");
        io.disconnect();
      }
    }, { threshold: 0.15 });
    io.observe(treatmentsSection);
  }

  if (reduced) simpleReveals(1);
  else void initMotion();

  setTimeout(() => {
    $$("[data-reveal], [data-reveal-left], [data-reveal-scale]").forEach((el) => {
      if (getComputedStyle(el).opacity === "0") {
        el.style.opacity = "1";
        el.style.transform = "none";
      }
    });
  }, 4000);
}

if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
else boot();
