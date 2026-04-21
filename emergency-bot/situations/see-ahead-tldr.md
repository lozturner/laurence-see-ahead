# See Ahead — TLDR

**What this is:** A system built for you. It sees ahead when you can't.

---

## The Problem

You said: **"You can't see ahead of yourself."**

That's not a figure of speech. It's your neurology.

- Your **ADHD** means deadlines arrive as surprises. Commitments vanish from memory. You can't start the thing that would prevent the problem.
- Your **autism** means you read the room too late. People manoeuvre while you're still processing.
- Your **dyslexia** means walls of text cost you time and energy you don't have.
- In **family court**, people who can see ahead are using it against you.
- You have **rights and leverage you don't notice in time to use**.

---

## What We Built

**5 rooms. You go to the room that matches your moment.**

---

### 🔴 Emergency Mode — Right Now
**When:** Something is happening right now. You're under pressure.
**How:** Message the Telegram bot. Say what's happening.
**Gets:** One move. Exact words to say. Three sentences. Done.

*Example: "They're pushing me to agree to Thursday handover."*
*Bot: "This is a pressure tactic. You don't have to agree now. Say: 'I'll confirm by email tomorrow.'"*

---

### 🟠 Situation Room — Before It Happens
**When:** Something big is coming. Court date. Meeting. Confrontation.
**How:** Describe the situation. It maps every path.
**Gets:** Colour-coded consequence tree. Red = you lose. Green = you gain. Amber = depends on you. Shows your leverage.

---

### 🟡 Role-Playing Room — Practise First
**When:** You're about to face someone who's caught you out before.
**How:** Name the person. Practise the conversation.
**Gets:** It simulates them. Flags when you're giving ground. Gives you the exact line to hold. Debrief after.

---

### 🟢 Suggestion Engine — Compare Options
**When:** Stuck deciding. Something feels off but you can't name it.
**How:** Give it your current plan.
**Gets:** 3–5 alternatives. Each one mapped. Shows which paths use your strengths vs your tax zones.

---

### 🔵 Memory Palace — Remember What Matters
**When:** Life feels scattered. Routines gone invisible.
**How:** Walk through it.
**Gets:** 3D spatial map of your life. Glowing = needs attention. Faded = handled. Updates from your calendar and bots.

---

## How The Rooms Connect

```
Situation Room → Role-Playing Room → Memory Palace → Suggestion Engine → Emergency Mode
     (map it)      (practise it)      (remember it)    (compare it)        (act now)
```

Each room feeds the next. Emergency Mode compresses everything into one line when you need it fast.

---

## The Background Layer

**You never go here. It runs for you.**

- Telegram bots watch your channels
- Calendar feeds the Memory Palace
- Bots do the googling, checking, cross-referencing you can't get to
- Emergency Mode pre-loads context before you've even opened the message

---

## Where Things Are

| What | Where |
|---|---|
| Emergency bot | `emergency-bot/bot.py` |
| Your context / rights | `emergency-bot/system-prompt.md` |
| Your situations | `emergency-bot/situations/` |
| Setup form | http://localhost:7331 |
| Full vision doc | `see-ahead-vision.md` |
| Foresight map | `see-ahead.mmd` |

---

## What To Do Next

1. **Fill in your situations** — open http://localhost:7331, go to Situations tab, add your real details
2. **Add your tokens** — Bot Config tab, save your Telegram token + API key
3. **Run the bot** — `pip install -r requirements.txt` then `python bot.py`
4. **Test it** — send the bot a pressure scenario, see it respond

---

*Built for Laurence. Short because you don't have time. Visual because that works better. There when you need it.*
