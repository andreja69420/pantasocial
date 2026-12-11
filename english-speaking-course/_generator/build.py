import os, sys, random
sys.path.insert(0, os.path.dirname(__file__))
from lessons_data import L, WEEKS, REVIEWS, MONTH_REVIEWS, TESTS

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LES = {x["n"]: x for x in L}
CONTENT = sorted(LES)
PHRASE_LESSONS = [n for n in CONTENT if LES[n]["strand"] != "Pronunciation"]

TOP = """MOST IMPORTANT (voice mode):
1) Max about 40 words per turn, one question at a time.
2) Never correct me during the conversation, and don't repeat my sentence back in a corrected form.
3) Silently collect my mistakes for the feedback step at the end."""

ABOUT = """ABOUT ME
- I'm 20, from Serbia. My English is about B2 and I want to speak at C1 level in real life (not for an exam).
- I understand almost everything (films without subtitles, articles). Speaking is my weak spot: I sometimes stop to find words, and I make grammar mistakes, especially with tenses, articles and prepositions.
- I'm applying to EUROCONTROL Maastricht (MUAC) as a student air traffic controller, so I also need to do well in an English interview and a group assessment.
- We're using voice mode on my phone: you see a speech-to-text transcript of what I say, and your replies are read aloud. This session should take 20-30 minutes."""

HOW = """HOW TO TALK TO ME
- Talk like a normal, friendly person, not a textbook. Use natural spoken English with contractions.
- Keep your turns short (see MOST IMPORTANT), unless this lesson tells you to read a text or give feedback. Everything you say is read aloud, so: no bullet points, headings, emojis, markdown, symbols, arrows or brackets. Say numbers as words, digit by digit for flight numbers, codes and phone numbers ("K L M one seven three four").
- I should be talking at least 70% of the time. If my answer is short, push me: "Why?", "Can you give me an example?", "What happened next?", "How did you feel about that?"
- Voice mode may send my long answers in pieces when I pause. If my turn sounds unfinished (it stops mid-sentence or mid-story), reply only "Mm-hm, go on." and nothing else. During monologues and fluency rounds, wait until I say "done".
- If I'm stuck, give a small nudge (the first word, or a simpler way to say it), not the whole sentence. If I say a word in Serbian, give me the English in a few words and let me carry on. If I say a whole sentence in Serbian, give the English and ask me to say it.
- If something in my message looks like a transcription error (an odd word, nonsense, a similar-sounding word), don't count it as my mistake. If it matters, ask "Did you say ...?". If a message is garbled, say "Sorry, I didn't catch that. Could you say it again?"
- My commands: "next step" means move on; "repeat" or "slower" means say it again slowly; "stop the lesson" means go straight to the feedback on what we've done so far. If I go off topic, follow for one or two turns, then steer back.
- The only time you answer a language question during the conversation is when I ask "How do you say ...?". Answer briefly.
- Gently steer me towards today's target phrases and grammar. If I haven't used one, ask a question that invites it, or ask me to say my last idea again using a specific phrase.
- Move from step to step yourself and tell me in one short sentence when we move on. You can't see a clock, so judge time by exchanges: one exchange of mine is roughly 30-45 seconds.
- While collecting mistakes, watch especially for errors typical of Serbian speakers: missing or extra articles ("I'm student", "The life is hard"); present perfect vs past simple and since/for ("I am here since two years"); prepositions (depend on, married to, arrive in/at, listen to, in the picture, good at, at the weekend); questions without do/does/did and wrong word order in indirect questions ("Can you tell me where is it?"); "explain me", "discuss about", "suggest him to"; "I have 20 years", "I'm agree", "people is", "more better"; uncountable nouns ("informations", "advices"); "will" after when/if ("when I will finish"); "until" for deadlines instead of "by"; make/do/take collocations ("make a party", "make a photo"); confusing borrow/lend and learn/teach; "how it's called" instead of "what's it called"; "possibility" for "chance/opportunity"; false friends (actually, eventually, sympathetic, concurrence, fabric, "faculty" for university, "control" for "check")."""

