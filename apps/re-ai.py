from PyQt6.QtWidgets import QVBoxLayout, QWidget
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl

APP_META = {
    "id": "reai",
    "name": "RE:AI",
    "sub": "RE:ARA Assistant",
    "version": "1.2",
    "category": "Productivity",
    "author": "RE:ARA",
    "icon": "notes",
    "order": 17,
    "description": "RE:AI Assistant for Project RE:ARA powered by the Gemini API with automatic model fallback.",
}

HTML_CODE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>RE:AI | RE:ARA</title>

<style>
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
    font-family: Arial, sans-serif;
}

body {
    background: #090812;
    color: white;
    height: 100vh;
}

.app {
    display: flex;
    height: 100vh;
}

/* SIDEBAR */

.sidebar {
    width: 260px;
    background: #11101d;
    padding: 22px;
    display: flex;
    flex-direction: column;
    border-right: 1px solid #29263b;
}

.logo {
    font-size: 27px;
    font-weight: bold;
    color: #a78bfa;
    margin-bottom: 5px;
}

.brand {
    font-size: 11px;
    color: #77738e;
    letter-spacing: 3px;
    margin-bottom: 35px;
}

.new-chat {
    padding: 14px;
    background: #29223f;
    color: white;
    border: 1px solid #7051b8;
    border-radius: 12px;
    cursor: pointer;
    font-size: 14px;
    text-align: left;
}

.new-chat:hover {
    background: #44316b;
}

.sidebar-title {
    color: #77738e;
    font-size: 11px;
    letter-spacing: 2px;
    margin: 30px 0 15px;
}

.history {
    color: #c4bfd7;
    font-size: 13px;
    line-height: 2;
}

.sidebar-bottom {
    margin-top: auto;
    color: #77738e;
    font-size: 12px;
    line-height: 2;
}

/* MAIN */

.main {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
}

.topbar {
    height: 75px;
    border-bottom: 1px solid #29263b;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 25px;
    background: #0d0b17;
}

.topbar h2 {
    font-size: 17px;
    font-weight: 500;
}

.status {
    background: transparent;
    color: #a78bfa;
    font-size: 12px;
    border: 1px solid #514078;
    padding: 8px 12px;
    border-radius: 20px;
    cursor: pointer;
}

.status:hover {
    background: #29223f;
}

/* CHAT AREA */

.chat-area {
    flex: 1;
    overflow-y: auto;
    padding: 30px 15px;
}

.content {
    max-width: 780px;
    margin: auto;
}

.welcome {
    text-align: center;
    margin: 55px 0 35px;
}

