
from flask import Flask
import os

app = Flask(__name__)

@app.route("/")
def home():
    return "Video Watcher is running successfully!"

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
