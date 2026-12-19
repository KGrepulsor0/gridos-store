
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MUSE | Music Player</title>

<style>
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    background: #090909;
    color: white;
    font-family: Arial, sans-serif;
    overflow: hidden;
}

.app {
    display: grid;
    grid-template-columns: 240px 1fr;
    height: calc(100vh - 90px);
    gap: 8px;
    padding: 8px;
}

.sidebar {
    background: #121212;
    border-radius: 12px;
    padding: 25px 15px;
}

.logo {
    color: #1ed760;
    font-size: 30px;
    font-weight: bold;
    margin-bottom: 35px;
}

.nav button {
    display: block;
    width: 100%;
    padding: 15px;
    margin: 5px 0;
    border: none;
    background: transparent;
    color: #aaa;
    text-align: left;
    font-size: 15px;
    cursor: pointer;
    border-radius: 6px;
}

.nav button:hover {
    background: #282828;
    color: white;
}

.main {
    background: linear-gradient(#252525, #121212 300px);
    border-radius: 12px;
    padding: 30px;
    overflow-y: auto;
}

.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 35px;
    gap: 15px;
}

.topbar input {
    background: #242424;
    border: none;
    border-radius: 25px;
    padding: 13px 20px;
    color: white;
    width: 300px;
    outline: none;
}

h1 {
    font-size: 34px;
    margin-bottom: 20px;
}

h2 {
    margin: 25px 0 15px;
}

button {
    cursor: pointer;
}

.green {
    background: #1ed760;
    color: black;
    border: none;
    border-radius: 25px;
    padding: 12px 22px;
    font-weight: bold;
}

.green:hover {
    background: #42ed7c;
}

.cards {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
    gap: 15px;
}

.card {
    background: #181818;
    padding: 15px;
    border-radius: 9px;
    transition: .2s;
    cursor: pointer;
}

.card:hover {
    background: #292929;
}

.art {
    height: 145px;
    border-radius: 7px;
    background: linear-gradient(135deg, #5932a8, #1ed760);
    display: grid;
    place-items: center;
    font-size: 55px;
    margin-bottom: 12px;
}

.card p {
    color: #aaa;
    font-size: 13px;
    margin-top: 7px;
}

.track {
    display: flex;
    align-items: center;
    gap: 15px;
    padding: 12px;
    border-radius: 7px;
}

.track:hover {
    background: #292929;
}

.track-info {
    flex: 1;
    min-width: 0;
}

.track-info p {
    color: #aaa;
    margin-top: 5px;
    font-size: 13px;
}

.track button {
    background: transparent;
    border: none;
    color: white;
    font-size: 20px;
}

.track button:hover {
    color: #1ed760;
}

.player {
    height: 90px;
    background: #080808;
    border-top: 1px solid #292929;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 25px;
    gap: 15px;
}

.now-playing {
    width: 25%;
    min-width: 100px;
}

.now-playing p {
    color: #999;
    font-size: 12px;
    margin-top: 5px;
}

.controls {
    text-align: center;
    flex: 1;
}

.controls button {
    background: transparent;
    border: none;
    color: white;
    font-size: 20px;
    margin: 0 9px;
}

.controls button:hover {
    color: #1ed760;
}

#play {
    background: white;
    color: black;
    border-radius: 50%;
    width: 38px;
    height: 38px;
}

#play:hover {
    background: #1ed760;
}

.progress {
    display: flex;
    align-items: center;
    gap: 10px;
    justify-content: center;
    margin-top: 8px;
}

input[type=range] {
    accent-color: #1ed760;
    cursor: pointer;
}

#seek {
    width: 55%;
}

.volume {
    width: 20%;
    text-align: right;
}

.volume input {
    width: 90px;
}

#upload {
    display: none;
}

.empty {
    color: #999;
    padding: 20px 0;
}

