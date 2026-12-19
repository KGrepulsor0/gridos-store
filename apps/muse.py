from PyQt6.QtWidgets import QVBoxLayout, QWidget
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineSettings

APP_META = {
    "id": "muse",
    "name": "MUSE",
    "sub": "Music Player",
    "icon": "notes",
    "order": 12,
}

HTML_CONTENT = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MUSE | Music Player</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { background: #090909; color: white; font-family: Arial, sans-serif; overflow: hidden; }
.app { display: grid; grid-template-columns: 240px 1fr; height: calc(100vh - 90px); gap: 8px; padding: 8px; }
.sidebar { background: #121212; border-radius: 12px; padding: 25px 15px; overflow-y: auto; }
.logo { color: #1ed760; font-size: 30px; font-weight: bold; margin-bottom: 35px; }
.nav button { display: block; width: 100%; padding: 15px; margin: 5px 0; border: none; background: transparent; color: #aaa; text-align: left; font-size: 15px; cursor: pointer; border-radius: 6px; }
.nav button:hover { background: #282828; color: white; }
.main { background: linear-gradient(#252525, #121212 300px); border-radius: 12px; padding: 30px; overflow-y: auto; }
.topbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 25px; gap: 10px; }
.topbar input { background: #242424; border: none; border-radius: 25px; padding: 11px 16px; color: white; width: 300px; outline: none; }
h1 { font-size: 28px; margin-bottom: 14px; }
h2 { margin: 20px 0 12px; font-size: 18px; }
button { cursor: pointer; }
.green { background: #1ed760; color: black; border: none; border-radius: 25px; padding: 11px 20px; font-weight: bold; }
.green:hover { background: #42ed7c; }
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(130px, 1fr)); gap: 12px; }
.card { background: #181818; padding: 12px; border-radius: 9px; transition: .2s; cursor: pointer; }
.card:hover { background: #292929; }
.art { height: 110px; border-radius: 7px; background: linear-gradient(135deg, #5932a8, #1ed760); display: grid; place-items: center; font-size: 42px; margin-bottom: 10px; }
.card p { color: #aaa; font-size: 12px; margin-top: 5px; }
.track { display: flex; align-items: center; gap: 12px; padding: 10px; border-radius: 7px; }
.track:hover { background: #292929; }
.track-info { flex: 1; min-width: 0; overflow: hidden; }
.track-info strong, .track-info p { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.track-info p { color: #aaa; margin-top: 4px; font-size: 12px; }
.track button { background: transparent; border: none; color: white; font-size: 18px; }
.track button:hover { color: #1ed760; }
.player { height: 90px; background: #080808; border-top: 1px solid #292929; display: flex; align-items: center; justify-content: space-between; padding: 10px 16px; gap: 10px; }
.now-playing { width: 28%; min-width: 90px; overflow: hidden; }
.now-playing strong, .now-playing p { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.now-playing p { color: #999; font-size: 11px; margin-top: 4px; }
.controls { text-align: center; flex: 1; }
.controls button { background: transparent; border: none; color: white; font-size: 18px; margin: 0 6px; }
.controls button:hover { color: #1ed760; }
#play { background: white; color: black; border-radius: 50%; width: 34px; height: 34px; }
#play:hover { background: #1ed760; }
.progress { display: flex; align-items: center; gap: 8px; justify-content: center; margin-top: 6px; font-size: 11px; }
input[type=range] { accent-color: #1ed760; cursor: pointer; }
#seek { width: 55%; }
.volume { width: 20%; text-align: right; }
.volume input { width: 80px; }
#fileInput { display: none; }
.empty { color: #999; padding: 16px 0; font-size: 14px; }

@media(max-width:700px) {
    .app { grid-template-columns: 68px 1fr; gap: 6px; padding: 6px; }
    .sidebar { padding: 12px 4px; }
    .logo { font-size: 14px; text-align: center; margin-bottom: 18px; }
    .nav button { font-size: 10px; padding: 10px 2px; text-align: center; }
    .main { padding: 14px; }
    .topbar input { width: 155px; font-size: 12px; padding: 9px 12px; }
    .player { padding: 8px; }
    .volume { display: none; }
}
</style>
</head>
<body>
<div class="app">
    <aside class="sidebar">
        <div class="logo">♫ MUSE</div>
        <div class="nav">
            <button onclick="home()">⌂ Home</button>
            <button onclick="showSearch()">⌕ Search</button>
            <button onclick="library()">▤ Library</button>
            <button onclick="likedSongs()">♥ Liked</button>
            <button onclick="createPlaylist()">＋ Playlist</button>
            <button onclick="uploadMusic()">＋ Music</button>
        </div>
        <hr style="border-color:#333;margin:14px 0">
        <h3 style="font-size:10px;color:#aaa;text-align:center">PLAYLISTS</h3>
        <div id="playlistNames"></div>
    </aside>

    <main class="main">
        <div class="topbar">
            <div>
                <button onclick="home()" style="background:#181818;border:none;color:white;padding:6px 10px;border-radius:50%">‹</button>
                <button onclick="home()" style="background:#181818;border:none;color:white;padding:6px 10px;border-radius:50%">›</button>
            </div>
            <input type="text" id="search" placeholder="Search songs..." oninput="searchMusic()">
        </div>
        <div id="content"></div>
    </main>
</div>

<div class="player">
    <div class="now-playing">
        <strong id="songTitle">Nothing playing</strong>
        <p id="songArtist">Choose a song</p>
    </div>
    <div class="controls">
        <div>
            <button onclick="shuffleSongs()">⤨</button>
            <button onclick="previousSong()">|◀</button>
            <button id="play" onclick="togglePlay()">▶</button>
            <button onclick="nextSong()">▶|</button>
            <button onclick="repeatSong()">↻</button>
        </div>
        <div class="progress">
            <span id="currentTime">0:00</span>
            <input type="range" id="seek" min="0" max="100" value="0" oninput="seekMusic()">
            <span id="duration">0:00</span>
        </div>
    </div>
    <div class="volume">
        🔊 <input type="range" min="0" max="1" step="0.01" value="0.7" oninput="audio.volume=this.value">
    </div>
</div>

<input type="file" id="fileInput" accept="audio/*" multiple onchange="addMusic(this.files)">
<audio id="audio"></audio>

<script>
const audio = document.getElementById("audio");
let songs = [];
let liked = [];
let playlists = {};
let currentIndex = -1;
let shuffled = false;
let repeated = false;
let queue = [];

function home() {
    document.getElementById("content").innerHTML = `
        <h1>Good evening.</h1>
        <p style="color:#aaa;font-size:13px">Welcome to your personal music world.</p>
        <br>
        <button class="green" onclick="uploadMusic()">+ Add your music</button>
        <h2>Your music</h2>
        <div class="cards" id="homeCards"></div>
    `;
    const cards = document.getElementById("homeCards");
    if (!songs.length) {
        cards.innerHTML = `<p class="empty">Your library is empty. Add some music to begin!</p>`;
    }
    songs.slice(0, 8).forEach((song, i) => {
        cards.innerHTML += `
            <div class="card" onclick="playSong(${i})">
                <div class="art">♫</div>
                <strong>${escapeHTML(song.title)}</strong>
                <p>${escapeHTML(song.artist)}</p>
            </div>
        `;
    });
    updatePlaylistNames();
}

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    })[char]);
}

function uploadMusic() { document.getElementById("fileInput").click(); }

function addMusic(files) {
    Array.from(files).forEach(file => {
        if (!file.type.startsWith("audio/")) return;
        const title = file.name.replace(/\.[^/.]+$/, "");
        songs.push({ title: title, artist: "Local artist", file: URL.createObjectURL(file) });
    });
    library();
}

function library() {
    document.getElementById("content").innerHTML = `
        <h1>Your Library</h1>
        <button class="green" onclick="uploadMusic()">+ Add Music</button>
        <div id="songList" style="margin-top:20px"></div>
    `;
    renderSongs(songs, "songList");
}

function renderSongs(list, elementId) {
    const container = document.getElementById(elementId);
    if (!list.length) {
        container.innerHTML = `<p class="empty">No songs found.</p>`;
        return;
    }
    list.forEach(song => {
        const index = songs.indexOf(song);
        container.innerHTML += `
            <div class="track">
                <div class="art" style="width:42px;height:42px;font-size:18px;margin:0;flex-shrink:0">♫</div>
                <div class="track-info">
                    <strong>${escapeHTML(song.title)}</strong>
                    <p>${escapeHTML(song.artist)}</p>
                </div>
                <button onclick="toggleLike(${index})">${liked.includes(index) ? "♥" : "♡"}</button>
                <button onclick="playSong(${index})">▶</button>
                <button onclick="addToPlaylist(${index})">+</button>
            </div>
        `;
    });
}

function showSearch() {
    document.getElementById("content").innerHTML = `
        <h1>Search</h1>
        <p class="empty">Search your personal music library above.</p>
        <div id="results"></div>
    `;
}

function searchMusic() {
    const query = document.getElementById("search").value.toLowerCase();
    const results = songs.filter(song =>
        song.title.toLowerCase().includes(query) || song.artist.toLowerCase().includes(query)
    );
    document.getElementById("content").innerHTML = `<h1>Search results</h1><div id="results"></div>`;
    renderSongs(results, "results");
}

function likedSongs() {
    document.getElementById("content").innerHTML = `<h1>♥ Liked Songs</h1><div id="likedList"></div>`;
    renderSongs(liked.map(i => songs[i]).filter(Boolean), "likedList");
}

function toggleLike(index) {
    if (liked.includes(index)) liked = liked.filter(i => i !== index);
    else liked.push(index);
    library();
}

function createPlaylist() {
    const name = prompt("Enter your playlist name:");
    if (!name || !name.trim()) return;
    if (playlists[name]) { alert("Playlist already exists!"); return; }
    playlists[name] = [];
    updatePlaylistNames();
    showPlaylist(name);
}

function addToPlaylist(index) {
    const names = Object.keys(playlists);
    if (!names.length) { alert("Create a playlist first!"); return; }
    const name = prompt("Enter playlist name:\n" + names.join("\n"));
    if (playlists[name]) { playlists[name].push(index); alert("Song added!"); }
    else if (name) { alert("Playlist not found."); }
}

function updatePlaylistNames() {
    const container = document.getElementById("playlistNames");
    container.innerHTML = "";
    Object.keys(playlists).forEach(name => {
        const button = document.createElement("button");
        button.textContent = "♫ " + name;
        button.style.cssText = "display:block;width:100%;background:transparent;color:#aaa;border:none;padding:8px 4px;cursor:pointer;font-size:11px;overflow:hidden;text-overflow:ellipsis;";
        button.onclick = () => showPlaylist(name);
        container.appendChild(button);
    });
}

function showPlaylist(name) {
    document.getElementById("content").innerHTML = `
        <h1>${escapeHTML(name)}</h1>
        <button class="green" id="playPlBtn">▶ Play playlist</button>
        <div id="playlistSongs" style="margin-top:15px"></div>
    `;
    document.getElementById("playPlBtn").onclick = () => playPlaylist(name);
    renderSongs(playlists[name].map(i => songs[i]).filter(Boolean), "playlistSongs");
}

function playPlaylist(name) {
    queue = playlists[name].slice();
    if (queue.length) playSong(queue[0]);
}

function playSong(index) {
    if (!songs[index]) return;
    currentIndex = index;
    audio.src = songs[index].file;
    audio.play();
    document.getElementById("songTitle").textContent = songs[index].title;
    document.getElementById("songArtist").textContent = songs[index].artist;
    document.getElementById("play").textContent = "Ⅱ";
}

function togglePlay() {
    if (!audio.src) { if (songs.length) playSong(0); return; }
    if (audio.paused) { audio.play(); document.getElementById("play").textContent = "Ⅱ"; }
    else { audio.pause(); document.getElementById("play").textContent = "▶"; }
}

function nextSong() {
    if (!songs.length) return;
    currentIndex = shuffled ? Math.floor(Math.random() * songs.length) : (currentIndex + 1) % songs.length;
    playSong(currentIndex);
}

function previousSong() {
    if (!songs.length) return;
    if (audio.currentTime > 3) { audio.currentTime = 0; return; }
    currentIndex = (currentIndex - 1 + songs.length) % songs.length;
    playSong(currentIndex);
}

function shuffleSongs() { shuffled = !shuffled; alert(shuffled ? "Shuffle enabled" : "Shuffle disabled"); }
function repeatSong() { repeated = !repeated; audio.loop = repeated; }
function seekMusic() { if (audio.duration) audio.currentTime = (document.getElementById("seek").value / 100) * audio.duration; }

function formatTime(seconds) {
    if (!Number.isFinite(seconds)) return "0:00";
    return Math.floor(seconds / 60) + ":" + String(Math.floor(seconds % 60)).padStart(2, "0");
}

audio.addEventListener("timeupdate", () => {
    if (!audio.duration) return;
    document.getElementById("seek").value = (audio.currentTime / audio.duration) * 100;
    document.getElementById("currentTime").textContent = formatTime(audio.currentTime);
});
audio.addEventListener("loadedmetadata", () => { document.getElementById("duration").textContent = formatTime(audio.duration); });
audio.addEventListener("ended", () => { if (!repeated) nextSong(); });
home();
</script>
</body>
</html>"""


def build(shell):
    root = QWidget()
    root.setStyleSheet("background:#090909;")
    lay = QVBoxLayout(root)
    lay.setContentsMargins(0, 0, 0, 0)

    view = QWebEngineView(root)
    view.settings().setAttribute(
        QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True
    )
    view.setHtml(HTML_CONTENT)
    lay.addWidget(view)
    return root
