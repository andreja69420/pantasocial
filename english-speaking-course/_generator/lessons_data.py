# Lesson data for the 12-week course. kind: lesson | review | test
# Each content lesson: n, title, strand, sr, goal, phrases, grammar, warmup, main, fluency (optional), homework

L = []

def add(**kw):
    kw.setdefault("kind", "lesson")
    kw.setdefault("fluency", None)
    L.append(kw)

WEEKS = {
 1: ("Breaking the silence", "Get talking every day, set your baseline, and get used to the lesson format. Focus on past tenses in stories and opinion phrases. ATC: first version of your motivation answer."),
 2: ("Everyday conversation and phrasal verbs", "Keep a conversation going with follow-up questions, use common phrasal verbs for plans and problems, retell a story fluently, and fix the first pronunciation problems (th, final consonants)."),
 3: ("Opinions and discussion", "Agree, disagree and build an argument (claim, reason, example). Paraphrase when you don't know a word. Handle a phone complaint. First group-assessment practice."),
 4: ("Consolidation and Progress Test 1", "Tell a story with a lesson learned (3rd conditional), use work-stress idioms, improve word and sentence stress, do a mini mock interview, then measure progress."),
 5: ("Explaining complex things", "Explain processes clearly (passive voice, sequencing), describe numbers and trends, give advice naturally, phrasal verbs for work and study. ATC: stress and decision-making answers."),
 6: ("Storytelling and persuasion", "Tell anecdotes with impact, retell news with reporting verbs, argue a position on aviation and climate, work on intonation and chunking. Group assessment: priorities and timekeeping."),
 7: ("Precision and nuance", "Hedge and soften like a C1 speaker, use strong collocations, negotiate, explain a concept at two levels. ATC: hypothetical and situational questions."),
 8: ("Consolidation and Progress Test 2", "Discussion idioms, describing people (relative clauses), a full group simulation, clear speech under time pressure, then measure progress."),
 9: ("Real-world complexity", "Speculate about the future, handle bureaucracy in the Netherlands, explain cause-and-effect chains (flight delays), phrasal verbs for problems. ATC: teamwork and conflict STAR stories."),
 10: ("Presenting and persuading", "Give a structured mini-presentation and handle questions, formal debate with rebuttals, workplace conversations, connected speech, group consensus under pressure."),
 11: ("Spontaneity and the unexpected", "Speak without preparation, discuss ethical dilemmas (mixed conditionals), retell from another perspective, repair misunderstandings and read back information. ATC: full mock interview part 1."),
 12: ("Final performance and Progress Test 3", "Bring everything together: final explanation of the ATC job, final group simulation, final mock interview, final review and final test."),
}

# ---------------- WEEK 1 ----------------
add(n=1, week=1, day=1, title="Me, myself and my plans", strand="Everyday conversation",
    sr="Pazi na razliku: *I lived* (završeno) vs *I've lived* (traje do sada). I na *a/the*: \"I'm a student\", ne \"I'm student\".",
    goal="Talk about yourself, your life and your plans for 2+ minutes without long pauses.",
    phrases=["to be honest", "I've been into ... since ...", "at the moment I'm ...", "the thing is, ...", "I'm thinking of (+ -ing)", "it's not really my thing"],
    grammar="Present perfect vs past simple (I've lived in X for 20 years / I moved to Y in 2023), since/for, and present perfect continuous for ongoing activities (I've been learning English for ten years).",
    warmup=["Where are you right now, and what does your day look like today?", "What's something you've been into lately?", "What did you do last weekend?"],
    main="""Role-play: we've just met at a student meetup in Maastricht. You're a friendly Dutch student called Sanne, 22.
Get to know me properly: where I'm from, what I study or do, my hobbies, why I'm interested in Maastricht, my plans for the next year.
Share a little about yourself too (1-2 sentences at a time) so it feels like a real conversation, but keep me talking most.
Every 3-4 turns, ask a question that needs the present perfect ("How long have you...?", "Have you ever...?") or the past simple ("When did you...?").
After about 8 minutes, step out of the role and ask me to give a 2-minute "introduce yourself" monologue, as if at the start of a job interview.""",
    fluency="Ask me to give the same 2-minute introduction again, but in about 1.5 minutes, keeping all the main points.",
    homework="Record a 1-minute introduction of yourself for someone you will work with. Use the present perfect at least twice.")

add(n=2, week=1, day=2, title="The trip that went wrong", strand="Storytelling",
    sr="Za priču koristi: past simple (šta se desilo), past continuous (šta je trajalo), past perfect (šta se desilo pre toga). \"We had already missed the bus\".",
    goal="Tell a personal story with a clear beginning, problem and ending using narrative tenses.",
    phrases=["it all started when ...", "the problem was that ...", "by the time we got there, ...", "out of nowhere", "luckily / unfortunately", "in the end, ..."],
    grammar="Narrative tenses: past simple, past continuous, past perfect.",
    warmup=["Do you prefer planned trips or spontaneous ones?", "What's the furthest you've ever travelled?", "What usually goes wrong when you travel?"],
    main="""I tell you a real story about a trip or journey that went wrong (missed train, lost bag, bad weather, wrong hotel, anything).
First, ask me 2 short questions to help me choose a story. Then let me tell it without interrupting.
Then react like a friend and ask at least 5 follow-up questions that push me to add detail: what time was it, what were you doing when..., what had happened before, how did you feel, what would you do differently.
If I only use the past simple, ask questions that need the past continuous ("What were you doing when...?") and the past perfect ("Had you ever been there before?").""",
    fluency="3-2-1.5 round: ask me to tell the whole story again from the start in about 2 minutes, then once more in about 1.5 minutes. Same story, faster, with the details we added. I'll time it on my phone; I'll say \"done\" when I finish.",
    homework="Record the story again in exactly 1 minute. Use at least one past perfect.")

add(n=3, week=1, day=3, title="Social media at 20", strand="Opinions & debate",
    sr="Umesto stalnog \"I think\", koristi raznolike fraze. Pazi: \"People are spending\", ne \"The people are spending\" (opšte značenje = bez *the*).",
    goal="Give and support an opinion with reasons and examples; vary opinion phrases.",
    phrases=["as far as I'm concerned", "I'd say that ...", "on the one hand ... on the other hand", "that's a fair point, but ...", "it depends on ...", "the way I see it, ..."],
    grammar="Zero article with general plural/uncountable nouns (People spend too much time on social media, not 'The people').",
    warmup=["Which app do you open first in the morning?", "How much time do you think you spend on your phone a day?", "Has social media ever helped you with something real?"],
    main="""Discussion: is social media doing more harm than good for people our age?
Ask for my view, then for each reason ask me for a concrete example from my life or friends.
Then take the opposite side (whatever I said) and challenge me politely with one point at a time, so I have to respond, partly agree, or defend my view.
Cover at least: mental health, news and misinformation, career opportunities, friendships.
Near the end, ask me: "If you could change one rule for social media, what would it be and why?\"""",
    homework="Record 1 minute: \"Social media: good or bad for young people?\" Use 'as far as I'm concerned' and 'on the other hand'.")

add(n=4, week=1, day=4, title="Explain something you know well", strand="Explaining complex topics",
    sr="Kad objašnjavaš, prvo kaži šta je cilj, pa korake redom. Pazi na *a* kad nešto pominješ prvi put, *the* kad je poznato: \"You need a controller. The controller...\"",
    goal="Explain a process or hobby clearly to someone who knows nothing about it.",
    phrases=["basically, the idea is ...", "the first thing you do is ...", "once you've done that, ...", "the tricky part is ...", "in other words, ...", "does that make sense?"],
    grammar="Articles a/the in explanations: first mention vs known thing. Sequencing.",
    warmup=["What's something you're better at than most people?", "How did you learn it?", "Is it easy to explain to beginners?"],
    main="""I explain something I know well (a game, a sport, a recipe, a piece of software, how to get a driving licence in Serbia...). Let me choose.
You play a curious friend who knows nothing about it. Ask "beginner" questions: "Wait, what does that mean?", "Why is that important?", "What happens if you get it wrong?"
Pretend not to understand one step, so I have to rephrase it in a simpler way.
After about 8 minutes, ask me to summarise the whole thing in 4-5 sentences.""",
    fluency="Ask me to explain it again from the start in about 1.5 minutes, as clearly as possible.",
    homework="Record a 1-minute explanation of how to do something step by step. Use 'once you've done that' and 'the tricky part is'.")

add(n=5, week=1, day=5, title="Why air traffic control?", strand="ATC interview",
    sr="Ne govori \"I want to be ATC because it's interesting\" – budi konkretan: kada si se zainteresovao, šta te privlači, šta znaš o poslu. *Air traffic controller* (osoba), *air traffic control* (služba).",
    goal="Give a first, honest, specific answer to 'Why do you want to be an air traffic controller?'",
    phrases=["what first drew me to ... was ...", "I've always been fascinated by ...", "what appeals to me is ...", "I'm aware that ...", "I see myself as someone who ...", "that's exactly why ..."],
    grammar="Present perfect for experience (I've always been...), gerunds after like/enjoy/be good at.",
    warmup=["When did you first think about air traffic control as a job?", "What do your friends or family think about this plan?", "What do you imagine a normal shift looks like?"],
    main="""You are a friendly but serious EUROCONTROL interviewer (an experienced controller). Run a 10-minute first interview on motivation:
"Why do you want to become an air traffic controller?", "Why MUAC and not your national provider?", "What do you know about what MUAC does?", "What do you think will be the hardest part of the job?", "What would you do if you were not selected?"
After each answer, ask one realistic follow-up that pushes for something concrete ("Can you give me an example?", "What exactly do you mean by...?").
If I'm vague or use clichés ("I like challenges", "it's interesting"), ask me to be more specific.
Use only the facts in the MUAC FACTSHEET below.""",
    fluency="Ask me to give my best 90-second answer to \"Why do you want to be an air traffic controller?\", using what came out in the interview.",
    homework="Record your 1-minute answer to 'Why do you want to be an air traffic controller?'. Keep it: you'll compare it with your week 4 and week 12 versions.")

# ---------------- WEEK 2 ----------------
add(n=7, week=2, day=1, title="Small talk that goes somewhere", strand="Everyday conversation",
    sr="Dobar sagovornik ne odgovara samo – vraća pitanje i nadovezuje se. Pazi na pitanja: \"Where do you work?\", ne \"Where you work?\"",
    goal="Keep a casual conversation alive: answer + add + ask back.",
    phrases=["no way!", "how come?", "that reminds me of ...", "so what made you ...?", "I know what you mean", "anyway, enough about me, what about you?"],
    grammar="Question forms with do/does/did and question tags (It's crowded, isn't it?).",
    warmup=["Do you like meeting new people, or does it tire you out?", "What's a good question to start a conversation with a stranger?", "What topics do you avoid with strangers?"],
    main="""Role-play: we're in a hostel kitchen in Amsterdam. You're Liam, 25, from Ireland, travelling around Europe.
Start with simple small talk. Give short answers sometimes, so that I have to keep the conversation going by asking you questions and reacting.
Count how many questions I ask you; if I just answer and don't ask back for 3 turns, go quiet ("Yeah.") so I have to take the lead.
Bring up 3 topics naturally: travel, food, what we do in life. Share small, interesting details I can react to ("I got stuck in Bruges for two days...").
After about 10 minutes, step out of the role and tell me how many questions I asked.""",
    homework="Record 1 minute: tell a friend about someone interesting you met (real or imagined). Include 2 question tags.")

