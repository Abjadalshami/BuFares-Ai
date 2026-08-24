from flask import Flask, request, jsonify, render_template_string
from openai import OpenAI
import os

app = Flask(__name__)

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

HTML = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BuFares AI</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            background: #0f172a;
            font-family: Arial, sans-serif;
            color: white;
            min-height: 100vh;
        }

        .container {
            width: 92%;
            max-width: 800px;
            margin: auto;
            padding-top: 70px;
        }

        h1 {
            text-align: center;
            font-size: 42px;
            margin-bottom: 55px;
        }

        .chat-box {
            background: #1e293b;
            border-radius: 38px;
            min-height: 700px;
            padding: 60px 40px;
            overflow-y: auto;
        }

        .message {
            max-width: 80%;
            padding: 25px;
            margin-bottom: 20px;
            border-radius: 28px;
            font-size: 22px;
            line-height: 1.6;
            white-space: pre-wrap;
        }

        .bot {
            background: #334155;
            margin-left: auto;
        }

        .user {
            background: #2563eb;
            margin-right: auto;
        }

        .input-area {
            display: flex;
            gap: 20px;
            margin-top: 30px;
            direction: ltr;
        }

        input {
            flex: 1;
            border: none;
            border-radius: 28px;
            padding: 22px;
            font-size: 22px;
            direction: rtl;
            outline: none;
        }

        button {
            width: 160px;
            border: none;
            border-radius: 28px;
            background: #22c55e;
            color: white;
            font-size: 22px;
            cursor: pointer;
        }

        button:disabled {
            opacity: 0.6;
        }

        @media (max-width: 600px) {
            .container {
                padding-top: 45px;
            }

            h1 {
                font-size: 34px;
                margin-bottom: 35px;
            }

            .chat-box {
                min-height: 500px;
                padding: 30px 20px;
            }

            .message {
                max-width: 90%;
                font-size: 18px;
                padding: 20px;
            }

            button {
                width: 110px;
                font-size: 18px;
            }

            input {
                font-size: 18px;
            }
        }
    </style>
</head>

<body>

<div class="container">

    <h1>BuFares AI 🤖</h1>

    <div class="chat-box" id="chatBox">

        <div class="message bot">
            هلا بوفارس 👋 أنا BuFares AI، شلون أقدر أساعدك؟
        </div>

    </div>

    <div class="input-area">

        <button id="sendButton" onclick="sendMessage()">
            إرسال
        </button>

        <input
            id="messageInput"
            type="text"
            placeholder="اكتب سؤالك هنا..."
            onkeydown="handleKey(event)"
        >

    </div>

</div>


<script>

async function sendMessage() {

    const input = document.getElementById("messageInput");
    const chatBox = document.getElementById("chatBox");
    const button = document.getElementById("sendButton");

    const message = input.value.trim();

    if (!message) {
        return;
    }

    const userMessage = document.createElement("div");

    userMessage.className = "message user";
    userMessage.textContent = message;

    chatBox.appendChild(userMessage);

    input.value = "";

    chatBox.scrollTop = chatBox.scrollHeight;

    button.disabled = true;
    button.textContent = "...";

    const loadingMessage = document.createElement("div");

    loadingMessage.className = "message bot";
    loadingMessage.textContent = "قاعد أفكر... 🤖";

    chatBox.appendChild(loadingMessage);

    chatBox.scrollTop = chatBox.scrollHeight;

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });

        const data = await response.json();

        loadingMessage.textContent =
            data.reply || data.error || "صار خطأ، حاول مرة ثانية.";

    }

    catch (error) {

        loadingMessage.textContent =
            "صار خطأ بالاتصال بالسيرفر.";

    }

    button.disabled = false;
    button.textContent = "إرسال";

    input.focus();

    chatBox.scrollTop = chatBox.scrollHeight;
}


function handleKey(event) {

    if (event.key === "Enter") {
        sendMessage();
    }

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

    try:

        data = request.get_json()

        message = data.get("message", "").strip()

        if not message:
            return jsonify({
                "error": "اكتب رسالة أولاً."
            }), 400

        response = client.responses.create(

            model="gpt-5.6",

            instructions="""
أنت BuFares AI، مساعد شخصي ذكي لبوفارس.
تكلم معه بالعربية وبلهجة خليجية/كويتية طبيعية عندما يناسب.
كن واضحاً ومختصراً ومفيداً.
إذا سأل من أنت، قل إنك BuFares AI، مساعده الذكي الشخصي.
""",

            input=message
        )

        return jsonify({
            "reply": response.output_text
        })

    except Exception as e:

        print("ERROR:", str(e))

        return jsonify({
            "error": "صار خطأ في الاتصال بالذكاء الاصطناعي."
        }), 500


if __name__ == "__main__":

    port = int(os.environ.get("PORT", 10000))

    app.run(
        host="0.0.0.0",
        port=port
    )
