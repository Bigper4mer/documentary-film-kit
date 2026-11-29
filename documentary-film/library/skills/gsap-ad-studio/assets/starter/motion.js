const ad = document.getElementById("ad");
const timelineKey = ad.dataset.compositionId;
const fps = Number(ad.dataset.fps);
const hold = Number(ad.dataset.holdFrame);
const time = (frame) => frame / fps;
const travel = 40 * Number(ad.dataset.width) / 1080;

window.__timelines = window.__timelines || {};
gsap.registerPlugin(CustomEase);
// Keep SVG rasterization consistent when Chrome seeks into a settled tween.
gsap.config({ force3D: false });
CustomEase.create("adEnter", "M0,0 C0.22,1 0.36,1 1,1");
CustomEase.create("adReveal", "M0,0 C0.19,1 0.22,1 1,1");
CustomEase.create("adExit", "M0,0 C0.3,0 0.8,0.15 1,1");

const sample = [...ad.querySelectorAll(".copy")].map((copy) => copy.textContent).join(" ");
Promise.all([
  document.fonts.load('800 116px "Ad Inter"', sample),
  document.fonts.load('500 38px "Ad Inter"', sample),
]).then((faces) => {
  if (faces.some((matches) => matches.length === 0)) throw new Error("Ad fonts unavailable");
  const tl = gsap.timeline({ paused: true });
  for (const shot of ad.querySelectorAll(".beat")) {
    const start = Number(shot.dataset.firstFrame);
    const end = Number(shot.dataset.endFrame);
    const close = shot.classList.contains("closing");
    if (start > 0) {
      tl.set(shot, { autoAlpha: 1 }, time(start));
    }
    if (!close) {
      tl.set(shot, { autoAlpha: 0 }, time(end));
    }
    const moveFrames = Math.min(15, (close ? hold : end) - start);
    if (moveFrames < 2) continue;

    const lines = [...shot.querySelectorAll(".line")];
    const copy = shot.querySelector(".copy");
    const stage = shot.querySelector(".stage");
    const duration = time(moveFrames);
    const stagger = lines.length > 1 ? Math.min(time(1), duration * 0.24 / (lines.length - 1)) : 0;
    tl.fromTo(lines,
      { yPercent: start === 0 ? 8 : 108 },
      { yPercent: 0, duration: duration - stagger * (lines.length - 1), stagger,
        ease: "adReveal", immediateRender: false }, time(start));
    tl.fromTo(shot.querySelector(".detail"),
      { y: travel * 0.55, opacity: start === 0 ? 0.85 : 0 },
      { y: 0, opacity: 1, duration, ease: "adEnter", immediateRender: false }, time(start));
    if (!close) {
      tl.fromTo(stage, { scale: 1, x: 0 }, {
        scale: 1.022, x: -travel * 0.2, duration: time(end - start), ease: "none",
        immediateRender: false,
      }, time(start));
      if (end - start > moveFrames + 9) {
        tl.fromTo(copy, { opacity: 1, y: 0 }, {
          opacity: 0, y: -travel * 0.4, duration: time(5), ease: "adExit", immediateRender: false,
        }, time(end - 5));
      }
    }
  }
  const clock = { progress: 0 };
  tl.fromTo(clock, { progress: 0 }, { progress: 1, duration: Number(ad.dataset.duration), ease: "none" }, 0);
  window.__timelines[timelineKey] = tl;
  window.__hfForceTimelineRebind?.();
}).catch((error) => console.error(error));
