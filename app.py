from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BuFares AI</title>

    <style>
        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #0f172a;
            color: white;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
        }

        .container {
            width: 92%;
            max-width: 700px;
        }

        h1 {
            text-align: center;
            margin-bottom: 25px;
        }

        #chat {
            background: #1e293b;
            border-radius: 20px;
            padding: 20px;
            min-height: 400px;
            max-height: 60vh;
            overflow-y: auto;
            margin-bottom: 15px;
        }

        .message {
            padding: 12px 15px;
            border-radius: 15px;
            margin: 10px 0;
            line-height: 1.7;
        }

        .user {
            background: #2563eb;
            margin-right: 20%;
        }

        .bot {
            background: #334155;
            margin-left: 20%;
        }

        .input-area {
            display: flex;
            gap: 10px;
        }

        input {
            flex: 1;
            padding: 15px;
            border: none;
            border-radius: 14px;
            font-size: 16px;
            outline: none;
        }

        button {
            padding: 15px 22px;
            border: none;
            border-radius: 14px;
            background: #22c55e;
            color: white;
            font-size: 16px;
            cursor: pointer;
        }

        button:active {
            transform: scale(0.97);
        }
    </style>
</head>

<body>

<div class="container">

    <h1>🤖 BuFares AI</h1>

    <div id="chat">
        <div class="message bot">
            هلا بوفارس 👋 أنا BuFares AI، شلون أقدر أساعدك؟
        </div>
    </div>

    <div class="input-area">
        <input
            id="message"
            type="text"
            placeholder="اكتب سؤالك هنا..."
            onkeydown="if(event.key === 'Enter') sendMessage()"
        >

        <button onclick="sendMessage()">
            إرسال
        </button>
    </div>

</div>

<script>

async function sendMessage() {

    const input = document.getElementById("message");
    const chat = document.getElementById("chat");

    const text = input.value.trim();

    if (!text) return;

    chat.innerHTML += `
        <div class="message user">
            ${text}
        </div>
    `;

    input.value = "";

    chat.innerHTML += `
        <div class="message bot" id="typing">
            جاري التفكير...
        </div>
    `;

    chat.scrollTop = chat.scrollHeight;

    try {

        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: text
            })
        });

        const data = await response.json();

        document.getElementById("typing").remove();

        chat.innerHTML += `
            <div class="message bot">
                ${data.reply}
            </div>
        `;

    } catch (error) {

        document.getElementById("typing").remove();

        chat.innerHTML += `
            <div class="message bot">
                صار خطأ بالاتصال.
            </div>
        `;
    }

    chat.scrollTop = chat.scrollHeight;
}

</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json()
    message = data.get("message", "")

    reply = "وصلتني رسالتك: " + message

    return jsonify({
        "reply": reply
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
