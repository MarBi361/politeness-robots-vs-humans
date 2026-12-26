# Politeness Towards Robots Compared to Humans: Experiment Idea and Implementation

A web page for an experiment on politeness in text chats, written in Python with Flask.

The project contains the experiment idea and the tool. The experiment itself has not been conducted.

## Research question

**Are people less polite in conversation with a robot than with a human?**

Here, "robot" means a text-based chatbot, called a "bot" below.

An earlier study found no evidence that using digital assistants makes adults less polite to other people ([Burton & Gaskin, 2019](https://scholarsarchive.byu.edu/facpub/9412)). It was conducted before modern AI chatbots became widely used, and it focused on assistants such as Siri and Alexa. This project looks at planning conversations in which the same person talks to one assistant introduced as a human and one introduced as a bot.

### Hypotheses

- **H1:** People are less polite to an assistant introduced as a bot than to one introduced as a human.
- **H2:** People report more frustration with an assistant introduced as a bot than with one introduced as a human.

## Experiment design

The plan is for 32 participants aged 18–65. Every participant talks to both assistants (within-subjects design). The study is in English.

1. Consent form
2. Nickname, age and sex
3. Seven well-being questions (scale 1–7)
4. First chat, then five frustration questions (scale 1–7)
5. Second chat, then the same five frustration questions
6. The same seven well-being questions
7. Final questionnaire comparing the two assistants
8. Explanation of the true purpose of the study, including that both assistants were chatbots

The order of the chats and the pairing of assistant and topic are balanced, which gives four versions with eight participants each:

| Version | First chat | Second chat |
| --- | --- | --- |
| A | human, cinema | bot, restaurant |
| B | bot, cinema | human, restaurant |
| C | human, restaurant | bot, cinema |
| D | bot, restaurant | human, cinema |

### The chats

One chat is about a visit to the cinema and the other about a visit to a restaurant. The assistant asks about the film or food, the number of people and the time, and then two extra questions.

In each chat, the assistant makes two planned mistakes about the same detail, at the same points in the conversation:

- the assistant introduced as a **bot** gets the number of people wrong by one,
- the assistant introduced as a **human** gets the time wrong by one hour.

The assistant's questions and mistakes are fixed texts, so every participant gets the same conversation. A language model (Gemini Helium) only interprets the participant's messages. If a message does not answer the question, the model writes a short reply that leads the person back to it.

Planned, not implemented yet: a short delay before each reply, with an icon showing that the assistant is writing.

### What is measured

| Measure | How |
| --- | --- |
| Politeness | Greetings and polite words (such as "hi", "please", "thank you") per message |
| Frustration | Mean of the five ratings after each chat |
| Engagement | Average message length and number of messages in each chat |
| Evaluation of the assistants | Final questionnaire |
| Change in well-being | Seven ratings before the first chat and after the second |

The web page collects the answers and messages. It does not calculate these measures.

## How to run it

You need Python 3.10 or newer and a Gemini API key from [Google AI Studio](https://aistudio.google.com/api-keys).

On Linux or Mac, in the project folder:

```
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
export GEMINI_API_KEY="your-key"
python app.py
```

On Windows (Command Prompt):

```
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
set GEMINI_API_KEY=your-key
python app.py
```

Then open http://127.0.0.1:5000 in your browser. Press Ctrl+C in the terminal to stop.

The free tier of Gemini Helium has a low daily limit (20 requests when tested in December 2026). One participant needs about 14 requests.

### Admin page

At http://127.0.0.1:5000/admin you can choose the version for the next participants and see how many people started each one. With "Automatic", the app picks the version used least so far, and picks at random if there is a tie. The page has no password, so the app should only be run locally.

## Project structure

```
app.py               pages, versions and saving data
conversations.py     order of the chat, planned mistakes and replies
llm.py               connection to Gemini
requirements.txt     Python libraries
texts/               consent form, questions, chat messages and the last page
templates/           HTML pages
static/              style of the pages (CSS)
data/                participants' answers (not uploaded to GitHub)
```

The question and chat files have one text per line: a short name, a `|` and the text.

```
happy | I feel happy.
```

### Data

Each participant has one file, `data/<nickname>.json`, with their version, answers and both chats. The line `"finished": true` appears only if they reached the last page.

## Author

Maria Bagińska ([MarBi361](https://github.com/MarBi361))