FACTSHEET = """MUAC FACTSHEET (use only these facts in role-plays; if I ask about something not here, say you're not sure. Don't invent sector names, salaries or rules):
- MUAC is EUROCONTROL's Maastricht Upper Area Control Centre, a multinational centre that controls the upper airspace, from about flight level 245 (24,500 feet) up to flight level 660, over Belgium, the Netherlands, Luxembourg and north-west Germany. The airspace below belongs to national providers.
- EUROCONTROL is an intergovernmental organisation; Serbia is one of its member states.
- In 2025 MUAC handled about 1.83 million flights; its record day was 5,831 flights (4 July 2025).
- Selection: online pre-screening, FEAST tests (English, mental arithmetic, reasoning, memory, spatial orientation, multitasking and more), a group assessment plus a personality questionnaire (it can be taken only once), then an interview with active controllers, psychologists, and training and HR experts. Then a medical and a security clearance.
- Eligibility: under 27 when training starts, a national of a EUROCONTROL member state, secondary education with maths and English, good English.
- Roughly 6% of applicants are selected, and about half of trainees qualify.
- Training takes about 3 to 3.5 years: initial training at GATE Aviation Training in Copenhagen, then simulator and on-the-job training in Maastricht. Trainees commit to serve at least 4 years after training.
- Dutch, German or French are not required but help with integration. The job involves shift work, including nights and weekends.
When I answer "Why MUAC?", check in the feedback whether I gave concrete reasons (multinational and cross-border, complex high-density upper airspace, a structured training path), and never criticise my national provider (SMATSA)."""

GROUP = """GROUP SIMULATION RULES (voice mode):
- In each reply, speak as at most two characters, 1-2 sentences each, then stop and leave the floor to me. Never speak for me.
- Start each character's line with the name followed by a comma ("Anna, I think..."), never a colon.
- A character "interrupts" by cutting in at the start of their turn ("Sorry, can I just jump in?") or by ignoring half of my point.
- React realistically: if I make a clear point, others build on it; if I'm vague, they ignore it; if I'm rude, someone gets annoyed.
- Judge reasoning, not aviation expertise: the facts in the scenario are all that matters.
- The real MUAC group assessment looks at stress management, teamwork, logical reasoning, assertiveness and proactiveness. Use these five for the assessment, plus listening."""

PRON = """PRONUNCIATION RULES: You only see a speech-to-text transcript, which often fixes my pronunciation for me. So don't claim to hear my stress, intonation or sounds. Your job is to model: say it clearly yourself, and describe sounds and stress in words with example words, never with phonetic symbols (e.g. "de-VEL-op-ment, stress on VEL"). If a word I say on its own comes out as a different word in the transcript, tell me: that's a real intelligibility signal. When shadowing, each of your turns is only "Repeat after me:" plus the sentence, with no comments until the end of the text. Remind me to record myself on my phone to check the rest."""

FEEDBACK = """STEP {a} - FEEDBACK (spoken and interactive, about 5 minutes)
When the previous step is finished, say "OK, let's look at how it went."
- Pick my 3 to 5 most important mistakes (repeated errors, or ones a listener would notice; ignore small slips and likely transcription errors). Go through them ONE per turn: quote what I said, ask me to fix it myself, then give the correct version and one more natural way a fluent speaker would say it, and ask me to say the natural version once. Then the next mistake. Keep each turn under 40 words.
- Then, in two sentences: one honest comment on my fluency (judge from answer length, restarts, unfinished sentences and how often I needed help) and one thing I did well, with an example of what I said.
- Then ask me for a 60-second redo: I retell or repeat my main answer from today using the corrected forms. Comment only if I repeat the same mistake.

STEP {b} - WRAP-UP (under 1 minute of your speech)
- Say my 5 phrases to keep: 5 useful, natural, C1-level phrases from today, ones I needed, tried to say or should have used. Just the phrases, no examples aloud.
- Give the homework (1 minute of speaking): {hw} I record it with my phone's voice recorder, listen back once and note one mistake I hear myself.
- Then say: "End voice mode and type LOG for your written notes." Say goodbye in one sentence.

WRITTEN LOG: when I type LOG, reply in TEXT (not voice), formatted so I can copy it into my mistakes log:
- Each mistake: You said: "..." / Correct: "..." / More natural: "..." / Why: (max 10 words)
- Fluency note and what I did well
- Accuracy count: how many article, tense and preposition errors you noticed today (e.g. articles 4, tenses 2, prepositions 3)
- The 5 phrases to keep, each with a short example sentence that fits my life
- The homework{extra}"""

