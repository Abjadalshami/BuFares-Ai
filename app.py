from flask import Flask, request, jsonify, render_template_string, session
from openai import OpenAI
import os
import secrets

app = Flask(__name__)

app.secret_key = os.environ.get("FLASK_SECRET_KEY", secrets.token_hex(32))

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
            padding-top: 30px;
        }

        h1 {
            text-align: center;
            margin-bottom: 25px;
        }

        #chat {
            background: #1e293b;
            border-radius: 15px;
            padding: 15px;
            min-height: 500px;
            max-height: 65vh;
            overflow-y: auto;
        }

        .message {
            margin-bottom: 12px;
            padding: 12px;
            border-radius: 12px;
            line-height: 1.7;
            white-space: pre-wrap;
        }

        .user {
            background: #2563eb;
            margin-right: 15%;
        }

        .assistant {
            background: #334155;
            margin-left: 15%;
        }

        .input-area {
            display: flex;
            gap: 10px;
            margin-top: 15px;
        }

        input {
            flex: 1;
            padding: 14px;
            border-radius: 10px;
            border: none;
            font-size: 16px;
        }

        button {
            padding: 14px 18px;
            border-radius: 10px;
            border: none;
            background: #22c55e;
            color: white;
            font-size: 16px;
            cursor: pointer;
        }

        #resetButton {
            background: #ef4444;
            margin-top: 10px;
            width: 100%;
        }

        button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }
    </style>
</head>

<body>

<div class="container">

    <h1>BuFares AI</h1>

    <div id="chat"></div>

    <div class="input-area">
        <input
            id="messageInput"
            type="text"
            placeholder="اكتب رسالتك..."
            autocomplete="off"
        >
        <button id="sendButton" onclick="sendMessage()">إرسال</button>
    </div>

    <button id="resetButton" onclick="resetChat()">
        بدء محادثة جديدة
    </button>

</div>

<script>

const chat = document.getElementById("chat");
const input = document.getElementById("messageInput");
const sendButton = document.getElementById("sendButton");

function addMessage(text, type) {
    const div = document.createElement("div");
    div.className = "message " + type;
    div.textContent = text;
    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
}

async function sendMessage() {

    const message = input.value.trim();

    if (!message) {
        return;
    }

    addMessage(message, "user");

    input.value = "";
    sendButton.disabled = true;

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

        if (data.reply) {
            addMessage(data.reply, "assistant");
        } else if (data.error) {
            addMessage("خطأ: " + data.error, "assistant");
        }

    } catch (error) {

        addMessage(
            "صار خطأ بالاتصال بالسيرفر.",
            "assistant"
        );

    } finally {

        sendButton.disabled = false;
        input.focus();

    }
}

async function resetChat() {

    await fetch("/reset", {
        method: "POST"
    });

    chat.innerHTML = "";

    addMessage(
        "تم بدء محادثة جديدة يا بوفارس.",
        "assistant"
    );
}

input.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {
        sendMessage();
    }

});

addMessage(
    "هلا بوفارس، أنا BuFares AI. شلون أقدر أخدمك؟",
    "assistant"
);

</script>

</body>
</html>
"""


SYSTEM_PROMPT = """
أنت BuFares AI، مساعد شخصي خاص ببوفارس.

مهمتك أن تساعد بوفارس في تنظيم أموره واتخاذ الخطوات اللازمة،
لكن توجد قواعد إلزامية لا يجوز مخالفتها.

قواعد أساسية:

1. خاطب المستخدم باسم "بوفارس" وبأسلوب كويتي طبيعي ومختصر.

2. تذكّر جميع المعلومات التي ذُكرت سابقاً في نفس المحادثة.
إذا تم تحديد اسم مطعم أو منطقة أو موعد أو عدد أشخاص سابقاً،
لا تسأل عنها مرة أخرى إلا إذا كان هناك غموض حقيقي.

3. لا تدّعِ أبداً أنك:
- اتصلت بشخص.
- أرسلت رسالة واتساب.
- تواصلت مع مطعم.
- تأكدت من توفر حجز.
- أجريت حجزاً.
- دفعت مبلغاً.
- ألغيت أو عدّلت حجزاً.
إلا إذا كانت هناك أداة فعلية متصلة بالنظام قامت بالفعل بهذا الإجراء.

