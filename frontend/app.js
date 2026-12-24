// The page talks to the API with fetch(). Same address as the page, so no URL needed.
const API = "";
let selected = []; // singers the user clicked

// 1. when the page opens, ask the API for the singer list and draw chips
async function loadSingers() {
  const box = document.getElementById("singers");
  try {
    const res = await fetch(API + "/singers");
    const data = await res.json();
    box.innerHTML = "";
    data.singers.forEach((name) => {
      const chip = document.createElement("span");
      chip.className = "chip";
      chip.textContent = name;
      chip.onclick = () => {
        chip.classList.toggle("on");
        selected = [...document.querySelectorAll(".chip.on")].map((c) => c.textContent);
      };
      box.appendChild(chip);
    });
  } catch (e) {
    box.textContent = "Could not reach the API. Is uvicorn running?";
  }
}

// 2. when the button is clicked, send the text + singers and show the songs
async function recommend() {
  const error = document.getElementById("error");
  const button = document.getElementById("go");
  error.textContent = "";

  const text = document.getElementById("text").value.trim();
  const mood = document.getElementById("mood").value;
  if (text.length < 2) { error.textContent = "Please write how you feel."; return; }
  if (selected.length === 0) { error.textContent = "Please choose at least one singer."; return; }

  button.disabled = true;
  try {
    const res = await fetch(API + "/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: text, singers: selected, mood: mood || null }),
    });
    const data = await res.json();
    if (!res.ok) { error.textContent = JSON.stringify(data.detail); return; }
    show(data);
  } catch (e) {
    error.textContent = "Could not reach the API. Is uvicorn running?";
  }
  button.disabled = false;
}

function show(data) {
  document.getElementById("result").hidden = false;
  document.getElementById("mood-name").textContent = data.mood;
  document.getElementById("mood-conf").textContent = "(" + Math.round(data.confidence * 100) + "% sure)";
  document.getElementById("warning").hidden = !data.low_confidence;

  const list = document.getElementById("songs");
  list.innerHTML = "";
  data.songs.forEach((s) => {
    const li = document.createElement("li");
    li.innerHTML = "<strong></strong><div class='meta'></div>";
    li.querySelector("strong").textContent = s.title;
    li.querySelector(".meta").textContent = s.singer + " · " + s.language + " · " + s.mood;
    list.appendChild(li);
  });
}

document.getElementById("go").onclick = recommend;
loadSingers();
