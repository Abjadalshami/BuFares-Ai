from flask import Flask, request, jsonify, render_template_string
from openai import OpenAI
import os
import json
import uuid

app = Flask(__name__)

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# العمليات التي تنتظر موافقة بوفارس
pending_actions = {}

HTML = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BuFares AI</title>

    <style>
        * { box-sizing: border-box; }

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
            padding-top: 50px;
            padding-bottom: 50px;
        }

        h1 {
            text-align: center;
            font-size: 42px;
            margin-bottom: 35px;
        }

        .security {
            text-align: center;
            color: #94a3b8;
            margin-bottom: 25px;
            font-size: 15px;
        }

        .chat-box {
            background: #1e293b;
            border-radius: 38px;
            min-height: 650px;
            max-height: 650px;
            padding: 40px;
            overflow-y: auto;
        }

        .message {
            max-width: 82%;
            padding: 20px 24px;
            margin-bottom: 20px;
            border-radius: 28px;
            font-size: 20px;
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

        .approval {
            background: #422006;
            border: 2px solid #f59e0b;
        }

        .approval-buttons {
            display: flex;
            gap: 10px;
            margin-top: 15px;
        }

        .approve-button {
            background: #16a34a;
        }

        .reject-button {
            background: #dc2626;
        }

        .small-button {
            border: none;
            border-radius: 18px;
            color: white;
            padding: 12px 20px;
            cursor: pointer;
            font-size: 16px;
        }

        .input-area {
            display: flex;
            gap: 15px;
            margin-top: 25px;
            direction: ltr;
        }

        input {
            flex: 1;
            border: none;
            border-radius: 28px;
            padding: 20px;
            font-size: 20px;
            direction: rtl;
            outline: none;
        }

        #sendButton {
            width: 140px;
            border: none;
            border-radius: 28px;
            background: #22c55e;
            color: white;
            font-size: 20px;
            cursor: pointer;
        }

        button:disabled {
            opacity: 0.6;
            cursor: default;
        }

        @media (max-width: 600px) {

            .container {
                padding-top: 30px;
            }

            h1 {
                font-size: 32px;
            }

            .chat-box {
                min-height: 500px;
                max-height: 500px;
                padding: 25px 18px;
            }

            .message {
                max-width: 92%;
                font-size: 17px;
                padding: 17px;
            }

            input {
                font-size: 17px;
            }

            #sendButton {
                width: 100px;
                font-size: 17px;
            }
        }
    </style>
</head>

<body>

<div class="container">

    <h1>BuFares AI 🤖</h1>

    <div class="security">
        🔒 أي إجراء خارجي يحتاج موافقة بوفارس قبل التنفيذ
    </div>

    <div class="chat-box" id="chatBox">

        <div class="message bot">
هلا بوفارس 👋

أنا BuFares AI، مساعدك الشخصي.

أقدر أساعدك وأجهز لك الإجراءات، لكن ما راح أرسل رسالة أو أتصل أو أحجز أي شيء إلا بعد موافقتك.
        </div>

    </div>

    <div class="input-area">

        <button id="sendButton" onclick="sendMessage()">
            إرسال
        </button>

        <input
            id="messageInput"
            type="text"
            placeholder="قول لي شنو تبي..."
            onkeydown="handleKey(event)"
        >

    </div>

</div>

<script>

function addMessage(text, type) {

    const chatBox = document.getElementById("chatBox");

    const message = document.createElement("div");

    message.className = "message " + type;
    message.textContent = text;

    chatBox.appendChild(message);

    chatBox.scrollTop = chatBox.scrollHeight;

    return message;
}


async function sendMessage() {

    const input = document.getElementById("messageInput");
    const button = document.getElementById("sendButton");

    const message = input.value.trim();

    if (!message) return;

    addMessage(message, "user");

    input.value = "";

    button.disabled = true;
    button.textContent = "...";

    const loading = addMessage("قاعد أفكر... 🤖", "bot");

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

        loading.remove();

        if (data.type === "approval") {

            showApproval(
                data.reply,
                data.action_id
            );

        } else {

            addMessage(
                data.reply || data.error || "صار خطأ.",
                "bot"
            );
        }

    } catch (error) {

        loading.remove();

        addMessage(
            "صار خطأ بالاتصال بالسيرفر.",
            "bot"
        );
    }

    button.disabled = false;
    button.textContent = "إرسال";

    input.focus();
}


function showApproval(text, actionId) {

    const chatBox = document.getElementById("chatBox");

    const box = document.createElement("div");

    box.className = "message bot approval";

    const textElement = document.createElement("div");

    textElement.textContent = text;

    box.appendChild(textElement);

    const buttons = document.createElement("div");

    buttons.className = "approval-buttons";

    const approve = document.createElement("button");

    approve.className = "small-button approve-button";
    approve.textContent = "✅ موافق";

    const reject = document.createElement("button");

    reject.className = "small-button reject-button";
    reject.textContent = "❌ إلغاء";

    approve.onclick = function() {
        handleApproval(actionId, true, box);
    };

    reject.onclick = function() {
        handleApproval(actionId, false, box);
    };

    buttons.appendChild(approve);
    buttons.appendChild(reject);

    box.appendChild(buttons);

    chatBox.appendChild(box);

    chatBox.scrollTop = chatBox.scrollHeight;
}