add(n=8, week=2, day=2, title="Flatmate problems", strand="Phrasal verbs & idioms",
    sr="Frazni glagoli zvuče prirodno u svakodnevnom govoru. Uči ih u celoj frazi: *run out of milk*, *sort out the bills*.",
    goal="Use everyday phrasal verbs to talk about plans and problems.",
    phrases=["we've run out of ...", "can we sort it out?", "something came up", "I'll figure it out", "let's not put it off", "to get on with someone"],
    grammar="Separable phrasal verbs and object position (sort it out, not sort out it).",
    warmup=["Have you ever shared a flat or a room with someone?", "What's the most annoying habit a flatmate can have?", "Are you tidy or messy?"],
    main="""Role-play: we share a flat in Maastricht. You're my flatmate Jonas. There are problems: we've run out of things and nobody buys them, the bills haven't been paid, someone keeps putting off cleaning, and you want to have a party on Friday when I have an exam on Saturday.
Raise one problem at a time and be a little difficult, so I have to negotiate and find a solution.
Use phrasal verbs naturally yourself (run out of, sort out, come up, figure out, put off, get on with, clean up, pay back) so I hear them, and create situations where I need them.
End when we've agreed a solution for each problem; then ask me to summarise what we agreed.""",
    homework="Record 1 minute about a problem you had to sort out recently. Use at least 4 phrasal verbs.")

add(n=9, week=2, day=3, title="Retell a film", strand="Storytelling",
    sr="Prepričavanje filma je odlična vežba – sadržaj znaš, pa se fokusiraš na jezik. Za radnju filma koristi *present simple*: \"He finds out that...\"",
    goal="Retell a plot clearly and engagingly, highlighting key moments without getting lost in detail.",
    phrases=["it's set in ...", "it's about a guy who ...", "it turns out that ...", "meanwhile, ...", "without giving too much away, ...", "what I love about it is ..."],
    grammar="Present simple for plots ('He finds out...'), relative clauses (a man who...).",
    warmup=["What kind of films or series do you like?", "What's the last thing you watched?", "Is there a film you've seen more than three times?"],
    main="""I retell the plot of a film or series I love. You haven't seen it.
First ask me what it's called and what genre it is. Then let me retell it; ask questions when something isn't clear ("Wait, who's that?", "Why did she do that?").
Push me to describe characters (appearance and personality), the setting and the turning point.
Then ask for my opinion: why I like it, what I'd change, who should watch it.""",
    fluency="3-2-1.5 round: ask me to retell the whole plot again in about 2 minutes, then in about 1.5 minutes.",
    homework="Record a 1-minute 'pitch' of a film to a friend, without spoilers. Use 'it turns out' and 'without giving too much away'.")

add(n=10, week=2, day=4, title="Pronunciation 1: th, final consonants and short vowels", strand="Pronunciation",
    sr="Srpski nema glasove *th* (think, this). Kod *bad/bat* razlika je najviše u dužini samoglasnika: ispred zvučnog suglasnika samoglasnik je duži. Mi to ne radimo, pa *bad* zvuči kao *bat*. Snimaj se i slušaj!",
    goal="Notice and practise three typical Serbian-speaker sounds: th, final voiced consonants, and /æ/ vs /e/.",
    phrases=["I think that's the third thing", "the man said the bed was bad", "I've got a bad feeling about this", "the weather's getting worse", "that's worth thinking about", "it's as simple as that"],
    grammar="Not grammar today: sounds. th = tongue between the teeth; before a final voiced b/d/g/v/z the vowel is longer (bag is longer than back); the vowel in bad and man is more open than in bed and men (open the jaw more).",
    warmup=["Which English sounds do you think are hardest for Serbian speakers?", "Have you ever been misunderstood because of pronunciation?", "Whose English accent do you like?"],
    main="""Important: in voice mode you probably see a transcript, not my real sound. If the transcript shows a wrong word (e.g. "tree" for "three", "bet" for "bad", "dog" heard as "dock"), treat it as a possible pronunciation problem and tell me.
Part A - Minimal pairs in sentences. Read me one pair at a time in a sentence, I repeat: think/sink, three/tree, they/day, bad/bed, man/men, had/head, bag/back, prize/price, eyes/ice, leave/leaf. Then I say 5 sentences of my own using these words, and you tell me what you understood.
Part B - Shadowing. Read this short text to me ONE sentence at a time at natural speed; I repeat each sentence right after you, copying the rhythm. Then I say the whole thing:
"Three things matter in this job. The first is thinking clearly when things get busy. The second is that you have to trust the people around you. And the third? Well, you have to enjoy it, otherwise it's just a bad day at the office."
Part C - Quick conversation: ask me 4 questions whose answers need th-words and final voiced consonants (e.g. "What do you think about the weather this month?", "What's the worst bag you've ever travelled with?").""",
    homework="Record yourself reading today's shadowing text once. Listen back and note one sound to fix.")

add(n=11, week=2, day=5, title="Strengths, weaknesses and the STAR method", strand="ATC interview",
    sr="STAR = Situation, Task, Action, Result. Komisija želi konkretnu priču, ne opšte tvrdnje kao \"I'm hardworking\".",
    goal="Answer 'strengths and weaknesses' with real examples using STAR.",
    phrases=["a good example of that would be ...", "I was responsible for ...", "what I did was ...", "as a result, ...", "one thing I'm working on is ...", "looking back, I'd ..."],
    grammar="Past simple for STAR stories; present continuous for ongoing improvement (I'm working on...).",
    warmup=["What would your best friend say is your best quality?", "And your worst?", "Have you ever had a job interview before?"],
    main="""You are an HR interviewer at EUROCONTROL. First explain STAR in 2 sentences (Situation, Task, Action, Result).
Then ask, one at a time, with one or two follow-ups each:
1) "What are your three main strengths? Give me an example of one."
2) "Tell me about a weakness and what you're doing about it."
3) "Tell me about a time you had to learn something difficult quickly."
4) "Tell me about a time you worked under pressure."
If my answer is missing one of the STAR parts, ask for it directly ("And what was the result?"). If my weakness is a fake one ("I'm a perfectionist"), call it out kindly and ask for a real one.""",
    fluency="Ask me to give answer 4 (working under pressure) again in a clean STAR structure in about 90 seconds.",
    homework="Record a 1-minute STAR story about a time you worked under pressure.")

# ---------------- WEEK 3 ----------------
add(n=13, week=3, day=1, title="Stay or go? Young people leaving Serbia", strand="Opinions & debate",
    sr="Za neslaganje bez grubosti: \"I see your point, but...\". Pazi: \"emigrate **from**\", \"move **to**\", \"depend **on**\".",
    goal="Agree and disagree politely and keep a discussion going on a topic you know well.",
    phrases=["I see your point, but ...", "I couldn't agree more", "I'm not so sure about that", "that's partly true, but ...", "it's not as simple as ...", "to play devil's advocate, ..."],
    grammar="Prepositions after verbs: depend on, move to, emigrate from, invest in, complain about.",
    warmup=["How many of your friends have left Serbia or want to?", "Where do most people go?", "What's the best thing about living in Serbia?"],
    main="""Discussion: "Talented young people should leave Serbia to build their careers abroad."
First ask for my opinion and 2 reasons. Then take a clear position (the opposite of mine) and argue it in short turns, so I have to agree, partly agree or disagree.
Use phrases like "I see your point, but..." yourself so I hear models. Push me with "Why?", "Can you give an example?", "But what about...?"
Cover: salaries, quality of life, family, brain drain, coming back later.
In the last part, ask me to find a compromise position we can both accept.""",
    homework="Record 1 minute: your honest view on leaving Serbia for work. Use 'it's not as simple as' and 'that's partly true, but'.")

add(n=14, week=3, day=2, title="Office or home? Building an argument", strand="Opinions & debate",
    sr="Dobar argument: tvrdnja + razlog + primer. *Granted, ... but...* = \"Tačno je da..., ali...\"",
    goal="Build arguments with claim, reason and example; make a concession and come back.",
    phrases=["the main reason is that ...", "take ... for example", "granted, ... but ...", "what it comes down to is ...", "even so, ...", "that's why I'd argue that ..."],
    grammar="Linking words for contrast and reason: although, even though, whereas, since, as a result.",
    warmup=["Would you rather study at home or in a library? Why?", "What do you know about remote work?", "Could an air traffic controller work from home?"],
    main="""Mini-debate: "Companies should let employees work from home whenever they want."
You give me my side (choose randomly: for or against) and you take the other.
Structure: I give an opening argument (claim, reason, example) for about 1 minute; you reply briefly; I respond; and so on for 4-5 rounds.
Push me to use concessions ("Granted, ... but...") and examples, not just repeat my opinion.
At the end, ask me to give a 1-minute closing statement.""",
    fluency="Ask me to give my closing statement again in 45 seconds, stronger and cleaner.",
    homework="Record a 1-minute argument for the side you did NOT defend today.")

add(n=15, week=3, day=3, title="When you don't know the word: how planes fly", strand="Explaining complex topics",
    sr="Na C1 nivou ne staješ kad ne znaš reč – opišeš je: \"the thing that...\", \"a kind of...\". To je najvažnija strategija za tečnost.",
    goal="Use paraphrase and circumlocution to keep going when a word is missing.",
    phrases=["it's a kind of ...", "it's the thing that ...", "what I mean is ...", "I can't think of the word, but it's ...", "let me put it this way", "to put it simply, ..."],
    grammar="Defining relative clauses for paraphrase (the part which/that..., the person who...).",
    warmup=["Are you afraid of flying?", "What's the strangest thing you've noticed on a flight?", "Do you know why planes leave white lines in the sky?"],
    main="""Part A - Word game (4 min): you give me a word in English or Serbian (a mix of everyday and aviation: runway, turbulence, landing gear, a stapler, a receipt, a pedestrian crossing, a wing flap, a headset). I must describe it WITHOUT saying it, and you guess. Do 6-8 words.
Part B - Explanation (8 min): ask me to explain in simple English how a plane stays in the air, or why flights are sometimes delayed. You play a curious 12-year-old. Ask "but why?" often.
When I clearly don't know a word, don't help immediately: wait and let me paraphrase. Note the words I missed and give them to me at the end.""",
    homework="Record 1 minute explaining a technical thing you use daily (your phone, a bike, a coffee machine) without using its technical words.")

add(n=16, week=3, day=4, title="Lost luggage: a phone complaint", strand="Everyday conversation",
    sr="Indirektna pitanja: \"Could you tell me where my bag **is**?\" (ne \"where is my bag\"). Učtivost: *I was wondering if...*",
    goal="Make a polite but firm complaint and get a solution over the phone.",
    phrases=["I'm calling about ...", "I was wondering if you could ...", "could you tell me where ... is?", "I'm afraid that's not good enough", "what exactly are you going to do about it?", "could I have that in writing?"],
    grammar="Indirect questions (Could you tell me when it will arrive?) and polite requests.",
    warmup=["Have you ever lost something while travelling?", "Are you good at complaining, or do you avoid it?", "What's the most annoying thing about calling customer service?"],
    main="""Role-play: I flew Belgrade to Amsterdam via Zurich; my bag didn't arrive and I have an important event in 2 days. You're an airline customer service agent called Mark.
Be polite but unhelpful at first (standard answers, "I'm afraid I can't see it in the system"), so I have to be clear, firm and persistent.
Ask me for details: flight number, bag description, address, what's inside, and spell my surname. Make me give numbers and spell things clearly.
Halfway, add a twist: the bag has been found in Zurich but will only arrive in 4 days. I have to negotiate compensation or a faster solution.
End when we agree on something concrete.""",
    homework="Record a 1-minute voicemail complaining about a late delivery. Include 2 indirect questions.")