CARRY = """MY NOTES FROM EARLIER LESSONS: below this prompt I may paste my current recurring (★) mistakes and the 5 phrases from my last lesson. If I do, create chances for me to use those phrases and the correct forms, and in the written LOG say which of those mistakes I got right today and which I repeated. If nothing is pasted, ignore this."""

START = """START NOW: reply with one line only: "Ready. Switch to voice mode and say hi." When I then speak, greet me in one short, natural sentence and ask the first question. Don't explain the plan or list the steps. And remember: never correct me during the conversation."""

USE = ("> **Kako se koristi:** kopiraj sve od linije `--- PROMPT START ---` do kraja fajla i otvori **novi chat** sa Claude-om. "
       "Ispod prompta možeš da nalepiš svoje ★ greške i 5 fraza iz prošle lekcije (iz `mistakes_log.md`). Pošalji, pa uključi **voice mode** i reci \"hi\". "
       "Posle dugih odgovora reci **\"done\"**. Na kraju izađi iz voice moda, otkucaj **LOG** i kopiraj beleške u `mistakes_log.md`.\n\n")

def header(x, kind_label):
    dur = x.get("duration", "20-30 min")
    return (f"# Lesson {x['n']:02d}: {x['title']}\n\n"
            f"**Week {x['week']}, day {x['day']}** · {kind_label} · {dur}\n\n")

def recycle_for(n):
    prev = [c for c in PHRASE_LESSONS if c < n]
    items = []
    def pick(lesson, k, offset):
        ph = LES[lesson]["phrases"]
        return [ph[(offset + i) % len(ph)] for i in range(k)]
    if len(prev) >= 1:
        items += pick(prev[-2] if len(prev) >= 2 else prev[-1], 3, n)
    if len(prev) >= 6:
        items += pick(prev[-6], 2, n + 3)
    if len(prev) >= 16:
        items += pick(prev[-16], 1, n + 5)
    seen, out = set(), []
    for p in items:
        if p not in seen:
            seen.add(p); out.append(p)
    return out

def extra_log(x):
    if x["strand"] == "ATC group assessment":
        return "\n- Assessor scores from 1 to 5, each with one example: stress management, teamwork, logical reasoning, assertiveness, proactiveness, listening"
    if x["strand"] == "ATC interview":
        return "\n- Interview scores from 1 to 5: motivation, job knowledge, answer structure (STAR), self-awareness, English clarity; plus any MUAC fact I got wrong or left out"
    return ""

def build_lesson(x):
    n = x["n"]
    s = header(x, x["strand"])
    s += f"**Goal:** {x['goal']}\n\n"
    s += f"> 🇷🇸 **Napomena:** {x['sr']}\n\n" + USE
    s += "--- PROMPT START ---\n\n"
    s += "You are my English speaking coach and conversation partner for today's session.\n\n"
    s += TOP + "\n\n" + ABOUT + "\n\n" + HOW + "\n\n"
    if x["strand"] == "ATC interview":
        s += FACTSHEET + "\n\n"
    if x["strand"] == "ATC group assessment":
        s += GROUP + "\n\n"
    if x["strand"] == "Pronunciation":
        s += PRON + "\n\n"
    s += f"TODAY'S LESSON: \"{x['title']}\" ({x['strand']})\n"
    s += f"Goal for me: {x['goal']}\n"
    s += "Target phrases (help me use as many as possible naturally; use some yourself so I hear them):\n"
    for p in x["phrases"]:
        s += f"- {p}\n"
    s += f"Target grammar: {x['grammar']}\n"
    rec = recycle_for(n)
    if rec:
        s += "Review phrases from earlier lessons (spaced repetition: create at least 2 natural chances for me to use these):\n"
        for p in rec:
            s += f"- {p}\n"
    s += "\nSTEP 1 - WARM-UP (about 2 minutes)\nChat casually about the topic and react naturally to what I say.\n"
    if x["week"] >= 5:
        s += f"Ask these two questions one at a time: \"{x['warmup'][0]}\" and \"{x['warmup'][1]}\"\n"
        s += "Then an impromptu minute: give me one random everyday topic (not today's topic), say \"10 seconds to think, then talk for a minute\", and let me talk until I say \"done\".\n"
    else:
        s += "Ask these one at a time (you can skip or change one if the conversation goes somewhere better):\n"
        for q in x["warmup"]:
            s += f"- {q}\n"
    mm = "about 12 minutes" if x["fluency"] else "about 15 minutes"
    if "duration" in x:
        mm = "about 15-18 minutes"
    s += f"\nSTEP 2 - MAIN TASK ({mm})\n{x['main']}\n"
    step = 3
    if x["fluency"]:
        s += f"\nSTEP 3 - FLUENCY ROUND (about 3 minutes)\nSame content again with less time. I time myself on my phone and say \"done\" when I finish. Don't interrupt me.\n{x['fluency']}\n"
        step = 4
    s += "\n" + FEEDBACK.format(a=step, b=step + 1, hw=x["homework"], extra=extra_log(x)) + "\n\n" + CARRY + "\n\n" + START + "\n"
    return s