async function handleApproval(actionId, approved, box) {

    const buttons = box.querySelectorAll("button");

    buttons.forEach(button => button.disabled = true);

    try {

        const response = await fetch("/approve", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                action_id: actionId,
                approved: approved
            })
        });

        const data = await response.json();

        addMessage(
            data.reply || data.error,
            "bot"
        );

    } catch (error) {

        addMessage(
            "صار خطأ أثناء معالجة الموافقة.",
            "bot"
        );
    }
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

        data = request.get_json() or {}

        message = data.get("message", "").strip()

        if not message:

            return jsonify({
                "error": "اكتب رسالة أولاً."
            }), 400


        response = client.responses.create(

            model="gpt-5.6",

            instructions="""
أنت BuFares AI، الوكيل الشخصي الذكي لبوفارس.

تكلم مع بوفارس بالعربية وبلهجة كويتية طبيعية.

مهم جداً:

هناك فرق بين المساعدة بالمعلومات وبين تنفيذ إجراء خارجي.

الإجراءات الخارجية تشمل مثلاً:
- إرسال رسالة WhatsApp.
- إرسال SMS.
- الاتصال بشخص.
- الاتصال بمطعم.
- إجراء حجز.
- تأكيد حجز.
- إلغاء حجز.
- شراء شيء.
- دفع مبلغ.
- إرسال بريد إلكتروني.
- أي إجراء يؤثر على شخص أو خدمة خارجية.

لا يجوز لك تنفيذ أي إجراء خارجي مباشرة.

عندما يطلب بوفارس إجراءً خارجياً:
جهز له الإجراء أولاً واعرض عليه بالضبط ما الذي سيتم عمله.

ثم اطلب موافقته.

أخرج JSON فقط بالشكل التالي:

{
  "needs_approval": true,
  "action_type": "نوع الإجراء",
  "description": "شرح واضح جداً لما سيتم تنفيذه بعد الموافقة"
}

أما إذا كان السؤال عادياً ولا يحتاج تنفيذ إجراء خارجي،
أخرج JSON فقط بالشكل:

{
  "needs_approval": false,
  "reply": "الإجابة"
}

لا تعتبر كلمة موافق داخل رسالة سابقة تصريحاً دائماً.
كل إجراء جديد يحتاج موافقة مستقلة.
""",

            input=message
        )


        raw = response.output_text.strip()

        if raw.startswith("```"):

            raw = raw.replace("```json", "")
            raw = raw.replace("```", "")
            raw = raw.strip()


        result = json.loads(raw)


        if result.get("needs_approval"):

            action_id = str(uuid.uuid4())

            pending_actions[action_id] = {
                "action_type": result.get(
                    "action_type",
                    "external_action"
                ),
                "description": result.get(
                    "description",
                    "إجراء خارجي"
                )
            }

            return jsonify({
                "type": "approval",
                "action_id": action_id,
                "reply":
                    "🔐 يحتاج موافقتك قبل التنفيذ:\\n\\n"
                    + pending_actions[action_id]["description"]
                    + "\\n\\nأوافق على التنفيذ؟"
            })


        return jsonify({
            "type": "message",
            "reply": result.get(
                "reply",
                "ما قدرت أفهم الطلب."
            )
        })


    except Exception as e:

        print("ERROR:", repr(e), flush=True)

        return jsonify({
            "error": str(e)
        }), 500


@app.route("/approve", methods=["POST"])
def approve():

    try:

        data = request.get_json() or {}

        action_id = data.get("action_id")
        approved = data.get("approved", False)

        action = pending_actions.get(action_id)

        if not action:

            return jsonify({
                "error":
                    "هذا الطلب غير موجود أو انتهت صلاحيته."
            }), 404


        if not approved:

            pending_actions.pop(action_id, None)

            return jsonify({
                "reply":
                    "❌ تم إلغاء العملية. ما تم تنفيذ أي شيء."
            })


        # مهم:
        # حالياً نحن نختبر نظام الموافقة فقط.
        # في المرحلة القادمة سيتم ربط التنفيذ الحقيقي
        # بواتساب / الاتصال / الحجوزات.

        pending_actions.pop(action_id, None)

        return jsonify({
            "reply":
                "✅ استلمت موافقتك.\\n\\n"
                "حالياً وضع التنفيذ التجريبي شغال، "
                "لذلك ما تم إرسال أو اتصال أو حجز فعلي. "
                "الخطوة القادمة نربط التنفيذ الحقيقي."
        })


    except Exception as e:

        print("APPROVAL ERROR:", repr(e), flush=True)

        return jsonify({
            "error": str(e)
        }), 500


if __name__ == "__main__":

    port = int(
        os.environ.get(
            "PORT",
            10000
        )
    )

    app.run(
        host="0.0.0.0",
        port=port
    )
