SCENARIO_ID    = "pride_and_prejudice"
SCENARIO_LABEL = "Pride & Prejudice — Darcy's Proposal"
SCENARIO_TYPE  = "dialog"

# Chapter 34 — Darcy's first proposal. A = Darcy (M), B = Elizabeth (F).
# All lines ≤ 197 chars (within Groq's 200-char limit).
LINES = [
    ("A", "In vain I have struggled. It will not do. My feelings will not be repressed. You must allow me to tell you how ardently I admire and love you."),
    ("B", "I had not known you a month before I felt that you were the last man in the world whom I could ever be prevailed on to marry."),
    ("A", "And this is all the reply which I am to have the honour of expecting? I might perhaps wish to be informed why, with so little endeavour at civility, I am thus rejected."),
    ("B", "I might as well enquire why, with so evident a design of offending and insulting me, you chose to tell me that you liked me against your will, against your reason, and even against your character."),
    ("A", "You have said quite enough, madam. I perfectly comprehend your feelings, and have now only to be ashamed of what my own have been."),
    ("B", "You could not have made the offer of your hand in any possible way that would have tempted me to accept it."),
]

# A = Darcy (male, British where possible)
# B = Elizabeth (female, British where possible)
VOICE_PAIRS: dict[str, tuple[str, str]] = {
    "openai":       ("fable",                                   "shimmer"),                         # warm British-ish M / new F
    "xai":          ("leo",                                     "eve"),                             # authoritative M / new F
    "inworld":      ("Theodore",                                "Elizabeth"),                       # new M / literally Elizabeth
    "gemini":       ("Charon",                                  "Leda"),                            # new M / new F
    "elevenlabs":   ("JBFqnCBsd6RMkjVDRZzb",                   "XB0fDUnXU5powFXDhCwa"),           # George (British M) / Charlotte (British F)
    "cartesia":     ("4bc3cb8c-adb9-4bb8-b5d5-cbbef950b991",   "62ae83ad-4f6a-430b-af41-a9bede9286ca"),  # George Composed British M / Gemma British F
    "lmnt":         ("evander",                                 "sophie"),                          # weathered M / strong British F
    "hume":         ("Wise Wizard",                             "Lady Elizabeth"),                  # British RP M / British RP F
    "voxtral":      ("gb_oliver_excited",                       "gb_jane_sarcasm"),                 # British M / British F (perfect for Elizabeth)
    "rime":         ("orion",                                   "luna"),                            # M / new F
    "smallest":     ("william",                                 "imogen"),                          # British-sounding M / British-sounding F
    "azure":        ("en-GB-RyanNeural",                        "en-GB-LibbyNeural"),               # British M / British F
    "aws":          ("Brian",                                   "Emma"),                            # British M / British neural F
    "deepgram":     ("aura-2-zeus-en",                          "aura-2-asteria-en"),               # deep authoritative M / warm F
    "groq":         ("troy",                                    "autumn"),                          # new M / new F
    "unrealspeech": ("Arthur",                                  "Eleanor"),                         # British-name M / British-name F
}