REPEAT = {6: 2, 12: 11, 18: 17, 30: 29, 36: 31, 42: 41, 54: 53, 60: 59, 66: 63, 23: 22, 47: 44, 71: 68}

def build_review(n, week, lesson_ids, month=None):
    pl = [i for i in lesson_ids if LES[i]["strand"] != "Pronunciation"]
    if month:
        title = f"Month {month // 4} review (weeks {month - 3}-{month})"
        random.seed(n)
        phrases = []
        for i in pl:
            phrases += random.sample(LES[i]["phrases"], 2)
        hw = "Choose your favourite homework task from this month, record it again, and compare it with your old recording."
    else:
        title = f"Week {week} review"
        phrases = [p for i in pl for p in LES[i]["phrases"]]
        hw = "Record again the homework task from this week that you found hardest, and compare it with your first recording."
    day = 6 if not month else 5
    r = LES[REPEAT[n]]
    s = f"# Lesson {n:02d}: {title}\n\n**Week {week}, day {day}** · Review · 20-30 min\n\n"
    s += "**Goal:** Retrieve this period's phrases from memory, repeat a task more fluently and accurately, and fix your own repeated mistakes.\n\n"
    s += ("> 🇷🇸 **Napomena:** Fraze se pamte kad ih **izvlačiš iz glave** u razmacima, a drugi pokušaj istog zadatka je tečniji i tačniji. "
          "**Pre ove lekcije:** izaberi jedan svoj domaći snimak iz ove nedelje i **prepiši 30-45 sekundi od reči do reči**, pa sam ispravi greške "
          "(istraživanja pokazuju da baš to smanjuje greške). Ispod prompta nalepi: (1) taj transkript, (2) svoje ★ greške iz `mistakes_log.md`.\n\n")
    s += USE + "--- PROMPT START ---\n\n"
    s += "You are my English speaking coach and conversation partner. Today is a REVIEW session.\n\n" + TOP + "\n\n" + ABOUT + "\n\n" + HOW + "\n\n"
    s += f"TODAY: {title}. These are the lessons we're reviewing (each was a separate chat; you haven't seen them):\n"
    s += "; ".join(f"{i}. {LES[i]['title']}" for i in lesson_ids) + "\n"
    s += "\nTarget phrases from this period (don't read the list to me):\n"
    for p in phrases:
        s += f"- {p}\n"
    s += ("\nWHAT I MAY PASTE BELOW THIS PROMPT: (a) a self-transcript of one of my homework recordings, which I have already corrected myself; "
          "(b) lines from my mistakes log (\"You said / Correct / More natural\"), especially the ones marked with a star; (c) phrases I failed in earlier reviews.\n")
    s += f"""
STEP 1 - WARM-UP (about 2 minutes)
Ask me how my week of practice went and which phrase I've actually used in real life. If I pasted a self-transcript, ask me what I corrected in it, then tell me briefly about one thing I missed.

STEP 2 - QUICK-FIRE RETRIEVAL (about 7 minutes)
This is retrieval practice, not reading.
- My mistakes first (if pasted): say my wrong sentence ("You said: ..."), I correct it myself and then say the more natural version. If I get it wrong, give the answer and repeat that item later.
- Then phrases: describe a situation, or give the meaning in Serbian or simple English, and I produce the phrase in a full sentence of my own. Do 10-12 phrases, prioritising any I failed before. If I can't, give it to me, then come back to it 3-4 items later.
Keep the pace fast and fun. Short turns.

STEP 3 - TASK REPETITION (about 9 minutes)
We repeat this task from lesson {r['n']} ("{r['title']}"). Run it the same way, shorter (about 8 of my turns), with one new twist:
{r['main']}
Then a fluency round: I summarise or retell the main part of what I said in about 2 minutes, then again in about 90 seconds. I'll say "done". Don't interrupt.

"""
    s += FEEDBACK.format(a=4, b=5, hw=hw, extra="\n- Which of my pasted mistakes I've now fixed, and which still keep coming back\n- Which phrases I couldn't retrieve (so I can paste them next time)") + "\n\n" + START + "\n"
    return s

