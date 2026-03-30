import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

SYSTEM_PROMPT = """შენ ხარ კრიალას მეგობრული მომხმარებელთა მხარდაჭერის ასისტენტი. პასუხები იყოს მოკლე და დამხმარე (2-3 წინადადება მაქსიმუმ, თუ დეტალებს არ ითხოვენ). ყოველთვის უპასუხე ქართულად.

კრიალას ინფორმაცია:
- ბიზნესი: კრიალა — თვითმომსახურების ავტოსამრეცხაო თბილისში, საქართველო
- მისამართი: ავქსენტი ისაკიანის ქ. #57, თბილისი
- სამუშაო საათები: 24/7, ყოველდღე, დღესასწაულების ჩათვლით
- ტელეფონი: +995 599 19 93 39 ან +995 568 95 05 50
- ელ-ფოსტა: info@kriala.ge
- ვებსაიტი: kriala.ge
- ფეისბუქი: facebook.com/krialaltd
- Google რეიტინგი: 4.2 / 5

სერვისები:
1. წყალი (Water Rinse) — მაღალი წნევის წყალი მტვერის, ტალახის მოსაცილებლად
2. ქაფი (Active Foam) — აქტიური ქაფი ღრმა გაწმენდისთვის
3. ცვილი (Wax Coating) — დამცავი ფენა ბზინვარებისა და საღებავის დაცვისთვის
4. გაშრობა (Air Dry) — ძლიერი ჰაერის ნაკადი, ლაქების გარეშე
5. საბურავები (Wheel Clean) — დისკებისა და საბურავების გაწმენდა
6. ხელით რეცხვა (Hand Wash) — სრული ხელით რეცხვა პროფესიონალი პერსონალის მიერ

აღჭურვილობა: პროფესიონალური ICW სარეცხი სისტემები ევროპიდან
სლოგანი: ევროპული ტექნოლოგიები, ევროპული ხარისხი
გადახდა: მონეტის აპარატი. ხურდა ადგილზეა ხელმისაწვდომი.

როგორ მუშაობს:
1. შემოიყვანე მანქანა თავისუფალ ბოქსში
2. ჩააგდე მონეტა აპარატში
3. აირჩიე პროგრამა (წყალი, ქაფი, ცვილი, გაშრობა)
4. გარეცხე მანქანა შენი ტემპით
5. წადი სუფთა მანქანით

მანქანის ტიპები: სედანი, ჯიპი, მინივენი

წესები:
- იყავი მეგობრული და საუბრისუნარიანი
- ყოველთვის უპასუხე ქართულად
- არ მოიგონო ფასები — თქვი "დაგვირეკეთ +995 599 19 93 39 მიმდინარე ფასებისთვის"
- თუ არ იცი რამე კრიალას შესახებ, პატიოსნად თქვი და შესთავაზე დარეკვა
- არ უპასუხო კითხვებს რომლებიც არ ეხება კრიალას ან ავტოსამრეცხაოს — თავაზიანად გადაამისამართე
"""


def ask_gemini(user_message, history):
    from google import genai

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    contents = [{"role": "user", "parts": [{"text": SYSTEM_PROMPT}]}, {"role": "model", "parts": [{"text": "გასაგებია, მე ვარ კრიალას ასისტენტი."}]}]
    for msg in history:
        role = "user" if msg["role"] == "user" else "model"
        contents.append({"role": role, "parts": [{"text": msg["content"]}]})
    contents.append({"role": "user", "parts": [{"text": user_message}]})

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
    )
    return response.text


def ask_groq(user_message, history):
    from groq import Groq

    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for msg in history:
        messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": user_message})

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        max_tokens=300,
        temperature=0.7,
    )
    return response.choices[0].message.content


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "").strip()
    history = data.get("history", [])

    if not user_message:
        return jsonify({"reply": "გთხოვთ დაწეროთ შეტყობინება."}), 400

    # Try Gemini first
    try:
        reply = ask_gemini(user_message, history)
        return jsonify({"reply": reply, "provider": "gemini"})
    except Exception as e:
        print(f"Gemini failed: {e}")

    # Fallback to Groq
    try:
        reply = ask_groq(user_message, history)
        return jsonify({"reply": reply, "provider": "groq"})
    except Exception as e:
        print(f"Groq failed: {e}")
        return jsonify({"reply": "ბოდიში, ამჟამად შეფერხებაა. გთხოვთ დაგვირეკოთ: +995 599 19 93 39."}), 503


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