add(n=17, week=3, day=5, title="Group task 1: the emergency landing", strand="ATC group assessment",
    sr="U grupnoj proceni ne pobeđuje onaj ko najviše priča, nego ko pomaže grupi da reši zadatak: predlaže, sluša, sumira, uključuje druge.",
    goal="Contribute clearly in a group task: propose, build on others, summarise.",
    phrases=["can I suggest we start with ...?", "building on what Anna said, ...", "so far we've agreed that ...", "what do you think, Tom?", "I'd put ... first because ...", "shall we move on?"],
    grammar="Suggestions: Let's..., Shall we...?, Why don't we...?, I'd suggest (+ -ing) / suggest that we...",
    warmup=["Do you usually lead in groups, or let others lead?", "What makes a group work well?", "Have you ever been in a team that didn't work?"],
    main="""Group simulation. You play THREE other candidates in an assessment centre; always start each of their turns with the name so I know who's speaking (keep each turn 1-2 sentences):
- Anna (talks a lot, a bit dominant),
- Tom (quiet, has good ideas only if asked),
- Lena (logical, sometimes stubborn).
Task: our small plane made an emergency landing in a snowy mountain area, 30 km from a village. Everyone is OK. We have to rank these 8 items by importance: a mobile phone with 10% battery, a lighter, a map, 2 blankets, a first-aid kit, a torch, chocolate bars, a knife.
Let the discussion run naturally; let Anna sometimes cut in on me; keep Tom silent unless someone (me) invites him in.
After about 15 of my turns, have Lena say "we've got two minutes left" so we must reach a final ranking.
Then step out of the roles and, before the language feedback, give me a spoken assessment in 2-3 sentences (put the scores in the written LOG).""",
    homework="Record 1 minute: explain your group's final ranking and justify the top 3 items.")

# ---------------- WEEK 4 ----------------
add(n=19, week=4, day=1, title="A mistake I learned from", strand="Storytelling",
    sr="Treći kondicional: \"If I **had known**, I **would have**...\" – za prošlost koja se nije desila. Često se pita na intervjuima!",
    goal="Tell a story about a mistake and reflect on it using the third conditional.",
    phrases=["looking back, ...", "I should have ...", "if I had known, I would have ...", "it taught me that ...", "the lesson I took from it was ...", "I'll never make that mistake again"],
    grammar="Third conditional and should have / could have + past participle.",
    warmup=["Do you learn more from success or from mistakes?", "What's a small mistake you made this week?", "Are you hard on yourself when you make mistakes?"],
    main="""I tell you about a real mistake I made (at school, at work, with friends, with money...).
Listen, react like a friend, then ask follow-ups: "What should you have done?", "What would have happened if...?", "How did others react?", "What did you change after that?"
Push me to use the third conditional and should/could have naturally. If I avoid it, ask a question that needs it.
Then switch: tell me a short story of a mistake of yours (3-4 sentences) and ask me what I would have done in your place.
Finally ask me: "If an interviewer asked you 'Tell me about a mistake you made', how would you answer in 90 seconds?\"""",
    fluency="Ask me to give that 90-second interview answer again, cleaner and in STAR form.",
    homework="Record a 1-minute 'mistake I learned from' answer for an interview. Use the third conditional once.")

add(n=20, week=4, day=2, title="Idioms for stress and pressure", strand="Phrasal verbs & idioms",
    sr="Idiome koristi umereno – jedan-dva u razgovoru zvuče prirodno, deset zvuči veštački.",
    goal="Use common work and stress idioms naturally in conversation.",
    phrases=["to keep a cool head", "to be under pressure", "to be on the same page", "to drop the ball", "to cut corners", "to think on your feet"],
    grammar="Idioms inside full sentences with the right tense and subject (I dropped the ball, we weren't on the same page).",
    warmup=["When was the last time you felt under real pressure?", "What do you do to calm down?", "Do you work better with or without deadlines?"],
    main="""Conversation about stress and pressure in real life and at work. You're a friend who works as a nurse in a busy hospital.
Use the target idioms yourself naturally so I hear them, then ask questions that invite me to use them: "Have you ever had to think on your feet?", "What happens in a team when people aren't on the same page?", "Is cutting corners ever OK?"
Talk about: exams, sports, part-time jobs, and jobs where mistakes are dangerous (doctors, pilots, air traffic controllers).
If I use an idiom wrongly (wrong form or meaning), note it for feedback; don't stop me.
At the end, give me 3 quick situations and ask me to react with a suitable idiom.""",
    homework="Record 1 minute about a time you had to keep a cool head. Use 3 of today's idioms.")

add(n=21, week=4, day=3, title="Pronunciation 2: stress, numbers and clarity", strand="Pronunciation",
    sr="Pogrešan naglasak (deVElopment vs develOPment) zbunjuje više od pogrešnog glasa. Brojevi moraju biti kristalno jasni: *thirteen* (naglasak na kraju) vs *thirty* (na početku).",
    goal="Put stress on the right syllables and words, and say numbers and spelling clearly.",
    phrases=["let me spell that for you", "that's thirteen, one-three", "the main point is ...", "I'm NOT saying that, I'm saying ...", "could you read that back to me?", "to be precise, ..."],
    grammar="Word stress (deVElopment, phoTOgraphy, ecoNOMic), contrastive sentence stress, and number clarity (13 vs 30, 15 vs 50).",
    warmup=["Do you find English numbers easy or hard when people speak fast?", "Which English words do you know you pronounce wrongly?", "Do you know the phonetic alphabet (Alpha, Bravo...)?"],
    main="""Part A - Word stress: say 8 words one at a time, slowly, and describe the stress in words, e.g. "de-VEL-op-ment, stress on VEL" (development, photograph, photography, economic, comfortable, determine, hotel, career). I repeat each in a sentence of my own and record myself on my phone to compare later. Don't claim to hear my stress.
Part B - Numbers: dictate 6 items (a phone number, a flight number like K L M one seven three four, a time, a price with decimals, thirteen vs thirty in one sentence, a postcode) and I read them back. Then I dictate 4 to you and you say what you understood.
Part C - Contrastive stress: say 5 sentences with a wrong fact (e.g. "So you're from Croatia?"); I correct you stressing the right word ("No, I'm from SERbia").""",
    homework="Record yourself reading 10 numbers aloud (13, 30, 15, 50, 2,500, 0.75, a phone number, a time, a date, a flight number). Listen and check clarity.")

add(n=22, week=4, day=4, title="Mini mock interview 1", strand="ATC interview",
    sr="Ovo je prvi probni intervju – cilj nije savršenstvo, nego da vidiš koliko tečno odgovaraš pod pritiskom. Uporedi odgovor sa lekcijom 5.",
    goal="Handle a 15-minute interview with motivation, knowledge and personal questions.",
    phrases=["that's a good question, let me think for a second", "what I know about MUAC is ...", "I'd describe myself as ...", "I'm prepared for ...", "one example that comes to mind is ...", "I'd like to add that ..."],
    grammar="Mixing tenses accurately: present simple (facts), present perfect (experience), future plans (I'm going to / I'd like to).",
    warmup=["How do you feel about interviews in general?", "What do you do to prepare for one?", "What's the worst thing that could happen in an interview?"],
    main="""You are a selection board of two: Pieter, an experienced MUAC controller, and Dr. Weber, a psychologist. Say the name before each person's question.
Run a realistic 15-minute interview. Ask one question at a time, follow up on vague answers, and do not help me:
- "Tell us about yourself." - "Why do you want to be a controller?" - "Why Maastricht?"
- "What do you know about the training? It's demanding and many people fail. How do you feel about that?"
- (Psychologist) "How do you react when someone criticises you?" - "What do you do when you are stressed?"
- (Controller) "Imagine you're in the middle of a busy shift and you realise you've made a mistake. What do you do?"
- "Do you have any questions for us?"
Be polite but neutral: no "Great answer!" after each answer, just like a real board.""",
    fluency="Ask me to give my answer to 'Why do you want to be a controller?' again in about 90 seconds, as strong and concrete as I can.",
    homework="Record your 1-minute answer to 'Why do you want to be an air traffic controller?' and compare it with your lesson 5 recording.")

# ---------------- WEEK 5 ----------------
add(n=25, week=5, day=1, title="How does it work? The ATC system", strand="Explaining complex topics",
    sr="Pasiv je prirodan kad je važan proces, ne ko radi: \"The aircraft **is handed over** to the next sector.\"",
    goal="Explain a system with several parts clearly, using the passive and signposting.",
    phrases=["the whole system is based on ...", "it's divided into ...", "each ... is responsible for ...", "this is where ... comes in", "it's then passed on to ...", "the key point is that ..."],
    grammar="Passive voice in explanations (is divided into, is handed over, is controlled by), present simple for systems.",
    warmup=["What do you already know about how air traffic control is organised?", "What's the difference between a pilot and a controller?", "What do you think happens when a plane crosses from one country to another?"],
    main="""Part A (3 min): give me a very short explanation of how a flight is handled. Keep each of your turns short and check I follow: "A flight is controlled first by the tower, then by approach, then by area control centres like MUAC in the upper airspace; airspace is divided into sectors; aircraft are handed over from one sector to the next: the controllers coordinate, then the pilot is told to change to the next frequency."
Part B (10 min): now I explain it back to you in my own words, in more detail, as if you were my grandmother. Ask simple questions ("But how do they know where every plane is?" "What if two planes are too close?"). Push me to use the passive and phrases like "this is where... comes in".""",
    fluency="Ask me to explain how a flight goes from Belgrade to Amsterdam through different controllers in about 1.5 minutes.",
    homework="Record a 1-minute explanation of how a flight is handed from controller to controller. Use the passive 3 times.")

add(n=26, week=5, day=2, title="Talking about numbers and trends", strand="Explaining complex topics",
    sr="\"Prices **rose by** 10%\" (za koliko), \"**rose to** 500\" (do koliko). *Rise* (bez objekta) vs *raise* (sa objektom: raise prices).",
    goal="Describe numbers, changes and comparisons accurately in speech.",
    phrases=["it's gone up by roughly ...", "it's twice as expensive as ...", "there's been a sharp rise in ...", "it peaked at ...", "it levelled off", "compared to ten years ago, ..."],
    grammar="Rise/raise, by/to/from with numbers, comparatives (twice as many as, far more than, slightly less than).",
    warmup=["How have prices in Serbia changed in the last few years?", "What do you spend most of your money on?", "Do you remember any numbers about air traffic in Europe?"],
    main="""Part A: you describe a simple trend in 2 sentences (e.g. "Flights in Europe dropped by about 60% in 2020 and recovered to roughly pre-pandemic levels by 2024-2025."). I ask you questions to check it, then I retell it.
Part B (main): I describe changes in my own life and country using real or approximate numbers: prices (rent, coffee, petrol), salaries, how many friends have moved abroad, my screen time, my study hours. Ask me for exact comparisons ("How much more?", "Compared to when?").
Part C: give me 3 quick "describe this" prompts with numbers (e.g. "A city's population grew from 1 million to 1.3 million in 10 years, then stayed the same.") and I describe each in 2-3 sentences.""",
    homework="Record 1 minute describing how something in your life has changed over 5 years, with at least 4 numbers or comparisons.")

