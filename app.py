from flask import Flask, render_template, request, redirect, session
import random
import json
import os

app = Flask(__name__)
app.secret_key = "politeness-study"
os.makedirs("data", exist_ok=True)

VERSIONS = {
    "A": [("human", "cinema"), ("bot", "restaurant")],
    "B": [("bot", "cinema"), ("human", "restaurant")],
    "C": [("human", "restaurant"), ("bot", "cinema")],
    "D": [("bot", "restaurant"), ("human", "cinema")],
}

def load_person(nickname):
    with open(f"data/{nickname}.json", encoding="utf-8") as file:
        return json.load(file)


def save_person(person):
    with open(f"data/{person['nickname']}.json", "w", encoding="utf-8") as file:
        json.dump(person, file, indent=4, ensure_ascii=False)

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
            })
            session["nickname"] = nickname
            return redirect("/wellbeing")

    return render_template("about.html", error=error)


@app.route("/wellbeing", methods=["GET", "POST"])
def wellbeing():
    if "nickname" not in session:
        return redirect("/")

    questions = read_questions("wellbeing.txt")
    if request.method == "POST":
        answers = {name: int(request.form[name]) for name in questions}
        save_answers("wellbeing_before", answers)
        save_answers("wellbeing_before", answers)
        return redirect("/chat")

    return render_template("questions.html", title="How do you feel right now?", questions=questions)


@app.route("/chat")
def chat():
    return "Next page"


if __name__ == "__main__":
    app.run(debug=True)