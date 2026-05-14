SCENARIO_ID = "the_news"
SCENARIO_LABEL = "The News"

# (character, text) — plain text only, no inline tags
LINES = [
    ("A", "Okay, I wasn't supposed to say anything yet, but I cannot wait — I got the job. The one I've been going on about."),
    ("B", "Shut up. Are you serious right now. I told you didn't I, I told you they'd pick you."),
    ("A", "You told me about forty times, yes. I'm still in shock. I need someone to confirm this is actually real."),
    ("B", "It's real. You got the job and we are going out tonight whether you like it or not."),
]

# (voice_id_for_A, voice_id_for_B) per provider key
VOICE_PAIRS: dict[str, tuple[str, str]] = {
    "openai":        ("nova",                                    "echo"),
    "xai":           ("ara",                                     "rex"),
    "inworld":       ("Sarah",                                   "Edward"),
    "gemini":        ("Aoede",                                   "Puck"),
    "elevenlabs":    ("21m00Tcm4TlvDq8ikWAM",                   "pNInz6obpgDQGcFmaJgB"),
    "cartesia":      ("f786b574-daa5-4673-aa0c-cbe3e8534c02",   "a5136bf9-224c-4d76-b823-52bd5efcffcc"),
    "lmnt":          ("leah",                                    "daniel"),
    "hume":          ("Imani Carter",                            "Colton Rivers"),
    "voxtral":       ("en_paul_excited",                         "en_paul_cheerful"),
    "rime":          ("celeste",                                 "orion"),
    "smallest":      ("avery",                                   "john"),
    "azure":         ("en-US-AvaNeural",                        "en-US-AndrewNeural"),
    "aws":           ("Joanna",                                  "Matthew"),
    "deepgram":      ("aura-2-asteria-en",                      "aura-2-orion-en"),
    "groq":          ("diana",                                   "daniel"),
    "unrealspeech":  ("Emily",                                   "Ethan"),
}