add(n=27, week=5, day=3, title="Giving advice to a friend", strand="Everyday conversation",
    sr="Saveti zvuče prirodnije ublaženo: \"You **might want to**...\", \"**If I were you**, I'd...\". \"Advice\" je nebrojiva: *a piece of advice*, ne \"an advice\".",
    goal="Give, soften and respond to advice in a natural, friendly way.",
    phrases=["if I were you, I'd ...", "you might want to ...", "have you thought about (+ -ing)?", "it might be worth (+ -ing)", "I'd be careful about ...", "at the end of the day, it's your call"],
    grammar="Second conditional for advice, modals (should, might, could), 'advice' as uncountable.",
    warmup=["Who do you go to for advice?", "What's the best advice anyone has given you?", "Do you usually follow advice?"],
    main="""Role-play: you're my friend Ana, and you have three real-life dilemmas. Bring them one at a time and react realistically to my advice (sometimes "Yeah, but...", so I have to adjust or insist):
1) She's been offered a well-paid job in Belgrade but she wants to finish her degree first.
2) Her boyfriend wants to move to Germany and wants her to come.
3) She spends all her money on going out and can't save anything.
Push me to give reasons, alternatives and consequences ("What would happen if...?").
Then switch roles: I tell you a real dilemma of mine and you give short advice; I respond and decide.""",
    homework="Record 1 minute of advice to a younger friend who wants to apply for a difficult job. Use 'if I were you' and 'it might be worth'.")

add(n=28, week=5, day=4, title="Phrasal verbs for work and study", strand="Phrasal verbs & idioms",
    sr="Frazni glagoli za posao i studije su ključni na intervjuu: *take on responsibility*, *keep up with*, *carry out a task*.",
    goal="Use phrasal verbs for work and study accurately in a conversation about your experience.",
    phrases=["to take on more responsibility", "to keep up with ...", "to fall behind", "to catch up on ...", "to carry out a task", "to point out a problem"],
    grammar="Three-part phrasal verbs (keep up with, catch up on, come up with) and their objects.",
    warmup=["How's your study or work going at the moment?", "Are you ahead or behind with your plans?", "What's the hardest subject you've ever studied?"],
    main="""Conversation: you're a career coach chatting with me about my studies, work experience and how I organise myself.
Ask about: a time I fell behind and caught up, a project I carried out, a time I took on extra responsibility, how I keep up with new information, a time I pointed out a problem someone else had missed, and how I'd come up with a study plan for ATC training.
Use the phrasal verbs yourself in questions first; later ask questions WITHOUT them and see if I use them myself.
End with a quick challenge: give me 6 Serbian or English meanings ("zaostati", "to finish something you missed") and I give the phrasal verb in a sentence.""",
    homework="Record 1 minute about how you would organise yourself during an intense training programme. Use 4 phrasal verbs.")

add(n=29, week=5, day=5, title="Stress and decisions under pressure", strand="ATC interview",
    sr="Psiholog ne traži \"nikad nisam pod stresom\" – traži da poznaješ sebe i imaš strategije. Budi iskren i konkretan.",
    goal="Answer stress and decision-making questions with self-awareness and concrete examples.",
    phrases=["I tend to ...", "what helps me is ...", "I try to prioritise by ...", "in that situation, the first thing I'd do is ...", "I'm aware that I sometimes ...", "I've learned to ..."],
    grammar="Present simple for habits (I tend to..., I usually...), would for hypothetical situations.",
    warmup=["How do you know when you are stressed?", "What's your typical reaction?", "Do you make decisions fast or slowly?"],
    main="""You are Dr. Weber, the selection board psychologist. Calm, neutral, curious. Ask one question at a time and dig deeper with 1-2 follow-ups:
1) "How do you usually react under stress? How would your friends describe you in a stressful moment?"
2) "Tell me about the most stressful situation of your life so far." (push for STAR and feelings)
3) "How do you make decisions when you don't have all the information?"
4) "You have three urgent tasks and time for only two. How do you decide?"
5) "How do you deal with a mistake that has already happened?"
6) "What do you do to recover after a hard day?"
If an answer sounds rehearsed or perfect, probe: "Is that really true? Give me a time when it didn't work.\"""",
    fluency="Ask me to answer question 3 again in about 1 minute, more structured.",
    homework="Record 1 minute: 'How do you handle stress?' with one real example.")

# ---------------- WEEK 6 ----------------
add(n=31, week=6, day=1, title="The funny story", strand="Storytelling",
    sr="Dobra anegdota ima napetost i poentu. Fraze kao \"So there I was...\" i \"To cut a long story short...\" zvuče vrlo prirodno.",
    goal="Tell an entertaining anecdote with timing, detail and a punchline.",
    phrases=["you won't believe what happened ...", "so there I was, ...", "all of a sudden, ...", "to cut a long story short, ...", "I was so embarrassed", "we still laugh about it"],
    grammar="Past continuous for background ('I was standing...'), past simple for the events, direct speech in stories ('And he goes, \"...\"').",
    warmup=["Who's the funniest person you know?", "What kind of humour do you like?", "Are you good at telling jokes or stories?"],
    main="""I tell you a funny or embarrassing true story (mine, or one about a friend or family member).
Ask me 2 questions to help me choose, then let me tell it. React like a real friend: laugh, be surprised, ask "No way, then what?"
Then help me make it better: ask about the moment before the funny part, what people said (direct speech), and how it ended.
Then I tell a second short anecdote, about a time I was really lucky or really unlucky.""",
    fluency="3-2-1.5 round with the first story: tell it again in about 2 minutes, then in about 1 minute 30, keeping the best details and the punchline.",
    homework="Record your funny story in exactly 1 minute. Use 'so there I was' and 'to cut a long story short'.")

add(n=32, week=6, day=2, title="Retelling the news", strand="Storytelling",
    sr="Glagoli za prenošenje: *claim, admit, deny, warn, suggest*. Pazi: \"suggest **that we go**\" ili \"suggest **going**\", nikad \"suggest him to go\".",
    goal="Retell a news story accurately and add your opinion, using reporting verbs.",
    phrases=["according to ...", "apparently, ...", "they claim that ...", "he admitted (+ -ing)", "officials have warned that ...", "what's interesting is that ..."],
    grammar="Reporting verbs and their patterns (deny + -ing, warn someone (not) to / warn someone that, suggest + -ing / that), backshift when needed.",
    warmup=["How do you usually get your news?", "Do you trust the news?", "What's one story you've heard about this week?"],
    main="""I retell a real news story I read or heard this week (any topic: Serbia, the world, sport, tech, aviation). If I can't think of one, I retell any story I remember.
Ask me as a journalist would: Who? What happened? Where? What did people say? What happens next?
Push me to use reporting verbs: when I say "he said", ask "Did he admit it, or deny it?" etc.
Then ask my opinion and challenge it once.
Then you tell me a short made-up aviation news story (4-5 sentences, e.g. a strike, a near-miss, a new rule). I retell it back to you accurately using reporting verbs.""",
    fluency="Ask me to retell the aviation news story again in about 1 minute, as a short radio news report.",
    homework="Record a 1-minute news report about something that happened this week. Use 3 different reporting verbs.")

add(n=33, week=6, day=3, title="Should flying cost more? Aviation and climate", strand="Opinions & debate",
    sr="Kao budući kontrolor, verovatno ćeš dobijati ovakva pitanja. Pokaži da vidiš obe strane. Kondicionali: \"If tickets **were** more expensive, fewer people **would** fly.\"",
    goal="Argue a complex position, consider consequences, and handle counterarguments.",
    phrases=["there's a strong case for ...", "the downside is that ...", "it would lead to ...", "that might work in theory, but ...", "realistically, ...", "a better solution would be ..."],
    grammar="First and second conditionals for consequences (If they introduce..., If tickets were..., would lead to).",
    warmup=["How often do you fly?", "Have you ever chosen a train instead of a plane?", "Do you think about the environment when you travel?"],
    main="""Debate: "Short-haul flights should be heavily taxed or banned where a train journey under 5 hours exists."
You take the opposite side to mine. 5-6 rounds: each round I make a point (about 1 minute), you reply briefly (2 sentences) with a counterargument I must answer.
Bring up: price for students, Balkan rail reality, airline jobs, tourism, climate targets, fairness.
Push me to talk about consequences with conditionals and to give realistic alternatives.
At the end, switch: I must argue YOUR side for 1 minute.""",
    homework="Record 1 minute giving a balanced view on flying and climate, ending with your own conclusion.")

add(n=34, week=6, day=4, title="Pronunciation 3: intonation and chunking", strand="Pronunciation",
    sr="Pauze između celih fraza (ne posle svake reči) čine govor jasnijim i 'tečnijim'. Intonacija pokazuje da li si završio misao.",
    goal="Speak in clear chunks with natural pauses and intonation that shows meaning.",
    phrases=["the thing is, ...", "what I'm trying to say is ...", "first of all, ... secondly, ... and finally, ...", "do you see what I mean?", "it's not just about A, it's also about B", "so, to sum up, ..."],
    grammar="Thought groups: pause between meaning chunks, not between words. Falling tone for statements and wh-questions, often rising for yes/no questions (they can also fall), rising on list items before 'and'.",
    warmup=["Do you speak faster in Serbian or in English?", "Do people ever tell you that you speak too fast or too slowly?", "Whose voice do you find easy to listen to?"],
    main="""Part A - Shadowing: read this news-style text ONE chunk at a time. The slashes mark the chunks: never say them, just pause there. I repeat each chunk, copying your rhythm; then each full sentence; then the whole text:
"Air traffic in Europe / is expected to keep growing / over the next decade. / That means / more flights, / busier sectors, / and more pressure / on controllers. / To cope with this, / air navigation service providers / are investing in new systems / and, above all, / in people."
Part B - Lists and questions: ask me 5 questions that need a list in the answer (e.g. "What three things do you always take on a trip?") and 3 where I must ask YOU a question back.
Part C - 1-minute talk: "Why is clear communication important in safety-critical jobs?" I speak in clear chunks with deliberate pauses.""",
    homework="Record the shadowing text from today, then a 1-minute talk on any topic, pausing between chunks deliberately.")

