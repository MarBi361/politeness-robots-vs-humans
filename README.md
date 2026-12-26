# Politeness Towards Robots Compared to Humans: Experiment Idea and Implementation

A web page for an experiment on politeness in text chats, written in Python with Flask.

The project contains the experiment idea and the tool. The experiment itself has not been conducted.

## Research question

**Are people less polite in conversation with a robot than with a human?**

Here, "robot" means a text-based chatbot, called a "bot" below.

An earlier study found no evidence that using digital assistants makes adults less polite to other people. It was conducted before modern AI chatbots became widely used, and it focused on assistants such as Siri and Alexa. This project looks at planning conversations in which the same person talks to one assistant introduced as a human and one introduced as a bot.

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

One chat is about a visit to the cinema and the other about a visit to a restaurant. In each chat, the assistant makes two scripted mistakes about the same detail, at the same points. Replies appear after a short delay, while an icon shows that the assistant is writing.

The order of the chats and the pairing of assistant and topic are balanced, which gives four versions with eight participants each:

| Version | First chat | Second chat |
| --- | --- | --- |
| A | human, cinema | bot, restaurant |
| B | bot, cinema | human, restaurant |
| C | human, restaurant | bot, cinema |
| D | bot, restaurant | human, cinema |

### What is measured

| Measure | How |
| --- | --- |
| Politeness | Greetings and polite words (such as "hi", "please", "thank you") per message |
| Frustration | Mean of the five ratings after each chat |
| Engagement | Average message length and number of messages in each chat |
| Evaluation of the assistants | Final questionnaire |
| Change in well-being | Seven ratings before the first chat and after the second |

## How to run it

TBD

## Project structure


TBD

## Author

Maria Bagińska ([MarBi361](https://github.com/MarBi361))