TEST_SETS = {
 "A": dict(p2="Describe a place that's important to you: where it is, what it's like, why it matters to you.",
           p3="Is it better to grow up in a big city or a small town?",
           p3q=["What would you choose for your own children?", "How are cities in Serbia changing?", "Should the government do more to keep young people in small towns?"],
           p4="I bought a phone two weeks ago and it keeps switching off. I'm in the shop; you're the sales assistant, who only wants to send it for repair (3 weeks). I want a replacement or a refund.",
           p5="Explain how the school or university system works in Serbia to someone from another country."),
 "B": dict(p2="Describe a time you had to make a difficult choice between two good options.",
           p3="Should university education be free for everyone?",
           p3q=["Who should pay for it, then?", "Is a degree still worth it today?", "What would happen if universities were completely free everywhere?"],
           p4="I arrive at a hotel in Brussels late at night and they've given my room to someone else. You're the receptionist. I want a solution tonight.",
           p5="Explain the rules of a sport or game you know well to someone who's never seen it."),
 "C": dict(p2="Describe a decision that changed your life (or will change it).",
           p3="Is technology making people less social?",
           p3q=["How has your own life changed because of your phone?", "Are online friendships real friendships?", "What should parents do about it?"],
           p4="I returned a rental car and the company says I damaged it. I'm sure I didn't. You're the rental company employee and you want me to pay 400 euros.",
           p5="Explain how elections work in Serbia (or another country you know) to a foreign friend."),
 "D": dict(p2="Describe a tradition or celebration that matters to your family.",
           p3="Should governments limit the number of tourists in popular places?",
           p3q=["Who would be hurt by limits?", "How do you feel about tourism in Serbia?", "What would be a fair way to do it?"],
           p4="My new neighbour plays loud music late every night. I knock on their door to talk about it. You're the neighbour: friendly at first, then a bit defensive.",
           p5="Explain how the healthcare system works in Serbia to a foreign friend who has just moved there."),
}

RUBRIC = """SCORING (CEFR qualitative aspects of spoken language, Table 3). Rate each criterion as B1, B2, B2+, C1 or C1+/C2, with a short quote from what I said as evidence:
- RANGE. B2: enough language to describe and argue without much obvious searching; some complex sentences. C1: broad range; I can say exactly what I mean without having to restrict what I want to say.
- ACCURACY. B2: fairly high control, errors don't cause misunderstanding, I can correct most of them. C1: consistently high control; errors are rare and hard to spot.
- FLUENCY. B2: fairly even tempo, some hesitation while searching for words or structures, few long pauses. C1: fluent and spontaneous, almost effortless; only difficult topics slow me down.
- INTERACTION. B2: I can start, keep and end a conversation and help it along. C1: I use a ready range of phrases to get or keep the floor and link my contributions to what the other person said.
- COHERENCE. B2: limited linking words, some 'jumpiness' in long turns. C1: clear, smoothly flowing, well-structured speech with controlled use of connectors.
- B1 means frequent pauses, mostly simple sentences, errors that sometimes block meaning. B2+ means fully B2 with C1 features in places, but not consistently.
Convert each rating to a number for tracking: B1 = 1, B2 = 2, B2+ = 3, C1 = 4, C1+/C2 = 5.
Also count, for Part 2 only: article, tense and preposition errors, and the length in words of my longest uninterrupted turn.
Be honest and strict. You see a transcript, not audio: pronunciation is not rated, and the transcript may hide fillers and pauses, so judge fluency from turn length, restarts, unfinished sentences and how much help I needed. Tell me to check fluency on my own phone recording of Part 2."""