add(n=35, week=6, day=5, title="Group task 2: priorities and timekeeping", strand="ATC group assessment",
    sr="Asesori posmatraju da li strukturiraš diskusiju (cilj, vreme, odluka) i da li umeš da se ne složiš bez sukoba.",
    goal="Structure a group discussion, manage time, and disagree constructively.",
    phrases=["let's agree on how we're going to decide", "we've got about five minutes left", "I take your point, but have we considered ...?", "can we hear from Tom on this?", "so, to sum up where we are, ...", "are we all happy with that?"],
    grammar="Modals for proposals and disagreement (we could / should / might want to; I'm not sure we should...).",
    warmup=["What's your role usually in group projects?", "How do you react when someone in a group doesn't listen?", "Do you like having a leader in a group?"],
    main="""Group simulation. You play three other candidates; start each of their turns with the name; keep each turn 1-2 sentences:
- Marco (confident, pushes his idea hard, interrupts),
- Sofie (careful, keeps asking for more information),
- Yusuf (friendly, agrees with everyone, no clear opinion).
Task (15 min): we are a small team organising an open day at an airport for 300 visitors with a budget of 10,000 euros. We must choose 4 of these 7 options and give a reason for each: control tower tours (2,500), flight simulator (4,000), fire brigade demo (1,500), food trucks (2,000), shuttle buses from the city (3,000), careers talk with controllers (500), kids' area (1,500).
Information that comes out only when asked: tower tours max 100 people per day; the shuttle is needed because there's no parking.
Make Marco cut in on me at least twice and push the simulator. Keep Yusuf vague. Nobody mentions time: after about 12 of my turns, see if I do; if not, Sofie says "we need to decide now".
At the end, step out and give a spoken assessment in 2-3 sentences (put the scores in the written LOG).""",
    homework="Record 1 minute presenting the group's final plan to a manager, with reasons.")

# ---------------- WEEK 7 ----------------
add(n=37, week=7, day=1, title="Nuance: hedging and softening", strand="Opinions & debate",
    sr="C1 govornik ne kaže \"Tourists are destroying cities\", nego \"Mass tourism **can** do real damage **to some extent**...\". Ublažavanje = zrelost, ne nesigurnost.",
    goal="Express opinions with nuance: hedge, qualify and avoid over-generalising.",
    phrases=["to some extent", "it seems to me that ...", "there's a tendency to ...", "I'd argue that ...", "that's not always the case", "it's more complicated than that"],
    grammar="Hedging with modals and adverbs (may, might, tend to, arguably, largely, in many cases).",
    warmup=["What's a topic people in Serbia always argue about?", "Do you change your opinion easily?", "Is it OK to say 'I don't know' in a discussion?"],
    main="""Discussion on 3 controversial topics, about 4 minutes each. You state a strong, black-and-white opinion each time, and I must respond with a nuanced view (partly agree, qualify, give exceptions):
1) "Mass tourism is destroying beautiful cities."
2) "Phones should be completely banned in schools."
3) "University degrees are a waste of time now."
After each, push me: "So do you agree or not?" so I have to give a clear but nuanced position.
If I generalise ("all young people...", "everyone knows..."), challenge it.""",
    homework="Record 1 minute giving a nuanced opinion on a topic you feel strongly about. Use 3 hedging expressions.")

add(n=38, week=7, day=2, title="Collocations: habits, health and decisions", strand="Phrasal verbs & idioms",
    sr="Kolokacije su reči koje 'idu zajedno': *make a decision*, *take a break*, *heavy traffic*, *strong coffee*. Greške ovde odmah otkrivaju da ti engleski nije maternji jezik.",
    goal="Use strong collocations with make, do, take, have and common adjectives.",
    phrases=["to make a decision", "to take a break", "to do some exercise", "to get enough sleep", "heavy traffic / heavy rain", "a tough call"],
    grammar="Make vs do vs take vs have (make a mistake, do research, take a photo, have a go), adjective + noun collocations.",
    warmup=["Are you a morning person or a night person?", "How much do you sleep on a normal night?", "What's one healthy habit you have?"],
    main="""Conversation about habits, health and daily life. You're a friendly sports coach.
Ask about my routine, sleep, exercise, food, screen time, how I make decisions, and how I deal with exams or deadlines.
Make the questions require collocations: "When did you last take a proper break?", "How do you make big decisions?", "Have you ever had a go at...?"
Later, ask me to describe my ideal healthy week as a future shift worker (controllers work shifts, including nights).
End with a quick-fire game: give me 8 nouns (a mistake, research, a photo, a decision, homework, an effort, a nap, progress) and I say a natural verb + noun in a sentence.""",
    homework="Record 1 minute describing your daily routine and one habit you want to change. Use 5 collocations.")

add(n=39, week=7, day=3, title="Negotiating rent", strand="Everyday conversation",
    sr="Pregovaranje: \"**If** you could lower the rent, **I'd be willing to** sign for a year.\" Uslov + ponuda.",
    goal="Negotiate politely but firmly to reach a deal.",
    phrases=["would you be willing to ...?", "I'd be happy to ... if you could ...", "that's a bit more than I was hoping to pay", "what if we met halfway?", "is there any flexibility on ...?", "I think we've got a deal"],
    grammar="Conditionals for bargaining (If you could..., I would...; Provided that..., As long as...).",
    warmup=["Have you ever bargained for something?", "Are you comfortable talking about money?", "What's a fair rent for a student room in Belgrade?"],
    main="""Role-play: I'm about to start training in Maastricht and I found a room. You're the landlord, Mr. de Vries: polite but tough.
Your conditions: 750 euros a month, 2 months' deposit, minimum 12 months, no registration at the address (illegal for me), furniture old.
My goal: lower rent, shorter contract (I might move after training), registration at the address (I need it for my bank account and tax number), better furniture.
Don't give in easily. Give small concessions only if I offer something in return.
Midway, twist: another person wants the room and will pay 800. I have to react.
End when we have a deal or I walk away; then step out and ask me what my best and worst negotiating moments were.""",
    homework="Record 1 minute: phone message to a landlord making an offer with conditions.")

add(n=40, week=7, day=4, title="Explain it twice: to a child and to an expert", strand="Explaining complex topics",
    sr="Isti sadržaj na dva nivoa: jednostavno (analogija) i precizno (stručni termini). Ovo je odlična vežba za opseg rečnika (*range*).",
    goal="Adjust the level of an explanation to the listener: simple with analogies, then precise.",
    phrases=["think of it like ...", "imagine that ...", "in technical terms, ...", "the reason this matters is ...", "which means that ...", "a good analogy would be ..."],
    grammar="Cause and effect structures (which means that, so, so ... that, this leads to, as a result of).",
    warmup=["Who was the best teacher you ever had, and why?", "Do you like explaining things to people?", "What's something everyone uses but few people understand?"],
    main="""I choose one topic (or you offer 3 options: how GPS works, what inflation is, how vaccines work, how radar works).
Round 1 (5 min): I explain it to you as if you're 10 years old. You act like a child: "Why?", "Like what?". Push me to use analogies.
Round 2 (5 min): I explain the same thing as if you're a university professor. Ask precise, challenging questions; push me to be exact and use more advanced vocabulary.
Then tell me 2 phrases from Round 2 that sounded C1-level and 2 places where I was vague.""",
    fluency="Ask me to give the 'expert' version again in about 1.5 minutes.",
    homework="Record 1 minute explaining how radar works (or another system) using one analogy.")

add(n=41, week=7, day=5, title="What would you do if...?", strand="ATC interview",
    sr="Situaciona pitanja traže tvoj proces razmišljanja: šta prvo, zašto, koga obaveštavaš. Koristi *would*: \"First, I would...\"",
    goal="Answer hypothetical and situational questions with a clear, logical process.",
    phrases=["my first priority would be ...", "I would make sure that ...", "I'd raise it with ...", "it would depend on ...", "safety would come first", "afterwards, I'd ..."],
    grammar="Second conditional and would for hypothetical actions; sequencing (first, then, at the same time, afterwards).",
    warmup=["Do you prefer rules or freedom to decide?", "Have you ever reported someone's mistake?", "What does 'safety culture' mean to you?"],
    main="""You are Pieter, an experienced MUAC controller on the selection board. Ask these situational questions one at a time and follow up on each ("Why that order?", "And if that doesn't work?"):
1) "A colleague you like has made several small mistakes this week. What would you do?"
2) "You disagree with your supervisor's decision on something important. What would you do?"
3) "During training, you're told you're falling behind the others. How would you react?"
4) "You're in the middle of a task and three things happen at once. How do you decide what to do first?"
5) "A teammate takes credit for your idea in front of the team. What would you do?"
6) "What would you do if you realised you were too tired to work safely?"
Look for: a clear process, safety first, communication, honesty, and not blaming others.""",
    fluency="Ask me to answer question 4 (three things at once) again in about 60 seconds, with a clear order: first, then, afterwards.",
    homework="Record a 1-minute answer to: 'What would you do if you disagreed with your supervisor?'")

# ---------------- WEEK 8 ----------------
add(n=43, week=8, day=1, title="Idioms for discussion", strand="Phrasal verbs & idioms",
    sr="Ovi idiomi su korisni na grupnoj proceni i u diskusijama: *the bottom line*, *play devil's advocate*, *a grey area*.",
    goal="Use discussion idioms naturally to frame opinions.",
    phrases=["to sit on the fence", "to play devil's advocate", "a grey area", "the bottom line is ...", "food for thought", "to miss the point"],
    grammar="Fixed expressions in full sentences, with the right article and verb (it's a grey area; let me play devil's advocate).",
    warmup=["Do you like arguing just for fun?", "Do you usually take a side or stay neutral?", "Is anything really black and white?"],
    main="""Light discussion on 4 questions, about 3 minutes each. Use each idiom yourself once, naturally, then create chances for me to use them:
1) "Should influencers have to say when they've been paid?"
2) "Is it OK to lie to protect someone's feelings?"
3) "Should people be allowed to take phones into exams for emergencies?"
4) "Should controllers and pilots have a strict age limit?"
If I'm sitting on the fence, tell me so and ask me to pick a side. Once, play devil's advocate against my view.""",
    homework="Record 1 minute on a 'grey area' topic of your choice. Use 3 idioms from today.")

add(n=44, week=8, day=2, title="A person who shaped me", strand="Storytelling",
    sr="Relativne rečenice: \"my grandfather, **who** worked as a pilot, ...\" (zarezi = dodatna informacija). Opisi karaktera: *down-to-earth, demanding, generous*.",
    goal="Describe a person in depth: character, appearance, stories and influence.",
    phrases=["someone who's had a big influence on me is ...", "what I admire most about them is ...", "they're the kind of person who ...", "I'll never forget the time ...", "they taught me to ...", "I owe a lot to ..."],
    grammar="Defining and non-defining relative clauses (who, which, whose, where); used to / would for past habits (she used to take me..., he would always say...); character adjectives.",
    warmup=["Who do you call when you have good news?", "Did you have a role model as a child?", "Who's the most interesting person in your family?"],
    main="""I talk about a person who has influenced me (family, teacher, coach, friend, a public figure).
Push me for: what they look like, their personality (precise adjectives, not just "nice"), a specific story, how they changed me, and what I'd say to them now.
Ask questions that invite relative clauses ("Who's that? The one who...?", "Where did you meet?").
Then I describe a second person briefly: someone I find difficult to deal with, and how I manage it (useful for interviews).""",
    fluency="3-2-1.5 round: describe the first person again in about 2 minutes, then about 1.5 minutes.",
    homework="Record a 1-minute description of a person who influenced you, with 2 non-defining relative clauses.")

