SCENARIO_ID    = "annotations"
SCENARIO_LABEL = "Annotation Showcase — Expressive Controls"
SCENARIO_TYPE  = "annotated_narration"

# A narrator explicitly demonstrates each annotation type.
# The announcement is plain text; the demonstration uses the provider's annotation syntax.
# Same sentence used for the sad/excited pair so the contrast is obvious.
#
# Annotation types covered:
#   1. Laugh       — point-in-time sound
#   2. Sigh        — point-in-time sound
#   3. Gasp        — point-in-time sound
#   4. Whisper     — delivery mode (wraps text)
#   5. Sad         — emotion (same sentence as #6)
#   6. Excited     — emotion (same sentence as #5)
#   7. Singing     — special mode (where supported)

_EMOTION = "I've been thinking about this for a long time."

SCRIPTS: dict[str, list[str]] = {

    # ── ElevenLabs eleven_v3: [tag] inline ───────────────────────────────────
    "elevenlabs": [
        "I can laugh. [laughs]",
        "I can sigh. [sighs]",
        "I can gasp. [gasps]",
        "I can whisper. [whispers] This is what it sounds like.",
        f"Now the same line, said sadly. [sad] {_EMOTION}",
        f"And said excitedly. [excited] {_EMOTION}",
        "And I can try to sing. [sings] La la la la la.",
    ],

    # ── Gemini: [tag] inline ──────────────────────────────────────────────────
    "gemini": [
        "I can laugh. [laughs]",
        "I can sigh. [sighs]",
        "I can gasp. [gasp]",
        "I can whisper. [whispers] This is what it sounds like.",
        f"Now the same line, said sadly. [sad] {_EMOTION}",
        f"And said excitedly. [excited] {_EMOTION}",
        "And I can try to sing. [sings] La la la la la.",
    ],

    # ── xAI: [point-in-time] + <wrap>text</wrap> ─────────────────────────────
    "xai": [
        "I can laugh. [laugh]",
        "I can sigh. [sigh]",
        "I can gasp. [gasp]",
        "I can whisper. <whisper>This is what it sounds like.</whisper>",
        f"Now the same line, said sadly. [sad] {_EMOTION}",
        f"And said excitedly. [excited] {_EMOTION}",
        "And I can try to sing. [sings] La la la la la.",
    ],

    # ── Groq Orpheus: <emotion> point-in-time + [direction] wrapping ─────────
    # 200-char segment limit applies
    "groq": [
        "I can laugh. <laugh>",
        "I can sigh. <sigh>",
        "I can gasp. <gasp>",
        "I can whisper. [whisper] This is what it sounds like.",
        f"Now the same line, said sadly. <sad> {_EMOTION}",
        f"And said excitedly. <excited> {_EMOTION}",
        "And I can try to sing. <sings> La la la la la.",
    ],

    # ── Azure: <mstts:express-as style="..."> whole-sentence SSML wrapping ───
    # No standalone laugh/sigh/gasp/singing effects — those lines are plain.
    "azure": [
        "I can laugh.",
        "I can sigh.",
        "I can gasp.",
        "<mstts:express-as style='whispering'>I can whisper. This is what it sounds like.</mstts:express-as>",
        f"<mstts:express-as style='sad'>Now the same line, said sadly. {_EMOTION}</mstts:express-as>",
        f"<mstts:express-as style='excited'>And said excitedly. {_EMOTION}</mstts:express-as>",
        "And I can try to sing.",
    ],

    # ── Rime arcana: <laugh> <sigh> <whisper> — trying extras speculatively ──
    "rime": [
        "I can laugh. <laugh>",
        "I can sigh. <sigh>",
        "I can gasp. <gasp>",
        "<whisper>I can whisper. This is what it sounds like.</whisper>",
        f"Now the same line, said sadly. <sad> {_EMOTION}",
        f"And said excitedly. <excited> {_EMOTION}",
        "And I can try to sing. <sings> La la la la la.",
    ],
}

# Single expressive voice per provider
VOICES: dict[str, str] = {
    "elevenlabs": "JBFqnCBsd6RMkjVDRZzb",   # George — British male, wide emotion range
    "gemini":     "Orus",                     # Orus — firm, confident
    "xai":        "leo",                      # Leo — authoritative
    "groq":       "troy",                     # Troy — male
    "azure":      "en-US-GuyNeural",          # Guy — strong style support
    "rime":       "orion",                    # Orion — authoritative male
}