@media(max-width:700px) {
    .app {
        grid-template-columns: 75px 1fr;
    }

    .sidebar {
        padding: 15px 5px;
    }

    .logo {
        font-size: 17px;
    }

    .nav button {
        font-size: 11px;
        padding: 12px 4px;
        text-align: center;
    }

    .main {
        padding: 15px;
    }

    .topbar input {
        width: 160px;
    }

    .player {
        padding: 8px;
    }

    .volume {
        display: none;
    }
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
            <button onclick="library()">▤ Your Library</button>
            <button onclick="likedSongs()">♥ Liked Songs</button>
            <button onclick="createPlaylist()">＋ Create Playlist</button>
            <button onclick="uploadMusic()">＋ Add Music</button>
        </div>

        <hr style="border-color:#333;margin:20px 0">

        <h3 style="font-size:13px;color:#aaa">YOUR PLAYLISTS</h3>
        <div id="playlistNames"></div>

    </aside>

    <main class="main">

        <div class="topbar">

            <div>
                <button onclick="home()">‹</button>
                <button onclick="home()">›</button>
            </div>

            <input
                type="text"
                id="search"
                placeholder="Search songs or artists..."
                oninput="searchMusic()"
            >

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

            <input
                type="range"
                id="seek"
                min="0"
                max="100"
                value="0"
                oninput="seekMusic()"
            >

            <span id="duration">0:00</span>

        </div>

    </div>

    <div class="volume">
        🔊
        <input
            type="range"
            min="0"
            max="1"
            step="0.01"
            value="0.7"
            oninput="audio.volume=this.value"
        >
    </div>

</div>

<input
    type="file"
    id="fileInput"
    accept="audio/*"
    multiple
    onchange="addMusic(this.files)"
>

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

        <p style="color:#aaa">
            Welcome to your personal music world.
        </p>

        <br>

        <button class="green" onclick="uploadMusic()">
            + Add your music
        </button>

        <h2>Your music</h2>

        <div class="cards" id="homeCards"></div>
    `;

    const cards = document.getElementById("homeCards");

    if (!songs.length) {
        cards.innerHTML = `
            <p class="empty">
                Your library is empty. Add some music to begin!
            </p>
        `;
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
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

function uploadMusic() {
    document.getElementById("fileInput").click();
}

function addMusic(files) {

    Array.from(files).forEach(file => {

        if (!file.type.startsWith("audio/")) return;

        const title = file.name.replace(/\.[^/.]+$/, "");

        songs.push({
            title: title,
            artist: "Local artist",
            file: URL.createObjectURL(file)
        });

    });

    library();
}

function library() {

    document.getElementById("content").innerHTML = `
        <h1>Your Library</h1>

        <button class="green" onclick="uploadMusic()">
            + Add Music
        </button>

        <div id="songList" style="margin-top:25px"></div>
    `;

    renderSongs(songs, "songList");
}

function renderSongs(list, elementId) {

    const container = document.getElementById(elementId);

    if (!list.length) {
        container.innerHTML = `
            <p class="empty">No songs found.</p>
        `;
        return;
    }

    list.forEach(song => {

        const index = songs.indexOf(song);

        container.innerHTML += `
            <div class="track">

                <div class="art"
                    style="width:48px;height:48px;
                    font-size:22px;margin:0">
                    ♫
                </div>

                <div class="track-info">
                    <strong>${escapeHTML(song.title)}</strong>
                    <p>${escapeHTML(song.artist)}</p>
                </div>

                <button onclick="toggleLike(${index})">
                    ${liked.includes(index) ? "♥" : "♡"}
                </button>

                <button onclick="playSong(${index})">
                    ▶
                </button>

                <button onclick="addToPlaylist(${index})">
                    +
                </button>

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
        song.title.toLowerCase().includes(query) ||
        song.artist.toLowerCase().includes(query)
    );

    const container = document.getElementById("content");

    container.innerHTML = `
        <h1>Search results</h1>
        <div id="results"></div>
    `;

    renderSongs(results, "results");
}

function likedSongs() {

    document.getElementById("content").innerHTML = `
        <h1>♥ Liked Songs</h1>
        <div id="likedList"></div>
    `;

    renderSongs(
        liked.map(i => songs[i]).filter(Boolean),
        "likedList"
    );

}