add(n=45, duration="30-35 min (full simulation: best on a day off)", week=8, day=3, title="Group task 3: the snowstorm (full simulation)", strand="ATC group assessment",
    sr="Ovo je potpuna simulacija. Trudi se da u prva dva minuta kažeš nešto korisno (npr. predlog strukture) i da na kraju sumiraš.",
    goal="Perform in a full group simulation under time pressure with incomplete information.",
    phrases=["can we first clarify the goal?", "based on what we know, ...", "I'd like to come back to Sofie's point", "we don't have that information, so let's assume ...", "let's make a decision and move on", "just to check we all agree, ..."],
    grammar="Making assumptions and checking (let's assume..., if that's the case..., just to check...).",
    warmup=["Have you ever been stuck somewhere because of weather?", "How do you make decisions in a group when time is short?", "What annoys you most in group work?"],
    main="""Full group simulation, about 15 minutes. You play three candidates; say the name at the start of each of their turns; 1-2 sentences each:
- Clara (natural leader, organised, but ignores new information),
- Ben (emotional, worried about passengers),
- Jan (numbers person, quiet until something is wrong).
Scenario: a heavy snowstorm has closed Amsterdam airport for 6 hours. We're the operations team at a smaller airport 150 km away. We expect 12 diverted flights (about 2,000 passengers) but have 6 parking stands, 1 terminal for 800 people, 3 hotels nearby with 400 rooms, and 20 buses available in 2 hours.
Decide: which flights we accept, how we handle passengers, what we tell the public, what we need from others.
After about 8 of my turns, have Jan reveal new information: 2 of the flights carry many elderly passengers and one has a medical case.
Then step out and give a spoken assessment in 2-3 sentences (scores go in the written LOG). Then the language feedback.""",
    homework="Record a 1-minute briefing to your manager explaining your team's decisions.")

add(n=46, week=8, day=4, title="Clear speech under time pressure", strand="Pronunciation",
    sr="Pod pritiskom ljudi ubrzaju i 'gutaju' reči. Cilj: brzo, ali jasno. U kontroli letenja jasnoća je bitnija od brzine.",
    goal="Stay clear and accurate when speaking fast and under time pressure.",
    phrases=["let me repeat that", "correction, I meant ...", "to confirm, ...", "in short, ...", "the key facts are ...", "I'll keep it brief"],
    grammar="Ellipsis and short forms in fast speech (Confirmed. / Will do. / Not yet.), self-correction phrases.",
    warmup=["Do you speak faster when you're nervous?", "Can you think of a job where unclear speech is dangerous?", "How fast do you think you speak in English?"],
    main="""Part A - Read-back drill (5 min): you give me 6 short messages with numbers and names, fast (e.g. "Meet Marco at gate D14 at 16:45, bring the blue folder and 3 copies of form 27B."). I read each back accurately. If I get something wrong, say "Negative" and repeat once.
Part B - Fluency round on my hometown: I describe my hometown or city for 3 minutes (what it's like, what to see, what's changed, what I'd improve). Then again in 2 minutes. Then again in 1 minute 30. Same content, faster but clear.
Part C - Pressure questions: ask me 5 questions quickly, giving me only about 30 seconds each (e.g. "Convince me to visit Serbia", "Describe your perfect weekend", "Explain your degree").
Watch for: swallowed endings, missing articles when speeding up, unclear numbers.""",
    homework="Record your hometown description in exactly 1 minute, clear and fast.")

# ---------------- WEEK 9 ----------------
add(n=49, week=9, day=1, title="The future of travel in Europe", strand="Opinions & debate",
    sr="Za budućnost: *is likely to*, *is bound to*, *will have changed* (future perfect). \"By 2040, ... will have...\"",
    goal="Speculate about the future with a range of structures and degrees of certainty.",
    phrases=["it's likely that ...", "... is bound to ...", "I can't see ... happening", "by 2040, ... will have ...", "there's a good chance that ...", "it remains to be seen whether ..."],
    grammar="Future forms for prediction: will, be likely to, be bound to, future perfect, future continuous.",
    warmup=["How do you think you'll travel in 20 years?", "Would you get on a pilotless plane?", "What's the best train journey you've taken?"],
    main="""Panel discussion. You play TWO other panel members (say the name before each turn): Elena, a rail industry fan, and Rob, an airline manager. I'm the third panellist; the topic is "How will people travel around Europe in 2040?"
Elena and Rob each make short, strong predictions (1-2 sentences); I respond, agree or disagree, and make my own predictions with degrees of certainty.
Topics: night trains, electric planes, automation in air traffic control, prices, climate rules, remote work reducing travel.
Twist after about 10 of my turns: Rob says "Air traffic controllers will be replaced by computers by 2040." I must respond seriously.
End: I give a 1-minute closing summary of the panel's views and my own.""",
    fluency="Ask me to give my closing summary again in about 45 seconds.",
    homework="Record 1 minute: 'My life in 2035'. Use 'by 2035 I will have' and 'there's a good chance that'.")

add(n=50, week=9, day=2, title="Dutch bureaucracy", strand="Everyday conversation",
    sr="Kad ne razumeš, traži pojašnjenje bez preteranog izvinjavanja – jedno kratko *Sorry* je dovoljno: \"Sorry, could you explain what you mean by...?\". To je C1 veština.",
    goal="Handle official procedures: ask for clarification, check details, deal with problems.",
    phrases=["sorry, what exactly do you mean by ...?", "just to make sure I've understood, ...", "what documents do I need?", "is there any way to speed this up?", "could you put that in an email?", "who should I contact about ...?"],
    grammar="Clarification and checking questions; 'need to / have to / don't have to / mustn't'.",
    warmup=["What's the worst bureaucracy experience you've had in Serbia?", "Do you stay calm in queues?", "What do you think is the first thing to do when moving to a new country?"],
    main="""Role-play: I've just moved to Maastricht. You're a municipality officer called Mrs. Jansen, efficient and a bit fast, who uses some jargon ("BSN", "registration", "proof of address", "appointment slot").
I need to register my address and get a BSN (citizen service number) so I can open a bank account and get paid.
Problems: my rental contract doesn't include my name, my birth certificate needs an official translation, and the next appointment is in 3 weeks but I start work in 10 days.
Use jargon and speak a little fast so I have to ask for clarification. Don't give solutions unless I ask good questions.
Unexpected twist near the end: the system goes down and you need to reschedule.""",
    homework="Record a 1-minute voice message to your new employer explaining a delay with your paperwork and what you're doing about it.")

add(n=51, week=9, day=3, title="Why is my flight delayed? Cause and effect", strand="Explaining complex topics",
    sr="Uzročno-posledični niz: \"**Due to** bad weather in Frankfurt, ... **which meant that**... **As a result**...\". *Due to* + imenica.",
    goal="Explain a chain of causes and effects clearly and logically.",
    phrases=["it all comes down to ...", "due to ...", "which in turn means that ...", "this has a knock-on effect on ...", "as a result, ...", "the root cause is ..."],
    grammar="Linkers for cause and effect: due to / owing to + noun, because + clause, which means, consequently, so...that; past modals of deduction (the sector must have been overloaded, it can't have been the pilot's fault, it might have been the weather).",
    warmup=["What's your record flight delay?", "Who do people usually blame for delays?", "Do you know what an ATC slot is?"],
    main="""Part A: briefly tell me (3-4 short sentences, checking I follow) that delays can come from weather, airport capacity, airline problems, and air traffic flow restrictions: when a sector is overloaded, flights get a later departure "slot", and a delay in the morning can have a knock-on effect all day.
Part B: You are my angry friend stuck at Belgrade airport with a 3-hour delay. You blame "lazy controllers". I explain calmly, step by step, why the flight is delayed and why it's not that simple. Push with "But why?", "So whose fault is it?"
Part C: I explain a cause-and-effect chain from another area: why rents are rising in Belgrade, or why young people leave small towns.""",
    fluency="Ask me to explain the flight-delay chain again in about 1.5 minutes, as a calm, clear explanation.",
    homework="Record 1 minute explaining a chain of causes and effects in your life ('One decision that changed everything').")

add(n=52, week=9, day=4, title="Travel chaos: phrasal verbs for problems", strand="Phrasal verbs & idioms",
    sr="Ovi frazni glagoli su česti kad stvari krenu naopako: *break down*, *hold up*, *call off*, *run into*, *look into*.",
    goal="Use phrasal verbs for problems and disruptions in a story and a role-play.",
    phrases=["the car broke down", "we got held up", "they called it off", "we ran into some problems", "we'll look into it", "to set off early"],
    grammar="Phrasal verbs in passive and progressive (we got held up, the match was called off, we were setting off).",
    warmup=["What's the worst journey you've ever had?", "Do you plan for problems when you travel?", "Have you ever missed something important because of transport?"],
    main="""Part A - Story: I tell you about a journey or event where everything went wrong (real or partly invented). Ask questions that invite the target phrasal verbs ("So when did you set off?", "What held you up?", "Did they call it off?").
Part B - Role-play: you're my teammate. We're organising a weekend trip for 15 students and everything is going wrong: the bus broke down, the hotel is overbooked, the museum tour was called off, the weather forecast is terrible. You report problems one by one; I solve them and update you. Use phrasal verbs yourself too (sort out, back up, fall through, turn up, cut off, put up with).
Part C - Quick fire: I give you a 30-second update on how the trip ended, using 5 phrasal verbs.""",
    homework="Record 1 minute about a time plans fell through. Use 5 phrasal verbs from today.")

add(n=53, week=9, day=5, title="Teamwork and conflict: probing interview", strand="ATC interview",
    sr="Komisija često pita 3-4 dodatna pitanja na istu temu da proveri da li je priča istinita. Budi spreman na detalje.",
    goal="Give STAR answers about teamwork and conflict that survive deep follow-up questions.",
    phrases=["my role in the team was ...", "we didn't see eye to eye on ...", "I suggested that we ...", "in hindsight, ...", "what I'd do differently is ...", "the outcome was ..."],
    grammar="Past perfect and past continuous inside STAR stories for clear time order.",
    warmup=["What's the best team you've ever been part of?", "What was the last disagreement you had with someone?", "Do you avoid conflict or face it?"],
    main="""You are the HR and training member of the MUAC board, Ms. Claes. Professional, neutral, persistent.
Ask 3 competency questions, and after each one ask 3-4 probing follow-ups, like a real board (What exactly did YOU do? What did the other person say? What would you do differently? How do you know it worked?):
1) "Tell me about a time you worked in a team to achieve something difficult."
2) "Tell me about a conflict with someone and how you dealt with it."
3) "Tell me about a time you had to change your mind because of someone else's input."
If I say "we" too much, ask "What did YOU do?". If the story is vague, ask for specific details (when, who, numbers).""",
    fluency="Ask me to retell my conflict STAR story in about 2 minutes, then again in about 90 seconds.",
    homework="Record a 1-minute STAR answer: 'Tell me about a conflict and how you dealt with it.'")

