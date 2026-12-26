from llm import check_message

STEPS = ["ask_choice", "ask_people", "ask_hour", "mistake_1", "extra_1", "extra_2", "mistake_2", "sorry"]

def make_mistake(plan, helper, hours):
    wrong = dict(plan)
    if helper == "bot":
        wrong["people"] = plan["people"] + 1
    else:
        index = hours.index(plan["hour"])
        wrong["hour"] = hours[1] if index == 0 else hours[index - 1]
    return wrong

def add_reply(chat, texts, message):
    step = STEPS[chat["step"]]
    question = chat["messages"][-1]["text"]
    options = f"choice: {texts['choices']}; hour: {texts['hours']}; people: a number"
    result = check_message(question, options, message)

    plan = chat["plan"]
    if result.choice in texts["choices"].split(", "):
        plan["choice"] = result.choice
    if result.hour in texts["hours"].split(", "):
        plan["hour"] = result.hour
    if result.people:
        plan["people"] = result.people

    if step.startswith("ask_"):
        done = step.removeprefix("ask_") in plan
    elif step.startswith("mistake"):
        done = True
    else:
        done = result.answered

    if done:
        chat["step"] += 1
        while STEPS[chat["step"]].removeprefix("ask_") in plan:
            chat["step"] += 1
        step = STEPS[chat["step"]]
        hours = texts["hours"].split(", ")
        values = make_mistake(plan, chat["helper"], hours) if step.startswith("mistake") else plan
        reply = texts[step].format(**values)
    else:
        reply = result.reply or question

    chat["messages"].append({"from": "participant", "text": message})
    chat["messages"].append({"from": "assistant", "text": reply})