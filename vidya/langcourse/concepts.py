# Vidya Open: the beginner language course, concept list (shared by every language)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
# Content licence: CC BY-SA 4.0.
"""One list of everyday words and phrases, grouped into units, roughly CEFR level A1 ("beginner").
Each concept: (English word, part of speech, sense hint used to pick the right Wiktionary translation, picture).
The picture is a standard emoji, drawn by the learner's own device, so it works offline and needs no reading.
Every language gets the same course automatically; adding a language to the app adds its course on the next build."""

UNITS = [
    ("greetings", "Hello and goodbye", "👋", [
        ("hello", "intj", "greeting", "👋"), ("goodbye", "intj", "farewell", "👋"), ("good morning", "phrase", "greeting", "🌅"),
        ("good night", "phrase", "farewell", "🌙"), ("thank you", "phrase", "expression of gratitude", "🙏"), ("please", "adv", "polite request", "🙂"),
        ("yes", "particle", "affirmative", "✅"), ("no", "particle", "negative", "❌"), ("sorry", "intj", "apology", "😔"),
        ("welcome", "intj", "greeting", "🤗")]),
    ("people", "People and family", "👪", [
        ("mother", "noun", "female parent", "👩"), ("father", "noun", "male parent", "👨"), ("child", "noun", "young person", "🧒"),
        ("baby", "noun", "very young child", "👶"), ("brother", "noun", "male sibling", "👦"), ("sister", "noun", "female sibling", "👧"),
        ("family", "noun", "parents and children", "👪"), ("friend", "noun", "person one likes", "🤝"), ("teacher", "noun", "person who teaches", "🧑‍🏫"),
        ("doctor", "noun", "physician", "🧑‍⚕️"), ("man", "noun", "adult male", "👨"), ("woman", "noun", "adult female", "👩"),
        ("boy", "noun", "young male", "👦"), ("girl", "noun", "young female", "👧")]),
    ("body", "My body", "🧍", [
        ("head", "noun", "part of the body", "🙂"), ("eye", "noun", "organ of sight", "👁️"), ("ear", "noun", "organ of hearing", "👂"),
        ("nose", "noun", "organ of smell", "👃"), ("mouth", "noun", "opening for eating", "👄"), ("hand", "noun", "part of the arm", "✋"),
        ("foot", "noun", "part of the leg", "🦶"), ("tooth", "noun", "in the mouth", "🦷"), ("hair", "noun", "on the head", "💇"),
        ("heart", "noun", "organ that pumps blood", "❤️")]),
    ("colours", "Colours", "🎨", [
        ("red", "adj", "colour", "🟥"), ("blue", "adj", "colour", "🟦"), ("green", "adj", "colour", "🟩"), ("yellow", "adj", "colour", "🟨"),
        ("orange", "adj", "colour", "🟧"), ("purple", "adj", "colour", "🟪"), ("black", "adj", "colour", "⬛"), ("white", "adj", "colour", "⬜"),
        ("brown", "adj", "colour", "🟫")]),
    ("food", "Food and drink", "🍎", [
        ("water", "noun", "liquid", "💧"), ("bread", "noun", "baked food", "🍞"), ("rice", "noun", "grain", "🍚"), ("milk", "noun", "white liquid", "🥛"),
        ("apple", "noun", "fruit", "🍎"), ("banana", "noun", "fruit", "🍌"), ("egg", "noun", "laid by a bird", "🥚"), ("fish", "noun", "animal food", "🐟"),
        ("tea", "noun", "drink", "🍵"), ("salt", "noun", "seasoning", "🧂"), ("vegetable", "noun", "plant food", "🥕"), ("fruit", "noun", "food", "🍇")]),
    ("animals", "Animals", "🐾", [
        ("dog", "noun", "animal", "🐕"), ("cat", "noun", "animal", "🐈"), ("cow", "noun", "animal", "🐄"), ("horse", "noun", "animal", "🐎"),
        ("bird", "noun", "animal", "🐦"), ("chicken", "noun", "bird", "🐔"), ("goat", "noun", "animal", "🐐"), ("sheep", "noun", "animal", "🐑"),
        ("elephant", "noun", "animal", "🐘"), ("lion", "noun", "animal", "🦁"), ("monkey", "noun", "animal", "🐒"), ("camel", "noun", "animal", "🐪")]),
    ("home", "Home and school", "🏠", [
        ("house", "noun", "building to live in", "🏠"), ("door", "noun", "entrance", "🚪"), ("bed", "noun", "furniture for sleeping", "🛏️"),
        ("table", "noun", "furniture", "🪑"), ("book", "noun", "printed pages", "📖"), ("pen", "noun", "writing tool", "🖊️"),
        ("school", "noun", "place of learning", "🏫"), ("phone", "noun", "telephone", "📱"), ("key", "noun", "opens a lock", "🔑"),
        ("chair", "noun", "seat", "🪑"), ("window", "noun", "opening in a wall", "🪟")]),
    ("nature", "Nature and weather", "🌳", [
        ("sun", "noun", "star", "☀️"), ("moon", "noun", "satellite", "🌙"), ("star", "noun", "in the sky", "⭐"), ("rain", "noun", "water from clouds", "🌧️"),
        ("tree", "noun", "plant", "🌳"), ("flower", "noun", "plant", "🌸"), ("river", "noun", "flowing water", "🏞️"), ("mountain", "noun", "high land", "⛰️"),
        ("sea", "noun", "salt water", "🌊"), ("fire", "noun", "flames", "🔥"), ("wind", "noun", "moving air", "💨"), ("snow", "noun", "frozen rain", "❄️")]),
    ("actions", "Doing things", "🏃", [
        ("eat", "verb", "consume food", "🍽️"), ("drink", "verb", "consume liquid", "🥤"), ("sleep", "verb", "rest", "😴"), ("walk", "verb", "move on foot", "🚶"),
        ("run", "verb", "move fast", "🏃"), ("read", "verb", "look at words", "📖"), ("write", "verb", "make letters", "✍️"), ("speak", "verb", "say words", "🗣️"),
        ("see", "verb", "perceive with eyes", "👀"), ("listen", "verb", "pay attention to sound", "👂"), ("go", "verb", "move", "➡️"), ("come", "verb", "move towards", "⬅️"),
        ("learn", "verb", "gain knowledge", "🧠"), ("play", "verb", "have fun", "⚽")]),
    ("describing", "Describing things", "📏", [
        ("big", "adj", "large", "🐘"), ("small", "adj", "little", "🐜"), ("hot", "adj", "high temperature", "🔥"), ("cold", "adj", "low temperature", "🧊"),
        ("good", "adj", "of high quality", "👍"), ("bad", "adj", "of low quality", "👎"), ("new", "adj", "recently made", "🆕"), ("old", "adj", "not new", "🏚️"),
        ("happy", "adj", "feeling joy", "😀"), ("sad", "adj", "feeling sorrow", "😢"), ("fast", "adj", "quick", "🐆"), ("slow", "adj", "not fast", "🐢")]),
    ("questions", "Questions", "❓", [
        ("what", "pron", "interrogative", "❓"), ("who", "pron", "interrogative", "🧑"), ("where", "adv", "interrogative", "📍"),
        ("when", "adv", "interrogative", "🕒"), ("why", "adv", "interrogative", "🤔"), ("how", "adv", "interrogative", "🛠️")]),
]

# Numbers, days and months come from CLDR (Unicode) and number-spelling rules, not from this list (see build.py).
NUMBERS = list(range(0, 11)) + [12, 15, 20, 21, 30, 50, 100]

# Simple sentence patterns: translated as whole sentences and checked like lesson text.
SENTENCES = [
    ("My name is Amina.", "👋"), ("I am a student.", "🧑‍🎓"), ("This is my mother.", "👩"), ("I have two brothers.", "👦"),
    ("I like apples.", "🍎"), ("The cat is small.", "🐈"), ("The sun is hot.", "☀️"), ("Where is the school?", "🏫"),
    ("I drink water every day.", "💧"), ("We read books at school.", "📖"), ("How are you?", "🙂"), ("I am fine, thank you.", "🙏"),
]