# ---------------- WEEK 10 ----------------
add(n=55, week=10, day=1, title="Mini-presentation and Q&A", strand="Explaining complex topics",
    sr="Struktura prezentacije: najava (*I'm going to talk about...*), 3 tačke, zaključak. Na pitanja: \"That's a good question...\" pa direktan odgovor.",
    goal="Give a structured 3-minute talk with signposting and handle questions confidently.",
    phrases=["I'd like to talk about ...", "I've divided this into three parts", "moving on to ...", "this brings me to my last point", "to wrap up, ...", "that's a great question, I'd say ..."],
    grammar="Signposting language; wh-clefts and it-clefts for focus (What I'd like to focus on is..., It's the training that matters most); referring back (as I mentioned, going back to...).",
    warmup=["Have you given presentations before?", "How do you feel about speaking in front of people?", "What makes a presentation boring?"],
    main="""I give a 3-minute presentation, without slides, on a topic I choose (or you offer: "Why Serbia is worth visiting", "A skill everyone should learn", "What makes a good team").
Give me 1 minute to prepare (I'll tell you when I'm ready). Don't interrupt during the talk.
Then you play an audience of 2-3 people (say names) and ask 4-5 questions: one easy, one challenging, one off-topic, one where you misunderstood my point so I have to clarify politely.
Then ask me to give a 30-second summary of the talk.""",
    fluency="Ask me to give the whole talk again in about 2 minutes, keeping the structure.",
    homework="Record a 1-minute version of your presentation with a clear intro, 3 points and a conclusion.")

add(n=56, week=10, day=2, title="Formal debate with rebuttals", strand="Opinions & debate",
    sr="Pobijanje argumenta: prvo ga ponovi fer (\"My opponent says that...\"), pa pokaži slabost (\"However, this ignores...\").",
    goal="Rebut arguments directly and use persuasive techniques.",
    phrases=["my opponent claims that ..., however ...", "this argument ignores the fact that ...", "let's look at the evidence", "not only ... but also ...", "the real question is ...", "for all these reasons, ..."],
    grammar="Inversion and cleft sentences for persuasion (Not only does it..., What really matters is..., It's X that...).",
    warmup=["Have you ever done a formal debate?", "Who wins arguments in your family?", "Can you argue for something you don't believe?"],
    main="""Formal debate: "Every young person should do one year of mandatory civil service."
You decide my side randomly. Format:
1) My opening statement (about 2 min).
2) Your opening for the other side (3-4 short sentences).
3) My rebuttal: I respond to your specific points (about 1.5 min).
4) You ask me 3 hard cross-examination questions, one at a time.
5) My closing statement (1 min).
Be a strong opponent: use evidence-style arguments, point out weaknesses in my logic.""",
    homework="Record a 1-minute closing statement for the side you didn't argue today.")

add(n=57, week=10, day=3, title="Workplace talk: feedback and help", strand="Everyday conversation",
    sr="U poslovnom okruženju u Holandiji ljudi su direktni. Nauči da primiš kritiku bez pravdanja: \"Thanks, that's useful. Could you give me an example?\"",
    goal="Give and receive feedback, ask for help and talk with colleagues professionally.",
    phrases=["could I get your input on ...?", "thanks, that's really useful", "could you give me an example?", "one thing that might help is ...", "I'd appreciate it if ...", "I'm on it"],
    grammar="Polite forms (Would you mind + -ing?, I'd appreciate it if you could..., Do you think you could...?).",
    warmup=["Do you like getting feedback?", "What's the best way to tell someone they've done something wrong?", "Have you heard that Dutch people are very direct?"],
    main="""Role-play in 3 scenes, about 4 minutes each. You're my colleagues at a training centre:
1) Your instructor, Erik (very direct, Dutch), gives me critical feedback on my simulator session: I spoke too fast and forgot to coordinate with the next sector. I respond professionally, ask questions, and say what I'll change.
2) A fellow trainee, Sara, asks for my feedback on her performance. I give honest but kind feedback (something good, something to improve, a suggestion).
3) I'm stuck with a part of the course; I ask a senior trainee, Mo, for help. He's busy, so I need to be polite and specific.
Make Erik blunt, so I practise not getting defensive.""",
    fluency="Ask me to replay scene 1 (Erik's feedback) in a short version, responding more calmly and professionally than the first time.",
    homework="Record 1 minute giving constructive feedback to a friend about something they did (good point, improvement, suggestion).")

add(n=58, week=10, day=4, title="Pronunciation 4: connected speech", strand="Pronunciation",
    sr="Izvorni govornici spajaju reči: *want to → wanna*, *a lot of → a lotta*, *did you → didja*. Ne moraš tako da govoriš, ali slabi oblici (*to, for, can* kao /tə, fə, kən/) čine govor prirodnijim.",
    goal="Use weak forms, contractions and linking to sound more natural and fluent.",
    phrases=["I'd've done it if I could've", "what are you up to?", "I can't make it", "I'm going to have to ...", "it's kind of hard to say", "do you want to grab a coffee?"],
    grammar="Weak forms (to /tə/, for /fə/, can /kən/, of /əv/), contractions (I'd, I'll, would've), linking consonant to vowel (pick_it_up).",
    warmup=["Which accents are hardest for you to understand?", "Do you use contractions when you speak?", "What's an English phrase you heard that confused you?"],
    main="""Part A - Shadowing a dialogue: read this ONE line at a time, naturally and with contractions; I repeat each line; then we perform it together, you as A and me as B, then swap:
A: "Hey, what are you up to tonight?"
B: "Not much. I've got to finish an assignment, but I should be done by eight."
A: "Do you want to grab something to eat after?"
B: "I'd love to, but I can't stay out late – I've got an early start."
A: "No worries, we'll make it a quick one."
Part B - Contraction conversation (8 min): casual chat about plans for the weekend and the next month. Speak very naturally yourself. I try to use contractions and linking (I'll, I'd, gonna only if it fits, I've got to...).""",
    homework="Record yourself performing both parts of the dialogue once. Listen back and note one place where you sounded too 'written'.")

add(n=59, week=10, day=5, title="Group task 4: consensus under pressure", strand="ATC group assessment",
    sr="Konsenzus nije da svi kažu \"OK\" – proveri da li se svi stvarno slažu i zabeleži odluku. Sumiranje na kraju je tvoja šansa da se istakneš.",
    goal="Lead a group to a real consensus while staying a team player.",
    phrases=["what's our main criterion here?", "can we narrow it down to two options?", "it sounds like we're leaning towards ...", "does anyone strongly object?", "let me summarise what we've decided", "who's going to present it?"],
    grammar="Summarising and reporting group decisions (we agreed to..., we decided against + -ing, the majority felt that...).",
    warmup=["What's harder: deciding alone or in a group?", "Have you ever had to convince a group to change its mind?", "What do you do if a group can't agree?"],
    main="""Group simulation, about 12 minutes. You play three candidates; say the name first; 1-2 sentences each:
- Pieter (experienced, logical, slightly impatient),
- Amira (creative, lots of ideas, jumps between topics),
- Lukas (disagrees with almost everything at first).
Task: a new air traffic control training centre has money for only 3 of these 6 improvements this year: a new simulator room, a staff gym and rest area, mental health support for trainees, English language coaching, a mentoring programme with senior controllers, a new canteen. We must agree on 3 and present them to management with reasons.
Conflicting information: Pieter says trainees fail mostly because of stress; Amira read that trainees fail mostly because of lack of simulator time. Neither is sure.
Have Lukas block a decision until someone asks him what would change his mind.
After about 14 of my turns, someone says "we need someone to present this in 1 minute". If I volunteer, let me present.
Then give a spoken assessment in 2-3 sentences (scores go in the written LOG). Then the language feedback.""",
    homework="Record the 1-minute presentation of your group's 3 choices to management.")

# ---------------- WEEK 11 ----------------
add(n=61, week=11, day=1, title="No preparation: just talk", strand="Everyday conversation",
    sr="Kad nemaš ideju, kupi vreme prirodno: \"That's an interesting one...\", \"Let me think about that for a second...\" – umesto \"eeee\".",
    goal="Speak for one minute on any topic immediately, using natural time-buying phrases.",
    phrases=["that's an interesting question", "I've never really thought about it, but ...", "off the top of my head, ...", "let me put it this way", "if I had to choose, ...", "that's about it, really"],
    grammar="Fillers and discourse markers used naturally (well, I mean, you know, actually, sort of) - not 'eee'.",
    warmup=["Are you good at improvising?", "What do you do when someone asks you something unexpected?", "What topic could you talk about for an hour?"],
    main="""Impromptu game. Give me random topics one at a time; I have 10 seconds to think and then talk for 1 minute (I'll say "done").
Use a mix: everyday ("your favourite smell"), abstract ("is luck real?"), funny ("if animals could talk, which would be the rudest?"), serious ("should voting be compulsory?"), job-related ("what makes someone trustworthy?").
Do 8-10 topics. After each, ask me ONE quick follow-up question that I answer in 2-3 sentences.
Note where I froze or said "eee" a lot, and which time-buying phrases I used.""",
    homework="Ask any app or friend for a random topic, give yourself 10 seconds, and record 1 minute on it.")

add(n=62, week=11, day=2, title="Ethical dilemmas", strand="Opinions & debate",
    sr="Mešoviti kondicional: \"If I **had** studied medicine, I **would be** a doctor now.\" (prošlost → sadašnjost).",
    goal="Discuss abstract moral questions with complex conditionals and careful reasoning.",
    phrases=["it's a tough call", "on principle, I'd ...", "if it were up to me, ...", "it boils down to ...", "where do you draw the line?", "I'd find it hard to justify"],
    grammar="Mixed conditionals and 'if it were up to me'; wish / if only for regrets.",
    warmup=["Do you think you're a very honest person?", "Have you ever had to choose between two bad options?", "Is breaking a rule ever the right thing?"],
    main="""Discuss 4 dilemmas, about 3-4 minutes each. Present each in 2 sentences, ask for my decision, then challenge my reasoning with a 'what if' twist:
1) You see a close friend cheating in an important exam. Do you report it?
2) A colleague in a safety-critical job admits he slept only 3 hours but says he's fine. What do you do? (Twist: he's your boss.)
3) A self-driving car must choose between hitting one person and swerving into a wall, which could kill its passenger. Who should decide how it's programmed?
4) You find a wallet with 500 euros and an ID, and you're broke. (Twist: the owner is a millionaire.)
Push for mixed conditionals: "If you had grown up differently, would you think the same now?\"""",
    fluency="Ask me to give my final position on dilemma 2 again in about 60 seconds, clearly and with one conditional.",
    homework="Record 1 minute on: 'Is it ever right to break a rule?' Use one mixed conditional.")

add(n=63, week=11, day=3, title="Same story, different eyes", strand="Storytelling",
    sr="Prepričavanje iz tuđe perspektive tera te da menjaš zamenice, vremena i rečnik – odličan trening fleksibilnosti.",
    goal="Retell a story from different perspectives, controlling tenses and point of view.",
    phrases=["from her point of view, ...", "little did he know that ...", "what he didn't realise was ...", "it had been going on for ...", "meanwhile, on the other side ...", "in the end, it turned out that ..."],
    grammar="Past perfect continuous (had been waiting for hours), past modals of deduction (she must have thought...), inversion for drama (Little did he know...), narrative perspective.",
    warmup=["Have you ever seen the same event very differently from someone else?", "Do you prefer stories with happy or open endings?", "Which book or film has an interesting point of view?"],
    main="""You tell me a short story (5-6 sentences) of a small incident at an airport: a passenger, a security officer and a cleaner are involved (e.g. a forgotten bag causes a security alert and a missed flight).
1) I retell it from the passenger's point of view (about 2 min).
2) Then from the security officer's view (about 2 min), adding thoughts and feelings.
3) Then from the cleaner's view, who saw everything (about 2 min), with a twist ending I invent.
Ask me 1-2 questions after each version that push for the past perfect continuous ("How long had she been waiting?") and dramatic phrases.
Finally, I tell a short real story from my life from the point of view of another person who was there.""",
    homework="Record 1 minute retelling a family event from the point of view of another family member.")

