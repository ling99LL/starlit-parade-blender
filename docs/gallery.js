"use strict";
const player = document.querySelector("video");
const still = document.querySelector("img");
const note = document.querySelector("#note");
const original = document.querySelector("#original");
const choices = [...document.querySelectorAll("nav button")];
const releases = original.href.slice(0, original.href.lastIndexOf("/") + 1);
let seconds = 0;
let playing = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
let current = choices[0];
note.textContent = current.dataset.note;
if (!playing) {
  player.autoplay = false;
  player.pause();
}
function choose(button) {
  if (button === current) return;
  if (!player.hidden && player.readyState >= 1) {
    seconds = player.currentTime % 8;
    playing = !player.paused;
  }
  player.pause();
  player.autoplay = false;
  player.onloadedmetadata = null;
  current.setAttribute("aria-pressed", "false");
  current = button;
  current.setAttribute("aria-pressed", "true");
  const {file, note: caption, hd} = current.dataset;
  const url = "media/" + file;
  note.textContent = caption;
  original.textContent = hd ? "下载高清原片" : "下载当前图片";
  original.href = hd ? releases + hd : url;
  player.hidden = !hd;
  still.hidden = Boolean(hd);
  if (!hd) {
    still.alt = current.textContent;
    still.src = url;
    return;
  }
  player.setAttribute("aria-label", current.firstChild.textContent + "动画");
  const resume = () => {
    if (current !== button) return;
    player.onloadedmetadata = null;
    player.currentTime = seconds;
    if (playing) player.play().catch(() => {});
  };
  if (player.getAttribute("src") === url && player.readyState >= 1) {
    resume();
  } else {
    player.poster = url.replace(".mp4", ".webp");
    player.onloadedmetadata = resume;
    player.src = url;
    player.load();
  }
}
for (const item of choices) item.addEventListener("click", () => choose(item));
player.addEventListener("error", () => {
  if (!player.hidden) note.textContent = "未能播放预览，可下载高清原片在本地打开。";
});
still.addEventListener("error", () => {
  if (!still.hidden) note.textContent = "图片未能加载，请刷新页面或下载完整工程。";
});
