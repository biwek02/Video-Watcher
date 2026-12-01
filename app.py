
from flask import Flask
import os

app = Flask(__name__)

@app.route("/")
def home():
    return r"""
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Video Watcher</title>
<style>
body {
    background: #111827;
    color: white;
    font-family: Arial, sans-serif;
    padding: 25px;
}
.panel {
    background: #1e293b;
    padding: 25px;
    border-radius: 15px;
    max-width: 950px;
    margin: auto;
}
textarea {
    width: 100%;
    height: 100px;
    box-sizing: border-box;
    padding: 10px;
}
button {
    background: #2563eb;
    color: white;
    padding: 12px;
    border: none;
    border-radius: 7px;
    margin: 5px;
    cursor: pointer;
}
iframe {
    width: 100%;
    height: 480px;
    border: none;
}
</style>
</head>
<body>

<div class="panel">
<h1>Video Watcher</h1>
<h2>YouTube & TikTok Creator Review</h2>

<textarea id="links"
placeholder="Paste one video link per line"></textarea>

<p>
<label>
<input type="checkbox" id="shuffle"> Shuffle
</label>
</p>

<button onclick="loadLinks()">Load links</button>
<button onclick="previous()">Previous</button>
<button onclick="next()">Next</button>
<button onclick="showVideo()">Replay</button>
<button onclick="closePlayer()">Stop</button>
<button onclick="review()">Mark reviewed</button>
<button onclick="resetCounter()">Reset counter</button>

<p id="status">No videos loaded</p>
<p>Completed reviews: <span id="counter">0</span></p>

<div id="player"></div>
</div>

<script>
let queue = [];
let current = 0;
let count = 0;

function parseLink(link) {
    try {
        const url = new URL(link);
        const host = url.hostname.toLowerCase();
        let id = "";

        if (host === "youtu.be") {
            id = url.pathname.split("/")[1];
        } else if (
            ["youtube.com", "www.youtube.com",
             "m.youtube.com"].includes(host)
        ) {
            id = url.searchParams.get("v") ||
                 url.pathname.match(
                     /^\/(?:shorts|embed)\/([^/]+)/
                 )?.[1];
        }

        if (id && /^[A-Za-z0-9_-]{11}$/.test(id)) {
            return "https://www.youtube.com/embed/" + id;
        }

        if (
            host === "tiktok.com" ||
            host === "www.tiktok.com"
        ) {
            const match = url.pathname.match(
                /\/video\/(\d+)/
            );
            if (match) {
                return "https://www.tiktok.com/player/v1/"
                    + match[1];
            }
        }
    } catch (error) {
        return null;
    }
    return null;
}

function loadLinks() {
    queue = document.getElementById("links")
        .value.split(/\r?\n/)
        .map(x => parseLink(x.trim()))
        .filter(Boolean);

    if (document.getElementById("shuffle").checked) {
        for (let i = queue.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            [queue[i], queue[j]] = [queue[j], queue[i]];
        }
    }

    current = 0;

    if (!queue.length) {
        closePlayer();
        document.getElementById("status").textContent =
            "No supported video links found.";
        return;
    }

    showVideo();
}

function showVideo() {
    if (!queue.length) return;

    const frame = document.createElement("iframe");
    frame.src = queue[current];
    frame.allow = "encrypted-media; fullscreen";
    frame.allowFullscreen = true;

    document.getElementById("player")
        .replaceChildren(frame);

    document.getElementById("status").textContent =
        `Video ${current + 1} of ${queue.length}`;
}

function next() {
    if (current < queue.length - 1) {
        current++;
        showVideo();
    }
}

function previous() {
    if (current > 0) {
        current--;
        showVideo();
    }
}

function closePlayer() {
    document.getElementById("player").replaceChildren();
}

function review() {
    if (!queue.length) return;
    count++;
    document.getElementById("counter").textContent = count;
}

function resetCounter() {
    count = 0;
    document.getElementById("counter").textContent = count;
}
</script>

</body>
</html>
"""

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