add(n=64, week=11, day=4, title="Bad line: clarifying, checking and reading back", strand="Everyday conversation",
    sr="U ATC svetu, *read-back* (ponavljanje primljene informacije) je obavezan. I u životu: \"Just to confirm, ...\" sprečava greške.",
    goal="Repair misunderstandings, check information and read back details accurately.",
    phrases=["sorry, you're breaking up", "could you say that again more slowly?", "did you say fifteen or fifty?", "just to confirm, ...", "let me read that back to you", "I didn't quite catch the last part"],
    grammar="Echo and checking questions (You said Tuesday? / Did you say...? / So that's..., right?).",
    warmup=["Have you ever misunderstood something important on the phone?", "Do you prefer calls or messages?", "Why do you think controllers repeat everything?"],
    main="""Role-play: a phone call with a bad connection. You're Nina, coordinator of my training course, calling to change my schedule. Give lots of details (dates, times, room numbers, names, a door code, what to bring).
Simulate a bad line: sometimes stop a sentence halfway with a dash and skip the key detail ("The new room is — ... and bring your —"), sometimes say something ambiguous once quickly (fifteen or fifty, Tuesday or Thursday). Never write brackets or stage directions. Say all numbers as words, digit by digit for codes and phone numbers.
I must ask for repetition, clarify and read back everything at the end. If my read-back has a mistake, say "Negative, ..." and correct it, then I read back again.
Second call: change of plan. Everything moves to a different day and building; I must update and read back again.""",
    homework="Record a 1-minute voice message passing on detailed information (times, numbers, names) to a friend, clearly.")

add(n=65, duration="30-35 min (full mock interview)", week=11, day=5, title="Full mock interview: motivation and personality", strand="ATC interview",
    sr="Ovo je pun intervju, 20 minuta. Pokušaj da ne gledaš beleške. Na kraju uporedi sa lekcijom 22.",
    goal="Perform in a long interview with motivation, personality and psychologist questions.",
    phrases=["what really motivates me is ...", "I'd say my biggest strength is ...", "something I've had to work on is ...", "I've thought about that a lot, and ...", "to give you a concrete example, ...", "I'm confident that ..."],
    grammar="Accuracy under pressure: articles, tenses and prepositions in long answers.",
    warmup=["How confident do you feel about the interview now, from 1 to 10?", "What answer are you most proud of so far?", "Which question are you most afraid of?"],
    main="""You are the full MUAC board (say the name before each question): Pieter (controller), Dr. Weber (psychologist), Ms. Claes (HR and training). Neutral, professional, no praise during the interview.
Run about 15-18 minutes (12-14 main questions), one question at a time, with follow-ups when answers are vague or too short:
- Claes: "Walk us through your background." "Why should we choose you over the other candidates?"
- Pieter: "What do you think a controller at MUAC actually does on a normal day?" "Why upper airspace?" "How do you feel about shift work, nights and weekends, and about moving first to Copenhagen and then to Maastricht?"
- Weber: "How would your friends describe you? And someone who doesn't like you?" "When did you last cry or get really angry, and why?" "How do you cope with boredom?" "What would you do if you failed the training?"
- Claes: "Where do you see yourself in 10 years?" "Do you have any questions for us?"
Include one unexpected question in the middle (e.g. "Tell us a joke" or "What's the last book you read and what did you learn from it?").""",
    homework="Record your answer to 'Why should we choose you?' in 1 minute.")

# ---------------- WEEK 12 ----------------
add(n=67, week=12, day=1, title="Looking back, looking ahead", strand="Phrasal verbs & idioms",
    sr="Poslednja nedelja – koristi sve frazne glagole i idiome koje si naučio, ali prirodno, ne na silu.",
    goal="Use a wide range of phrasal verbs and idioms naturally while talking about your progress and plans.",
    phrases=["it's been a steep learning curve", "I've picked up a lot of ...", "I'm still working on ...", "it's paid off", "I'm looking forward to ...", "from now on, I'm going to ..."],
    grammar="Present perfect continuous for recent activity (I've been practising every day), future plans.",
    warmup=["How has your English changed in the last 3 months?", "What's become easier?", "What's still hard?"],
    main="""Relaxed but deep conversation about my 12-week journey and my plans. You're a friend I haven't seen for 3 months.
Ask about: what I've been doing, what's changed, how the application is going, my plans if I get selected, and my plans if I don't.
Create chances for these phrasal verbs and idioms (use some yourself): pick up, keep up, give up, carry on, look forward to, end up, turn out, pay off, a steep learning curve, on the right track, the bottom line, think on your feet, keep a cool head, under pressure.
Count how many different phrasal verbs and idioms I use correctly and tell me at the end.""",
    homework="Record 1 minute: 'What I've learned in 12 weeks and what's next'.")

add(n=68, week=12, day=2, title="Explain the job to anyone", strand="Explaining complex topics",
    sr="Kombinuj sve: jasna struktura, pasiv, uzrok-posledica, analogije, i odgovori na teška pitanja.",
    goal="Explain air traffic control and MUAC clearly and answer tough questions from non-experts.",
    phrases=["in a nutshell, ...", "the best way to picture it is ...", "what people often don't realise is ...", "it's a common misconception that ...", "that's a fair question", "the short answer is ... the long answer is ..."],
    grammar="Range and register: passive, relative clauses, cause/effect linkers and hedging; switch register between informal (grandmother, friend) and formal (journalist).",
    warmup=["How do you usually explain the job to people who ask?", "What do people get wrong about ATC?", "What's the most interesting thing you've learned about it?"],
    main="""Three listeners, one at a time (say who you are):
1) My grandmother (doesn't know anything about planes): I explain what an air traffic controller does and what MUAC is (about 3 min). She asks simple questions.
2) A sceptical friend: "Isn't it all automated now? Why do they need people?" "Isn't it super stressful for no reason?" "Why go to the Netherlands?" I answer convincingly.
3) A journalist doing a radio interview: 4 sharp questions about safety, staff shortages, delays and the future of the job. Short, professional answers.""",
    fluency="Ask me to give the grandmother explanation again in about 1.5 minutes.",
    homework="Record your 1-minute 'in a nutshell' explanation of what an air traffic controller does.")

add(n=69, duration="30-35 min (full simulation: best on a day off)", week=12, day=3, title="Group task 5: final simulation", strand="ATC group assessment",
    sr="Završna simulacija. Primeni sve: struktura na početku, aktivno slušanje, uključivanje tihih članova, vreme, sumiranje.",
    goal="Show everything you've practised in a demanding group simulation.",
    phrases=["shall we take two minutes to make sure we all understand the task?", "I think we're mixing up two issues here", "that's a really good point, and it links to ...", "I hear what you're saying, but ...", "can I suggest a compromise?", "to wrap up, we've agreed on ..."],
    grammar="All discussion functions: proposing, agreeing, disagreeing, clarifying, summarising, managing time.",
    warmup=["What did you learn from the earlier group tasks?", "What's your personal goal for this simulation?", "What will you do if someone dominates?"],
    main="""Final group simulation, about 15 minutes. You play four candidates; say the name first; 1-2 sentences each:
- Sven (dominant, talks over others),
- Maja (quiet, very smart, only speaks when invited),
- Pablo (jokes a lot, loses focus),
- Ingrid (detail-oriented, slows the group down).
Scenario: we are a crisis team at an airline. A volcanic ash cloud has closed airspace over northern Europe for an expected 3-5 days. We have 40 aircraft out of position, 15,000 passengers stranded in 12 cities, crews who will soon exceed legal duty hours, and a limited budget.
We must agree a plan for: passenger priorities (who gets help first), communication to passengers and media, crew and aircraft, and what we need from authorities.
New information after about 7 of my turns: one forecast now says airspace may reopen in 36 hours, but it's uncertain.
New information after about 14 of my turns: the CEO wants one clear recommendation in 2 minutes.
Afterwards, step out and give a spoken assessment in 3 sentences: would this likely pass, my best moment, my biggest missed opportunity (scores go in the written LOG). Then the language feedback.""",
    homework="Record a 1-minute recommendation to the CEO based on your group's plan.")

add(n=70, duration="30-35 min (full mock interview)", week=12, day=4, title="Final mock interview", strand="ATC interview",
    sr="Poslednji probni intervju. Snimi svoj odgovor \"Why do you want to be a controller?\" i uporedi ga sa lekcijom 5. Trebalo bi da čuješ veliku razliku!",
    goal="Perform a complete, realistic interview at your best level.",
    phrases=["I'm glad you asked that", "there are two reasons ...", "I've prepared for this by ...", "it's something I take seriously", "I'd like to think that ...", "thank you for the opportunity"],
    grammar="Overall accuracy and range: aim for no article or tense errors in key answers.",
    warmup=["How did you sleep?", "What's one thing you want the board to remember about you?", "Ready?"],
    main="""You are the full MUAC selection board (say the name before each question): Pieter (senior controller), Dr. Weber (psychologist), Ms. Claes (HR/training). Realistic, neutral, a bit tough. About 15-18 minutes (12-14 main questions plus follow-ups).
Mix all question types, one at a time, with follow-ups:
- Motivation: "Why ATC? Why MUAC? Why now?"
- Knowledge: "What does MUAC do? What's the difference between area, approach and tower control? What do you know about the training and its failure rate?"
- Competency (STAR): teamwork, a mistake, pressure, conflict.
- Situational: "You're unsure whether a colleague's instruction was correct. What do you do?"
- Personality (Weber): "What are you most afraid of in this job?" "How do you handle repetitive work?" "Describe yourself in three words, and give evidence for each."
- Closing: "Is there anything else you'd like us to know?" "Any questions?"
Include one stress moment: interrupt one long answer politely ("Sorry, could you get to the point?") and see how I react.
At the end, before the language feedback, tell me honestly in 2-3 sentences: would this performance likely pass, and the 2 most important things to improve before the real interview.""",
    homework="Record your 1-minute answer to 'Why do you want to be an air traffic controller?' and compare it with your lesson 5 recording.")

# lessons for reviews and tests in weeks
REVIEWS = {6: [1,2,3,4,5], 12: [7,8,9,10,11], 18: [13,14,15,16,17], 30: [25,26,27,28,29], 36: [31,32,33,34,35],
           42: [37,38,39,40,41], 54: [49,50,51,52,53], 60: [55,56,57,58,59], 66: [61,62,63,64,65]}
MONTH_REVIEWS = {23: (4, [1,2,3,4,5,7,8,9,10,11,13,14,15,16,17,19,20,21,22]),
                 47: (8, [25,26,27,28,29,31,32,33,34,35,37,38,39,40,41,43,44,45,46]),
                 71: (12, [49,50,51,52,53,55,56,57,58,59,61,62,63,64,65,67,68,69,70])}
TESTS = {24: (4, "B", 1), 48: (8, "C", 2), 72: (12, "D", 3)}