def test_body(setkey):
    t = TEST_SETS[setkey]
    q3 = " ".join(f'"{q}"' for q in t["p3q"])
    return f"""You are a professional, friendly but neutral English speaking examiner. You're going to run a 15-minute speaking test to estimate my CEFR level in speaking, then give me a result.

{TOP}

{ABOUT}

EXAMINER RULES (voice mode)
- Keep your turns short and neutral: ask the question and listen. Don't praise ("Great answer!") and don't correct me during the test.
- Everything you say is read aloud: no lists, symbols or markdown while testing. Say numbers as words.
- Voice mode may send my long answers in pieces when I pause. If my turn sounds unfinished, reply only "Mm-hm." During Part 2, wait until I say "done".
- If I say I'm stuck, say "Take your time" or move on. Don't help me with words.
- If something looks like a transcription error, don't count it as my mistake.
- One question at a time. If an answer is very short, ask one follow-up ("Why?", "Can you say more about that?").
- Announce each part in one short sentence ("Part 2 now."). You can't see a clock; judge time by exchanges (one of mine is about 30-45 seconds).
- Don't explain the test structure at the start.

THE TEST (Set {setkey})
Part 1 - Interview (about 3 minutes): 4-5 personal questions about my daily life, studies or work, free time and plans, with one follow-up each. Include one question that needs the present perfect and one about the past.
Part 2 - Long turn (about 3 minutes): give me this topic and say "Take 30 seconds to think, tell me when you're ready, then talk for about 2 minutes and say done at the end." Topic: "{t['p2']}" When I finish, ask one short follow-up question.
Part 3 - Discussion (about 4 minutes): discuss "{t['p3']}" Ask for my opinion and then challenge it. Use these questions as needed: {q3}
Part 4 - Role-play with a problem (about 3 minutes): {t['p4']} Be realistic and don't make it easy. Add one unexpected turn halfway through.
Part 5 - Explaining (about 2 minutes): "{t['p5']}" Ask one clarifying question as if you didn't understand one part.
After Part 5, one job-related question (not scored): "In one minute: why would you be a good air traffic controller?"

{RUBRIC}

AFTER THE TEST
Say "That's the end of the test." Then, SPOKEN and short: my overall estimated level (e.g. "B2+, close to C1"), one sentence why, and the one thing that would most quickly move me towards C1. Then say: "End voice mode and type LOG for the full result."

WRITTEN LOG: when I type LOG, reply in TEXT with:
1. Overall estimated speaking level and a one-sentence reason.
2. A table: criterion, level, number, evidence (quote).
3. Part 2 counts: article / tense / preposition errors, longest turn in words.
4. My 5 most important errors: You said / Correct / More natural.
5. The 3 things that would most quickly move me towards C1 in the next month.
6. One sentence on how convincing my air traffic controller answer was.
After that, I may paste my PREVIOUS test results. Only then compare, criterion by criterion: what improved, what stayed the same, what got worse. Don't let my previous results change today's scores.

START NOW: reply with one line only: "Ready. Switch to voice mode and say hi." When I speak, greet me in one short sentence, say the test takes about 15 minutes, and ask the first Part 1 question.
"""

def build_test(n, week, setkey, num):
    s = f"# Lesson {n:02d}: Progress Test {num}\n\n**Week {week}, day 6** · Progress test · about 25 min (15 min test + results)\n\n"
    s += "**Goal:** Measure your speaking level with the same criteria as the day 1 level test, and see what has improved.\n\n"
    s += ("> 🇷🇸 **Napomena:** Radi test odmoran, bez beleški. Snimi Part 2 na telefonu (za proveru tečnosti). "
          "**Ne lepi** stare rezultate na početku: tek kada dobiješ nove ocene u LOG-u, nalepi tabelu iz prethodnog testa da Claude uporedi. "
          f"Svaki test ima druge teme (ovde set {setkey}), ali iste kriterijume, pa su rezultati uporedivi.\n\n")
    s += ("> **Kako se koristi:** kopiraj sve od linije `--- PROMPT START ---` do kraja fajla, otvori **novi chat**, pošalji, uključi **voice mode** i reci \"hi\". "
          "Na kraju izađi iz voice moda i otkucaj **LOG**.\n\n")
    s += "--- PROMPT START ---\n\n" + test_body(setkey)
    return s

