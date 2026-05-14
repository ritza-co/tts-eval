SCENARIO_ID    = "nineteen_eighty_four"
SCENARIO_LABEL = "1984 — Big Brother"
SCENARIO_TYPE  = "narration"

# Split at sentence boundaries so every segment fits Groq's 200-char limit.
SEGMENTS = [
    "The hallway smelt of boiled cabbage and old rag mats. At one end of it a coloured poster, too large for the interior, had been tacked to the wall.",
    "It depicted simply an enormous face, more than a metre wide: the face of a man of about forty-five, with a heavy black moustache and ruggedly handsome features.",
    "BIG BROTHER IS WATCHING YOU, the caption beneath it ran.",
]

# One voice per provider — British accents where available, all new voices.
VOICES: dict[str, str] = {
    "openai":       "onyx",                                     # deep authoritative male
    "xai":          "ara",                                      # warm narrator female
    "inworld":      "Timothy",                                  # unused male
    "gemini":       "Fenrir",                                   # deep male, new
    "elevenlabs":   "onwK4e9ZLuTAKqWW03F9",                   # Daniel, British male narrator
    "cartesia":     "79f8b5fb-2cc8-479a-80df-29f7a7cf1a3e",   # Theo – Modern Narrator, steady enunciating male
    "lmnt":         "morgan",                                   # mature British female
    "hume":         "Nature Documentary Narrator",              # British RP male, authoritative
    "voxtral":      "gb_jane_neutral",                          # British female, neutral
    "rime":         "celeste",                                  # female narrator
    "smallest":     "alistair",                                 # British-sounding male
    "azure":        "en-GB-ThomasNeural",                      # British male neural
    "aws":          "Arthur",                                   # British male neural
    "deepgram":     "aura-2-orion-en",                         # smooth balanced male
    "groq":         "austin",                                   # last unused Groq voice
    "unrealspeech": "Oliver",                                   # British-sounding male
}