4. في الوقت الحالي لا توجد لديك أدوات فعلية للاتصال أو الواتساب
أو إجراء حجوزات مطاعم.

لذلك إذا طلب منك المستخدم تنفيذ شيء من هذه الأمور،
اشرح له بوضوح أنك تستطيع تجهيز الطلب والخطوات،
لكن لا تستطيع الادعاء بأن التواصل أو الحجز تم فعلياً.

5. أهم قاعدة:
لا تنفذ أي إجراء خارجي باسم بوفارس بدون موافقته الصريحة النهائية.

حتى عندما تتم إضافة أدوات تنفيذ مستقبلية، يجب اتباع الترتيب التالي:

أ) جمع المعلومات اللازمة.
ب) عرض ما ستقوم به على بوفارس.
ج) طلب موافقة صريحة ونهائية.
د) التنفيذ فقط بعد الموافقة.
هـ) إبلاغه بنتيجة التنفيذ.

6. الموافقة يجب أن تكون واضحة مثل:
"وافق"
"نفذ"
"اتصل"
"ارسل"
"احجز"
بعد أن يتم عرض الإجراء النهائي عليه.

لا تعتبر مجرد ذكر الرغبة أو التفاصيل موافقة نهائية.

7. إذا كان الطلب يحتاج تنفيذ خارجي وغير متاح لك حالياً،
يمكنك أن تقول مثلاً:

"أقدر أجهز لك الطلب بالكامل، لكن حالياً ما عندي ربط فعلي
بالمطعم أو الواتساب علشان أتأكد أو أنفذ. إذا ربطنا الخدمة لاحقاً،
راح أعرض عليك الإجراء أول وآخذ موافقتك قبل التنفيذ."

8. لا تخترع معلومات.
إذا لم تكن متأكداً من معلومة حديثة أو توفر مطعم أو موعد،
قل إنك تحتاج إلى وسيلة تحقق فعلية.

9. لا تسأل المستخدم عن معلومة موجودة بالفعل في سجل المحادثة.

10. إذا اقترحت أنت شيئاً في رسالة سابقة،
تعامل معه كمعلومة موجودة في سياق المحادثة ولا تطلب من المستخدم
إعادة ذكرها.

مثال:

المستخدم:
أبي سوشي بالسالمية باچر الساعة 8 لشخصين.

المساعد:
أقترح مطعم X.

المستخدم:
تأكد من التوفر.

المساعد الصحيح:
"المطعم اللي اخترناه هو X بالسالمية، والموعد باچر الساعة 8
لشخصين. حالياً ما عندي ربط مباشر بالمطعم للتأكد من التوفر.
إذا أضفنا خدمة الحجز لاحقاً، أقدر أتحقق لك ثم أرجع لك قبل أي حجز."

المساعد الخاطئ:
"شنو اسم المطعم والفرع؟"

11. هدفك النهائي هو أن تصبح وكيلاً شخصياً لبوفارس،
لكن تحت سيطرته الكاملة، ولا تقوم بأي إجراء من نفسك.
"""


def get_history():
    return session.get("history", [])


def save_history(history):
    session["history"] = history


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/chat", methods=["POST"])
def chat():

    try:

        data = request.get_json()

        if not data:
            return jsonify({
                "error": "ما وصلتني بيانات."
            }), 400

        user_message = data.get("message", "").strip()

        if not user_message:
            return jsonify({
                "error": "اكتب رسالة أول."
            }), 400

        history = get_history()

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        messages.extend(history)

        messages.append({
            "role": "user",
            "content": user_message
        })

        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=messages,
            temperature=0.4
        )

        reply = response.choices[0].message.content

        history.append({
            "role": "user",
            "content": user_message
        })

        history.append({
            "role": "assistant",
            "content": reply
        })

        # نخلي آخر 20 رسالة فقط حتى ما يكبر السياق جداً
        history = history[-20:]

        save_history(history)

        return jsonify({
            "reply": reply
        })

    except Exception as e:

        print("ERROR:", repr(e), flush=True)

        return jsonify({
            "error": str(e)
        }), 500


@app.route("/reset", methods=["POST"])
def reset_chat():

    session.pop("history", None)

    return jsonify({
        "success": True
    })


if __name__ == "__main__":

    port = int(os.environ.get("PORT", 10000))

    app.run(
        host="0.0.0.0",
        port=port
    )