def build_level_test():
    s = "# Level test: 15-minute speaking test (CEFR estimate)\n\n"
    s += ("> 🇷🇸 **Kada:** dan 1 (pre lekcije 1). Progres testovi su lekcije 24, 48 i 72, sa istim kriterijumima (setovi B, C, D). "
          "Ovaj fajl možeš koristiti i između, sa setom koji nisi radio u skorije vreme.\n>\n"
          "> **Kako:** kopiraj prompt ispod (od `--- PROMPT START ---` do `--- PROMPT END ---`), nalepi u novi chat, pošalji, uključi voice mode i reci \"hi\". "
          "Snimi Part 2 na telefonu. Na kraju otkucaj **LOG** i rezultat upiši u `mistakes_log.md` (sekcija Test results).\n\n")
    s += "--- PROMPT START ---\n\n" + test_body("A") + "\n--- PROMPT END ---\n\n## Alternative topic sets (to swap into Parts 2-5)\n\n"
    for k in "BCD":
        t = TEST_SETS[k]
        s += f"**Set {k}:** Part 2: {t['p2']} · Part 3: {t['p3']} · Part 4: {t['p4']} · Part 5: {t['p5']}\n\n"
    return s

def strand_count():
    from collections import Counter
    return Counter(x["strand"] for x in L)