.ai-icon {
    width: 75px;
    height: 75px;
    margin: auto auto 20px;
    border-radius: 24px;
    background: linear-gradient(135deg, #7c3aed, #c084fc);
    display: grid;
    place-items: center;
    font-size: 35px;
    box-shadow: 0 0 35px #7c3aed55;
}

.welcome h1 {
    font-size: 34px;
    margin-bottom: 12px;
}

.welcome h1 span {
    color: #a78bfa;
}

.welcome p {
    color: #928da6;
    font-size: 14px;
    line-height: 1.6;
}

/* SUGGESTIONS */

.suggestions {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin: 30px 0;
}

.suggestion {
    background: #171426;
    border: 1px solid #302a47;
    border-radius: 13px;
    padding: 17px;
    text-align: left;
    color: white;
    cursor: pointer;
    transition: 0.2s;
}

.suggestion:hover {
    background: #29203f;
    border-color: #a78bfa;
}

.suggestion strong {
    display: block;
    margin-bottom: 7px;
    font-size: 14px;
}

.suggestion small {
    color: #9690aa;
    font-size: 12px;
}

/* MESSAGES */

.message {
    display: flex;
    gap: 12px;
    margin: 22px 0;
    align-items: flex-start;
}

.message.user {
    flex-direction: row-reverse;
}

.avatar {
    min-width: 36px;
    height: 36px;
    border-radius: 12px;
    display: grid;
    place-items: center;
    background: #30264b;
    color: #c4a8ff;
    font-size: 17px;
}

.user .avatar {
    background: #44316b;
    color: white;
}

.bubble {
    max-width: 80%;
    background: #171426;
    border: 1px solid #302a47;
    padding: 14px 17px;
    border-radius: 14px;
    font-size: 14px;
    line-height: 1.7;
    color: #e5e0f1;
    overflow-wrap: anywhere;
    white-space: pre-wrap;
}

.user .bubble {
    background: #352650;
    border-color: #554076;
}

/* INPUT */

.input-section {
    padding: 15px 20px 22px;
    background: #0d0b17;
    border-top: 1px solid #29263b;
}

.input-box {
    max-width: 780px;
    margin: auto;
    display: flex;
    align-items: center;
    gap: 10px;
    background: #171426;
    border: 1px solid #45365e;
    border-radius: 16px;
    padding: 8px 10px 8px 17px;
}

.input-box input {
    flex: 1;
    min-width: 0;
    background: transparent;
    border: none;
    outline: none;
    color: white;
    font-size: 14px;
    padding: 12px 0;
}

.input-box input::placeholder {
    color: #77738e;
}

.send {
    border: none;
    background: #8b5cf6;
    color: white;
    border-radius: 11px;
    width: 43px;
    height: 43px;
    font-size: 20px;
    cursor: pointer;
}

.send:hover {
    background: #a78bfa;
}

.footer-note {
    text-align: center;
    color: #68627c;
    font-size: 10px;
    margin-top: 12px;
}

/* MOBILE */

@media(max-width: 650px) {
    .sidebar {
        display: none;
    }

    .topbar {
        padding: 0 15px;
    }

    .welcome {
        margin-top: 35px;
    }

    .welcome h1 {
        font-size: 28px;
    }

    .suggestions {
        grid-template-columns: 1fr;
    }

    .chat-area {
        padding: 15px 12px;
    }

    .bubble {
        max-width: 88%;
    }
}
</style>
</head>

<body>

<div class="app">

    <!-- SIDEBAR -->

    <aside class="sidebar">

        <div class="logo">RE:AI ✦</div>
        <div class="brand">POWERED BY RE:ARA</div>

        <button class="new-chat" onclick="newChat()">
            + New conversation
        </button>

        <div class="sidebar-title">YOUR WORKSPACE</div>

        <div class="history">
            <div>✦ Recent conversation</div>
            <div>◈ Creative ideas</div>
            <div>◇ Learning space</div>
        </div>

        <div class="sidebar-bottom">
            RE:ARA ECOSYSTEM<br>
            Version 1.2.0<br>
            THINK. CREATE. CONNECT.
        </div>

    </aside>

    <!-- MAIN CONTENT -->

    <main class="main">

        <header class="topbar">
            <h2>RE:AI Assistant</h2>
            <button class="status" onclick="setApiKey()">✦ SET API KEY</button>
        </header>

        <section class="chat-area" id="chatArea">

            <div class="content" id="content">

                <div class="welcome" id="welcome">

                    <div class="ai-icon">✦</div>

                    <h1>Meet <span>RE:AI</span></h1>

                    <p>
                        Your ideas deserve intelligence.<br>
                        What would you like to explore today?
                    </p>

                </div>

                <div class="suggestions" id="suggestions">

                    <button class="suggestion"
                    onclick="ask('Give me creative invention ideas')">
                        <strong>✧ Explore ideas</strong>
                        <small>Discover something new</small>
                    </button>

                    <button class="suggestion"
                    onclick="ask('Teach me something interesting')">
                        <strong>◈ Learn something</strong>
                        <small>Expand your knowledge</small>
                    </button>

                    <button class="suggestion"
                    onclick="ask('Help me with Project RE:ARA')">
                        <strong>⌘ RE:ARA projects</strong>
                        <small>Build and invent</small>
                    </button>

                    <button class="suggestion"
                    onclick="ask('Tell me a fun science fact')">
                        <strong>✦ Science facts</strong>
                        <small>Discover the universe</small>
                    </button>

                </div>

            </div>

        </section>

        <!-- MESSAGE INPUT -->

        <div class="input-section">

            <div class="input-box">

                <input
                    type="text"
                    id="userInput"
                    placeholder="Ask RE:AI anything..."
                    autocomplete="off"
                >

                <button class="send" onclick="sendMessage()">
                    ➤
                </button>

            </div>

            <div class="footer-note">
                RE:AI • Powered by Gemini API • Built for Project RE:ARA
            </div>

        </div>

    </main>

</div>

<script>
const MODELS = ["gemini-4-hydrogen", "gemini-3.8-flash", "gemini-3.5-flash-lite"];

// CHAT STORAGE
let messages = [];
try {
    messages = JSON.parse(localStorage.getItem("reai_messages") || "[]");
    if (!Array.isArray(messages)) messages = [];
} catch (error) {
    messages = [];
}

function getApiKey() {
    return localStorage.getItem("reai_gemini_key") || "";
}

function setApiKey() {
    const current = getApiKey();
    const entered = prompt(
        "Paste your Gemini API key from aistudio.google.com/api-keys:",
        current
    );
    if (entered !== null) {
        localStorage.setItem("reai_gemini_key", entered.trim());
        updateStatusBadge();
    }
}

function updateStatusBadge() {
    const badge = document.querySelector(".status");
    if (!badge) return;
    badge.textContent = getApiKey() ? "✦ GEMINI ONLINE" : "✦ SET API KEY";
}

function saveChat() {
    localStorage.setItem("reai_messages", JSON.stringify(messages));
}

function addMessage(text, type) {
    messages.push({ text: text, type: type });
    saveChat();
    displayMessages();
}

function displayMessages() {
    const content = document.getElementById("content");
    content.innerHTML = "";

    messages.forEach(message => {
        const row = document.createElement("div");
        row.className = "message " + message.type;

        const avatar = document.createElement("div");
        avatar.className = "avatar";
        avatar.textContent = message.type === "user" ? "U" : "✦";

        const bubble = document.createElement("div");
        bubble.className = "bubble";
        bubble.textContent = message.text;

        row.appendChild(avatar);
        row.appendChild(bubble);
        content.appendChild(row);
    });

    const area = document.getElementById("chatArea");
    area.scrollTop = area.scrollHeight;
}

// CALL GEMINI INTERACTIONS API WITH AUTO-FALLBACK
async function getResponse(question) {
    const apiKey = getApiKey();
    if (!apiKey) {
        return "Tap '✦ SET API KEY' in the top right and paste your Gemini API key from aistudio.google.com/api-keys.";
    }

    let lastError = "";

    for (const model of MODELS) {
        try {
            const res = await fetch(
                "https://generativelanguage.googleapis.com/v1beta/interactions",
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "x-goog-api-key": apiKey
                    },
                    body: JSON.stringify({
                        model: model,
                        input: `You are RE:AI, a concise, helpful assistant inside GridOS for Project RE:ARA.\n\nUser: ${question}`
                    })
                }
            );

            const data = await res.json();

            if (res.status === 503) {
                lastError = `${model} is busy (503)`;
                continue;
            }

            if (!res.ok) {
                return `API Error (${res.status}): ${data.error?.message || res.statusText}`;
            }

            const modelStep = (data.steps || [])
                .slice()
                .reverse()
                .find(s => s.type === "model_output");

            const text =
                modelStep?.content?.find(c => c.type === "text")?.text ||
                data.output_text ||
                data.outputs?.[data.outputs.length - 1]?.text ||
                data.output?.[0]?.content?.[0]?.text ||
                data.candidates?.[0]?.content?.parts?.[0]?.text;

            return text || JSON.stringify(data, null, 2);

        } catch (error) {
            return `Connection error: ${error.message}`;
        }
    }

    return `All models are temporarily busy (${lastError}). Please try again in a moment.`;
}

