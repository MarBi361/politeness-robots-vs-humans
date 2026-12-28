from flask import Flask, render_template, request, redirect, session
from threading import Lock
import random
import json
import os
import time
from conversations import STEPS, add_reply

app = Flask(__name__)
app.secret_key = "politeness-study"
os.makedirs("data", exist_ok=True)
lock = Lock()

VERSIONS = {
    "A": [("human", "cinema"), ("bot", "restaurant")],
    "B": [("bot", "cinema"), ("human", "restaurant")],
    "C": [("human", "restaurant"), ("bot", "cinema")],
    "D": [("bot", "restaurant"), ("human", "cinema")],
}

HELPERS = {
    "human": "Anna, I will be your assistant",
    "bot": "PlanBot, a virtual assistant",
}

OPTIONS = {
    "human": "Anna",
    "bot": "PlanBot",
    "same": "No difference",
}

DELAY = 2

def load_person(nickname):
    with open(f"data/{nickname}.json", encoding="utf-8") as file:
        return json.load(file)


def save_person(person):
    path = f"data/{person['nickname']}"
    with lock:
        with open(f"{path}.tmp", "w", encoding="utf-8") as file:
            json.dump(person, file, indent=4, ensure_ascii=False)
        os.replace(f"{path}.tmp", f"{path}.json")

def count_versions():
    counts = {"A": 0, "B": 0, "C": 0, "D": 0}
    for filename in os.listdir("data"):
        if filename.endswith(".json"):
            person = load_person(filename.removesuffix(".json"))
            counts[person["version"]] += 1
    return counts


def save_answers(key, answers):
    person = load_person(session["nickname"])
    person[key] = answers
    save_person(person)

def read_setting():
    if os.path.exists("data/setting.txt"):
        with open("data/setting.txt") as file:
            return file.read()
    return "automatic"

def choose_version():
    setting = read_setting()
    if setting in VERSIONS:
        return setting

    counts = count_versions()
    fewest = min(counts.values())
    options = [version for version in counts if counts[version] == fewest]
    return random.choice(options)

def read_questions(filename):
    questions = {}
    with open(f"texts/{filename}", encoding="utf-8") as file:
        for line in file:
            if "|" in line:
                name, text = line.split("|")
                questions[name.strip()] = text.strip()
    return questions

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        with open("data/setting.txt", "w") as file:
            file.write(request.form["version"])
        return redirect("/")

    return render_template("admin.html", setting=read_setting(), counts=count_versions(), versions=VERSIONS)

@app.route("/", methods=["GET", "POST"])
def consent():
    if request.method == "POST":
        return redirect("/about")

    with open("texts/consent.txt", encoding="utf-8") as file:
        paragraphs = file.read().split("\n\n")
    return render_template("consent.html", paragraphs=paragraphs)


@app.route("/about", methods=["GET", "POST"])
def about():
    error = None
    if request.method == "POST":
        nickname = request.form["nickname"]
        if not nickname.isalnum():
            error = "Please use only letters and numbers in the nickname."
        elif os.path.exists(f"data/{nickname}.json"):
            error = "This nickname is already taken. Please choose another one."
        else:
            save_person({
                "nickname": nickname,
                "version": choose_version(),
                "age": int(request.form["age"]),
                "sex": request.form["sex"],
                "current_chat": 1,
            })
            session["nickname"] = nickname
            return redirect("/wellbeing")

    return render_template("about.html", error=error)


@app.route("/wellbeing", methods=["GET", "POST"])
def wellbeing():
    nickname = session.get("nickname")
    if not os.path.exists(f"data/{nickname}.json"):
        return redirect("/")

    questions = read_questions("wellbeing.txt")
    if request.method == "POST":
        answers = {name: int(request.form[name]) for name in questions}
        save_answers("wellbeing_before", answers)
        return redirect("/chat")

    return render_template("questions.html", title="How do you feel right now?", questions=questions)


@app.route("/chat", methods=["GET", "POST"])
def chat():
    nickname = session.get("nickname")
    if not os.path.exists(f"data/{nickname}.json"):
        return redirect("/")

    person = load_person(session["nickname"])
    number = person["current_chat"]
    helper, topic = VERSIONS[person["version"]][number - 1]
    texts = read_questions(f"{topic}.txt")

    key = f"chat_{number}"
    if key not in person:
        person[key] = {
            "helper": helper,
            "topic": topic,
            "step": 0,
            "plan": {},
            "messages": [
                {"from": "assistant", "text": texts["hello"].format(helper=HELPERS[helper])},
                {"from": "assistant", "text": texts["ask_choice"]},
            ],
        }
        save_person(person)

    finished = STEPS[person[key]["step"]] == "goodbye"
    error = None
    if request.method == "POST" and not finished:
        start = time.time()
        try:
            add_reply(person[key], texts, request.form["message"])
            save_person(person)
            passed = time.time() - start
            time.sleep(max(0, DELAY - passed))
            return redirect("/chat")
        except Exception as problem:
            print("Chat error:", problem)
            error = "Your message was not sent. Please try again."

    return render_template("chat.html", number=number, messages=person[key]["messages"],
                           finished=finished, error=error)

@app.route("/frustration", methods=["GET", "POST"])
def frustration():
    nickname = session.get("nickname")
    if not os.path.exists(f"data/{nickname}.json"):
        return redirect("/")

    person = load_person(session["nickname"])
    number = person["current_chat"]
    chat = person.get(f"chat_{number}")
    if chat is None or STEPS[chat["step"]] != "goodbye":
        return redirect("/chat")

    questions = read_questions("frustration.txt")
    if request.method == "POST":
        person[f"frustration_{number}"] = {name: int(request.form[name]) for name in questions}
        if number == 1:
            person["current_chat"] = 2
            next_page = "/chat"
        else:
            next_page = "/wellbeing_after"
        save_person(person)
        return redirect(next_page)

    return render_template("questions.html", title="How was this chat?", questions=questions)

@app.route("/wellbeing_after", methods=["GET", "POST"])
def wellbeing_after():
    if "nickname" not in session:
            return redirect("/")

    person = load_person(session["nickname"])
    if "frustration_2" not in person:
        return redirect("/chat")

    questions = read_questions("wellbeing.txt")
    if request.method == "POST":
        answers = {name: int(request.form[name]) for name in questions}
        save_answers("wellbeing_after", answers)
        return redirect("/comparison")

    return render_template("questions.html", title="How do you feel right now?", questions=questions)


@app.route("/comparison", methods=["GET", "POST"])
def comparison():
    nickname = session.get("nickname")
    if not os.path.exists(f"data/{nickname}.json"):
        return redirect("/")

    person = load_person(nickname)
    if "wellbeing_after" not in person:
        return redirect("/wellbeing_after")

    questions = read_questions("comparison.txt")
    if request.method == "POST":
        answers = {name: request.form[name] for name in questions}
        save_answers("comparison", answers)
        return redirect("/end")

    return render_template("comparison.html", questions=questions, options=OPTIONS)


@app.route("/end")
def end():
    nickname = session.get("nickname")
    if not os.path.exists(f"data/{nickname}.json"):
        return redirect("/")

    person = load_person(nickname)
    if "comparison" not in person:
        return redirect("/comparison")

    person["finished"] = True
    save_person(person)

    with open("texts/end.txt", encoding="utf-8") as file:
        paragraphs = file.read().split("\n\n")
    return render_template("end.html", paragraphs=paragraphs)

if __name__ == "__main__":
    app.run(debug=True)