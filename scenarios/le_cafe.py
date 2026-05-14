SCENARIO_ID    = "le_cafe"
SCENARIO_LABEL = "Le Café — Code-Switching Monologue"
SCENARIO_TYPE  = "narration"

# A Parisian woman recounts her morning, slipping between French and English.
# All segments ≤ 200 chars (Groq hard limit).
SEGMENTS = [
    "Oh, you would not believe my morning. I woke up already late, and my café machine — c'était en panne.",
    "Can you imagine? No coffee. So I rush to the boulangerie on the corner, get a croissant,",
    "and the owner, Monsieur Lefebvre, he looks at me and says, 'Ah, you look tired today.'",
    "I said, 'Évidemment, it is Monday.' He laughed. Anyway, I am here now.",
    "Mais franchement, some mornings this city is magnifique and exhausting, all at once, tu sais?",
]

VOICES: dict[str, str] = {
    "xai":          "69smp8rm",              # Camille – native French female
    "elevenlabs":   "tRQeD4idfj7AuhU7ApjT",  # Marilène – native Parisian female
    "hume":         "Claire",                # French female
    "voxtral":      "fr_marie_neutral",      # native French female
    "rime":         "aurelie",               # native French female, France (lang=fra auto-set)
    "azure":        "fr-FR-DeniseNeural",    # native French female neural
    "aws":          "Lea",                   # native French female neural
    "deepgram":     "aura-2-agathe-fr",      # native French female
}
