from PyQt6.QtWidgets import QVBoxLayout, QWidget
from PyQt6.QtWebEngineWidgets import QWebEngineView

APP_META = {
    "id": "rechat",
    "name": "RE:CHAT",
    "sub": "Messaging App",
    "icon": "notes",
    "order": 15,
}

HTML_CODE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>RE:CHAT</title>

<style>
* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    font-family: Arial, sans-serif;
}

body {
    background: #111b21;
    color: white;
    height: 100vh;
}

.app {
    display: flex;
    height: 100vh;
    max-width: 1200px;
    margin: auto;
    background: #202c33;
}

.sidebar {
    width: 340px;
    border-right: 1px solid #39454c;
    display: flex;
    flex-direction: column;
}

.header {
    background: #008069;
    padding: 20px;
    font-size: 24px;
    font-weight: bold;
}

.search {
    margin: 12px;
    padding: 12px;
    border: none;
    border-radius: 8px;
    background: #37434b;
    color: white;
    outline: none;
}

.contact {
    padding: 17px;
    border-bottom: 1px solid #37434b;
    cursor: pointer;
    display: flex;
    gap: 13px;
    align-items: center;
}

.contact:hover {
    background: #37434b;
}

.avatar {
    width: 45px;
    height: 45px;
    background: #008069;
    border-radius: 50%;
    display: grid;
    place-items: center;
    font-size: 20px;
}

.contact-info {
    flex: 1;
}

.contact-info h3 {
    font-size: 16px;
    margin-bottom: 5px;
}

.contact-info p {
    color: #aebac1;
    font-size: 12px;
}

.chat {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
    background: #0b141a;
}

.chat-header {
    background: #202c33;
    padding: 17px;
    display: flex;
    align-items: center;
    gap: 12px;
}

.chat-header h3 {
    font-size: 17px;
}

.chat-header p {
    color: #aebac1;
    font-size: 12px;
    margin-top: 4px;
}

.messages {
    flex: 1;
    overflow-y: auto;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    background-color: #0b141a;
}

.message {
    padding: 11px 14px;
    border-radius: 9px;
    max-width: 75%;
    font-size: 14px;
    line-height: 1.5;
    overflow-wrap: anywhere;
}

.sent {
    align-self: flex-end;
    background: #005c4b;
}

.received {
    align-self: flex-start;
    background: #202c33;
}

.time {
    display: block;
    text-align: right;
    color: #b6c6c0;
    font-size: 10px;
    margin-top: 5px;
}

.input-area {
    display: flex;
    gap: 10px;
    padding: 13px;
    background: #202c33;
}

.input-area input {
    flex: 1;
    min-width: 0;
    padding: 14px;
    border: none;
    border-radius: 25px;
    background: #37434b;
    color: white;
    outline: none;
}

button {
    border: none;
    cursor: pointer;
    background: #00a884;
    color: white;
    padding: 12px 17px;
    border-radius: 25px;
    font-weight: bold;
}

button:hover {
    background: #008f70;
}

.welcome {
    flex: 1;
    display: grid;
    place-items: center;
    text-align: center;
    color: #aebac1;
    padding: 20px;
}

.welcome h1 {
    color: #00a884;
    margin-bottom: 10px;
}

@media(max-width: 650px) {
    .app {
        height: 100dvh;
    }

    .sidebar {
        width: 110px;
    }

    .header {
        font-size: 17px;
        padding: 16px 5px;
        text-align: center;
    }

    .search {
        margin: 5px;
        width: calc(100% - 10px);
        font-size: 11px;
    }

    .contact {
        padding: 12px 5px;
        flex-direction: column;
        text-align: center;
        gap: 5px;
    }

    .contact-info h3 {
        font-size: 11px;
    }

    .contact-info p {
        font-size: 9px;
    }
}
</style>
</head>

<body>

<div class="app">

    <div class="sidebar">

        <div class="header">RE:CHAT</div>

        <input
            class="search"
            id="search"
            placeholder="Search chats..."
            oninput="searchChats()"
        >

        <div id="contacts">

            <div class="contact" onclick="openChat('Alex')">
                <div class="avatar">A</div>
                <div class="contact-info">
                    <h3>Alex</h3>
                    <p>Hey! What's up?</p>
                </div>
            </div>

            <div class="contact" onclick="openChat('Sam')">
                <div class="avatar">S</div>
                <div class="contact-info">
                    <h3>Sam</h3>
                    <p>See you tomorrow!</p>
                </div>
            </div>

            <div class="contact" onclick="openChat('Team RE:ARA')">
                <div class="avatar">R</div>
                <div class="contact-info">
                    <h3>Team RE:ARA</h3>
                    <p>Project discussion</p>
                </div>
            </div>

            <div class="contact" onclick="openChat('Jordan')">
                <div class="avatar">J</div>
                <div class="contact-info">
                    <h3>Jordan</h3>
                    <p>Sent a photo</p>
                </div>
            </div>

        </div>
    </div>

    <div class="chat" id="chat">

        <div class="welcome">
            <div>
                <h1>RE:CHAT</h1>
                <p>Select a conversation to start chatting.</p>
                <p>Your RE:ARA communication space.</p>
            </div>
        </div>

    </div>

</div>

<script>

let currentChat = "";
let conversations = {};

function openChat(name) {

    currentChat = name;

    if (!conversations[name]) {
        conversations[name] = [
            {
                text: "Hey! Welcome to RE:CHAT 👋",
                type: "received",
                time: "Now"
            }
        ];
    }

    document.getElementById("chat").innerHTML = `
        <div class="chat-header">
            <div class="avatar">${name.charAt(0)}</div>
            <div>
                <h3>${name}</h3>
                <p>RE:CHAT conversation</p>
            </div>
        </div>

        <div class="messages" id="messages"></div>

        <div class="input-area">
            <input
                id="messageInput"
                placeholder="Type a message..."
                onkeydown="if(event.key==='Enter') sendMessage()"
            >
            <button onclick="sendMessage()">SEND ➤</button>
        </div>
    `;

    renderMessages();
}

function renderMessages() {

    const box = document.getElementById("messages");

    if (!box) return;

    box.innerHTML = "";

    conversations[currentChat].forEach(msg => {

        let bubble = document.createElement("div");

        bubble.className = "message " + msg.type;

        let content = document.createElement("span");
        content.textContent = msg.text;

        let time = document.createElement("span");
        time.className = "time";
        time.textContent = msg.time;

        bubble.appendChild(content);
        bubble.appendChild(time);

        box.appendChild(bubble);

    });

    box.scrollTop = box.scrollHeight;
}

function sendMessage() {

    const input = document.getElementById("messageInput");

    if (!input || !input.value.trim() || !currentChat) return;

    conversations[currentChat].push({
        text: input.value.trim(),
        type: "sent",
        time: new Date().toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit"
        })
    });

    input.value = "";

    renderMessages();
}

function searchChats() {

    let value = document.getElementById("search")
        .value.toLowerCase();

    document.querySelectorAll(".contact").forEach(contact => {

        contact.style.display =
            contact.textContent.toLowerCase().includes(value)
            ? "flex"
            : "none";

    });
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
    view.setHtml(HTML_CODE)
    lay.addWidget(view)

    return root
