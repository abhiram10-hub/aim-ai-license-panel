(function () {
  var audio = new Audio("bgm.mp3");
  audio.loop = true;
  audio.volume = 0.4;
  audio.preload = "auto";

  var wantOn = true;
  try { wantOn = localStorage.getItem("bgm") !== "off"; } catch (e) {}

  var btn = document.createElement("button");
  btn.style.cssText = "position:fixed;right:14px;bottom:14px;z-index:99999;width:46px;height:46px;border-radius:50%;border:1px solid #00e5ff;background:rgba(0,0,0,.65);color:#00e5ff;font-size:20px;line-height:1;cursor:pointer;";
  btn.setAttribute("aria-label", "Music on/off");

  function paint() { btn.textContent = (wantOn && !audio.paused) ? "♫" : "✕"; }

  function play() {
    if (!wantOn) return;
    var p = audio.play();
    if (p && p.then) p.then(paint).catch(function () {});
  }

  btn.addEventListener("click", function (e) {
    e.stopPropagation();
    wantOn = !wantOn;
    try { localStorage.setItem("bgm", wantOn ? "on" : "off"); } catch (e2) {}
    if (wantOn) play(); else { audio.pause(); paint(); }
    paint();
  });

  // Android blocks autoplay: start on the first tap anywhere
  function firstTouch() {
    play();
    document.removeEventListener("click", firstTouch, true);
    document.removeEventListener("touchend", firstTouch, true);
  }
  document.addEventListener("click", firstTouch, true);
  document.addEventListener("touchend", firstTouch, true);

  // pause when app goes to background
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) audio.pause(); else play();
    paint();
  });

  audio.addEventListener("play", paint);
  audio.addEventListener("pause", paint);

  function mount() { document.body.appendChild(btn); paint(); }
  if (document.body) mount(); else document.addEventListener("DOMContentLoaded", mount);
})();