function toggleLike(index) {

    if (liked.includes(index)) {
        liked = liked.filter(i => i !== index);
    } else {
        liked.push(index);
    }

    library();
}

function createPlaylist() {

    const name = prompt("Enter your playlist name:");

    if (!name || !name.trim()) return;

    if (playlists[name]) {
        alert("Playlist already exists!");
        return;
    }

    playlists[name] = [];

    updatePlaylistNames();
    showPlaylist(name);
}

function addToPlaylist(index) {

    const names = Object.keys(playlists);

    if (!names.length) {
        alert("Create a playlist first!");
        return;
    }

    const name = prompt(
        "Enter playlist name:\n" + names.join("\n")
    );

    if (playlists[name]) {
        playlists[name].push(index);
        alert("Song added!");
    } else if (name) {
        alert("Playlist not found.");
    }

}

function updatePlaylistNames() {

    const container = document.getElementById("playlistNames");

    container.innerHTML = "";

    Object.keys(playlists).forEach(name => {

        const button = document.createElement("button");

        button.textContent = "♫ " + name;

        button.style.cssText =
            "display:block;background:transparent;color:#aaa;" +
            "border:none;padding:12px;cursor:pointer;";

        button.onclick = () => showPlaylist(name);

        container.appendChild(button);

    });

}

function showPlaylist(name) {

    document.getElementById("content").innerHTML = `
        <h1>${escapeHTML(name)}</h1>
        <button class="green" onclick="playPlaylist('${name}')">
            ▶ Play playlist
        </button>
        <div id="playlistSongs"></div>
    `;

    renderSongs(
        playlists[name].map(i => songs[i]).filter(Boolean),
        "playlistSongs"
    );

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

    document.getElementById("songTitle").textContent =
        songs[index].title;

    document.getElementById("songArtist").textContent =
        songs[index].artist;

    document.getElementById("play").textContent = "Ⅱ";

}

function togglePlay() {

    if (!audio.src) {
        if (songs.length) playSong(0);
        return;
    }

    if (audio.paused) {
        audio.play();
        document.getElementById("play").textContent = "Ⅱ";
    } else {
        audio.pause();
        document.getElementById("play").textContent = "▶";
    }

}

function nextSong() {

    if (!songs.length) return;

    if (shuffled) {
        currentIndex = Math.floor(Math.random() * songs.length);
    } else {
        currentIndex = (currentIndex + 1) % songs.length;
    }

    playSong(currentIndex);

}

function previousSong() {

    if (!songs.length) return;

    if (audio.currentTime > 3) {
        audio.currentTime = 0;
        return;
    }

    currentIndex =
        (currentIndex - 1 + songs.length) % songs.length;

    playSong(currentIndex);

}

function shuffleSongs() {

    shuffled = !shuffled;

    alert(shuffled ? "Shuffle enabled" : "Shuffle disabled");

}

function repeatSong() {

    repeated = !repeated;

    audio.loop = repeated;

}

function seekMusic() {

    if (audio.duration) {

        audio.currentTime =
            (document.getElementById("seek").value / 100)
            * audio.duration;

    }

}

function formatTime(seconds) {

    if (!Number.isFinite(seconds)) return "0:00";

    const minutes = Math.floor(seconds / 60);

    const remaining = Math.floor(seconds % 60);

    return minutes + ":" + String(remaining).padStart(2, "0");

}

audio.addEventListener("timeupdate", () => {

    if (!audio.duration) return;

    document.getElementById("seek").value =
        (audio.currentTime / audio.duration) * 100;

    document.getElementById("currentTime").textContent =
        formatTime(audio.currentTime);

});

audio.addEventListener("loadedmetadata", () => {

    document.getElementById("duration").textContent =
        formatTime(audio.duration);

});

audio.addEventListener("ended", () => {

    if (!repeated) nextSong();

});

home();

</script>

</body>
</html>
