from llm import check_message

STEPS = ["ask_choice", "ask_people", "ask_hour", "mistake_1", "extra_1", "extra_2", "mistake_2", "sorry", "goodbye"]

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
    if step.startswith("extra"):
        options = "any answer to the question is fine"
    if step == "sorry":
        options += ". Here answered is true only if the person agrees that everything is correct"
    result = check_message(question, options, message)

    # 1. Remember what the person chose
    plan = chat["plan"]
    old_plan = dict(plan)
    if result.choice in texts["choices"].split(", "):
        plan["choice"] = result.choice
    if result.hour in texts["hours"].split(", "):
        plan["hour"] = result.hour
    if result.people:
        plan["people"] = result.people
    changed = plan != old_plan

    # 2. Check if we can go to the next step
    if step.startswith("ask_"):
        done = step.removeprefix("ask_") in plan
    elif step.startswith("mistake"):
        done = True
    elif step == "sorry":
        done = not changed and (result.answered or "yes" in message.lower())
    else:
        done = result.answered or question != texts[step]

    # 3. Choose the reply
    if done:
        chat["step"] += 1
        while STEPS[chat["step"]].removeprefix("ask_") in plan:
            chat["step"] += 1
        step = STEPS[chat["step"]]
        hours = texts["hours"].split(", ")
        values = make_mistake(plan, chat["helper"], hours) if step.startswith("mistake") else plan
        reply = texts[step].format(**values)
    elif step == "sorry" and changed:
        reply = texts["sorry"].format(**plan)
    else:
        reply = result.reply or question

    chat["messages"].append({"from": "participant", "text": message})
    chat["messages"].append({"from": "assistant", "text": reply})