// SEND MESSAGE
async function sendMessage() {
    const input = document.getElementById("userInput");
    const text = input.value.trim();
    if (!text) return;

    addMessage(text, "user");
    input.value = "";

    addMessage("Thinking…", "ai");
    const response = await getResponse(text);

    messages[messages.length - 1].text = response;
    saveChat();
    displayMessages();
}

function ask(question) {
    document.getElementById("userInput").value = question;
    sendMessage();
}

document.getElementById("userInput").addEventListener("keydown", function(event) {
    if (event.key === "Enter") sendMessage();
});

function newChat() {
    messages = [];
    saveChat();
    document.getElementById("content").innerHTML = `
        <div class="welcome">
            <div class="ai-icon">✦</div>
            <h1>Meet <span>RE:AI</span></h1>
            <p>Your ideas deserve intelligence.<br>
            What would you like to explore today?</p>
        </div>

        <div class="suggestions">
            <button class="suggestion" onclick="ask('Give me creative invention ideas')">
                <strong>✧ Explore ideas</strong>
                <small>Discover something new</small>
            </button>
            <button class="suggestion" onclick="ask('Teach me something interesting')">
                <strong>◈ Learn something</strong>
                <small>Expand your knowledge</small>
            </button>
            <button class="suggestion" onclick="ask('Help me with Project RE:ARA')">
                <strong>⌘ RE:ARA projects</strong>
                <small>Build and invent</small>
            </button>
            <button class="suggestion" onclick="ask('Tell me a fun science fact')">
                <strong>✦ Science facts</strong>
                <small>Discover the universe</small>
            </button>
        </div>
    `;
}

updateStatusBadge();
if (messages.length > 0) {
    displayMessages();
}
</script>

</body>
</html>
"""


def build(shell):
    root = QWidget()
    lay = QVBoxLayout(root)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(0)

    view = QWebEngineView(root)
    view.setHtml(HTML_CODE, QUrl("https://reai.local/"))
    lay.addWidget(view)

    return root
