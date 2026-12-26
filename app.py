from flask import Flask, render_template, request, redirect
import json
import os

app = Flask(__name__)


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
        path = f"data/{nickname}.json"
        os.makedirs("data", exist_ok=True)

        if not nickname.isalnum():
            error = "Please use only letters and numbers in the nickname."
        elif os.path.exists(path):
            error = "This nickname is already taken. Please choose another one."
        else:
            person = {
                "nickname": nickname,
                "age": int(request.form["age"]),
                "sex": request.form["sex"],
            }
            with open(path, "w", encoding="utf-8") as file:
                json.dump(person, file, indent=4, ensure_ascii=False)
            return redirect("/wellbeing")

    return render_template("about.html", error=error)


@app.route("/wellbeing")
def wellbeing():
    return "Next page"


if __name__ == "__main__":
    app.run(debug=True)