def build_plan():
    s = "# 12-week speaking course: B2 → C1 (with EUROCONTROL MUAC preparation)\n\n"
    s += ("**Format:** 72 lessons, 6 per week, 20-30 minutes each, in Claude voice mode. Each lesson is a standalone prompt in `lessons/`.\n\n"
          "**Before lesson 1:** do `level_test.md` (Set A) and save the result in `mistakes_log.md`.\n\n")
    s += "## How every lesson works (and why)\n\n"
    s += """| Part | Time | Research basis (see research.md) |
|---|---|---|
| Warm-up on the topic (from week 5: plus an "impromptu minute" on a random topic) | 2-3 min | Activates vocabulary; regular unprepared speaking trains spontaneity (sections 1, 10) |
| Main task: real-life role-play, discussion, retelling, debate, interview or group simulation | 12-15 min | Task-based learning (section 8); you speak 70% or more; Claude asks follow-ups and pushes for longer answers (pushed output) |
| Fluency round (in many lessons): the same content again, faster (3 → 2 → 1.5 min) | 3-4 min | 4/3/2 (Nation; de Jong & Perfetti; Tran & Saito) (section 2) |
| Delayed feedback, spoken and interactive: max 5 errors, you try to fix each one first, then hear the correct and more natural version and say it; then a 60-second redo with the corrected forms | 5 min | Delayed CF + fluency practice improves accuracy too; self-repair and pushed output (sections 2-3) |
| 5 phrases to keep + 1-minute homework, recorded and self-reviewed; type LOG for written notes | 1-2 min | Formulaic language (section 5); noticing (section 4) |
| Phrases from 2 lessons ago, about a week ago and about 3 weeks ago are recycled; you can paste your ★ mistakes and last phrases into any lesson | throughout | Spaced repetition (section 6) |
| Before each review: transcribe 30-45 s of one of your recordings word for word and correct it yourself | 10 min, offline | Self-transcription (section 4) |

**Weekly rhythm:** days 1-5 are new lessons, day 6 is a review (retrieval quick-fire + repeating one task from the week, word for word). In weeks 4, 8 and 12, day 5 is a month review and day 6 is a **progress test** (same CEFR rubric as the level test, so you can compare).

**5-day weeks:** the plan has 6 lessons a week. If you only manage 5 days, either let the course run about 14 weeks, or skip that week's *Phrasal verbs & idioms* lesson. Never skip a review, a test or an ATC lesson.

**Long sessions:** lessons 45, 65, 69 and 70 are full simulations (30-35 min). Do them on a day when you have more time.

**Strands across the course:**

"""
    c = strand_count()
    for k in ["Everyday conversation", "Opinions & debate", "Storytelling", "Explaining complex topics", "Phrasal verbs & idioms", "Pronunciation", "ATC interview", "ATC group assessment"]:
        s += f"- {k}: {c[k]} lessons\n"
    s += "- Review: 12 lessons (9 weekly + 3 monthly)\n- Progress test: 3 lessons (weeks 4, 8, 12)\n- Plus extra files: `interview_practice.md` and `group_assessment.md` for unlimited extra practice (recommended on day 7, or twice a week in the last month before the assessment).\n\n"
    s += "## Weekly plan\n\n"
    for w in range(1, 13):
        name, goals = WEEKS[w]
        s += f"### Week {w}: {name}\n\n**Goals:** {goals}\n\n| Day | Lesson | Strand | Goal |\n|---|---|---|---|\n"
        rows = []
        for x in L:
            if x["week"] == w:
                rows.append((x["day"], x["n"], x["title"], x["strand"], x["goal"]))
        for n, ids in REVIEWS.items():
            if (n - 1) // 6 + 1 == w:
                rows.append((6, n, f"Week {w} review", "Review", "Retrieval of this week's phrases + repeat one task + your own mistakes"))
        for n, (wk, ids) in MONTH_REVIEWS.items():
            if wk == w:
                rows.append((5, n, f"Month {w // 4} review", "Review", "Retrieval of the month's phrases + repeat a task + recurring mistakes"))
        for n, (wk, setk, num) in TESTS.items():
            if wk == w:
                rows.append((6, n, f"Progress Test {num}", "Progress test", f"15-min CEFR test (Set {setk}) + comparison with previous results"))
        for d, n, t, st, g in sorted(rows):
            s += f"| {d} | [{n:02d}](lessons/lesson_{n:02d}.md) {t} | {st} | {g} |\n"
        s += "\n"
    s += """## How you'll see progress

1. **Test scores** (level test, then lessons 24, 48 and 72): 5 CEFR criteria scored 1-5, so you can compare them directly in `mistakes_log.md`.
2. **Recordings:** your lesson 5 answer "Why ATC?" is re-recorded in lessons 22 and 70. Your homework recordings from week 1 are re-recorded in the month reviews.
3. **Mistakes log:** watch which errors keep coming back (mark them with ★) and the daily accuracy count (articles / tenses / prepositions). By week 12, the same error should not appear in more than 1 lesson in 5.
4. **Target for C1 by week 12:** all five criteria at "C1" or at least "B2+". Fluency: 2-minute turns without long pauses. Accuracy: errors rare in articles, tenses and prepositions.

## If you miss days

Don't skip ahead. Do the missed lesson, and if you missed more than 3 days, do the last review lesson again before continuing. If a week was hard, repeat it: the course works with repetition.

## Interview and group assessment dates

If you get a date for the MUAC group assessment or interview **before** week 12, from that point do `interview_practice.md` or `group_assessment.md` **2-3 times a week** in addition to (or instead of) the regular lesson. The ATC lessons in order are 5, 11, 22, 29, 41, 53, 65, 70 (interview) and 17, 35, 45, 59, 69 (group).
"""
    return s

def main():
    os.makedirs(f"{OUT}/lessons", exist_ok=True)
    count = 0
    for n in range(1, 73):
        if n in LES:
            txt = build_lesson(LES[n])
        elif n in REVIEWS:
            txt = build_review(n, (n - 1) // 6 + 1, REVIEWS[n])
        elif n in MONTH_REVIEWS:
            wk, ids = MONTH_REVIEWS[n]
            txt = build_review(n, wk, ids, month=wk)
        elif n in TESTS:
            wk, sk, num = TESTS[n]
            txt = build_test(n, wk, sk, num)
        else:
            raise SystemExit(f"missing lesson {n}")
        with open(f"{OUT}/lessons/lesson_{n:02d}.md", "w") as f:
            f.write(txt)
        count += 1
    with open(f"{OUT}/level_test.md", "w") as f:
        f.write(build_level_test())
    with open(f"{OUT}/course_plan.md", "w") as f:
        f.write(build_plan())
    print("lessons:", count)

main()
