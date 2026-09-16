# """
# gemini_client.py — calls the Gemini model configured in your "Agent Platform /
# Studio / Chat" console to turn a raw Sanskrit sentence into sb_words JSON.

# This mirrors what Studio's "</> Code" button generated for you — not a
# system_instruction, but worked examples baked into the conversation history
# (few-shot prompting). The model "thinks out loud" before answering, so the
# JSON comes wrapped in a ```json fence after some reasoning text; we strip
# that out before parsing.

# SETUP
# -----
# 1. pip install --upgrade google-genai
# 2. Get an API key (Vertex AI Express Mode — no service account needed):
#      https://console.cloud.google.com/expressmode
#    (Given your project is "gen-lang-client-0...", you're very likely already
#    set up for this — check APIs & Services > Credentials for an existing key.)
# 3. export GOOGLE_CLOUD_API_KEY="your-key-here"
# 4. RAW_EXCHANGES below holds a handful of the worked examples from the code
#    you pasted (I kept 5 representative ones rather than hand-retyping all
#    ~20 — few-shot prompts work fine with fewer examples, and this keeps the
#    file maintainable). If you want the exact full set, copy each
#    "Now for this <sentence>" / ```json {...}``` pair from your Studio
#    "</> Code" export and append them as (sentence, dict) tuples below.
# """
# import os
# import re
# import json

# from google import genai
# from google.genai import types

# # MODEL_ID = os.environ.get("GEMINI_MODEL_ID", "gemini-1.5-flash")

# PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "shabdabodha-503806")
# LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
# DEFAULT_MODEL = "projects/shabdabodha-503806/locations/us-central1/models/8764691519874531328"

# MODEL_ID = os.environ.get("GEMINI_MODEL_ID", DEFAULT_MODEL)


# def _client():
#     project = os.environ.get("GOOGLE_CLOUD_PROJECT", "shabdabodha-503806")
#     location = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
#     return genai.Client(vertexai=True, project=project, location=location)

# def _p(text: str) -> types.Part:
#     return types.Part.from_text(text=text)


# # ── Few-shot examples: (sanskrit_sentence, expected_json_answer) ───────────
# # The first tuple's sentence also carries the full task instructions (see
# # INSTRUCTIONS_HEADER) exactly like your Studio export's first turn did;
# # every example after that is just "Now for this <sentence>" the same way
# # Studio phrased its follow-up turns.
# RAW_EXCHANGES = [
#     ("बालः पादाभ्यां गृहं गच्छति।", {
#         "sb_words": "(प्रकृ-बाल_प्रनि-त्यर्थ-बाल_वि)(प्रकृ-पाद_प्रनि-करण_वि)(प्रकृ-गृह_प्रनि-कर्म_वि)(वर्तमान_प्रनि-((प्रपु-एव_प्रनि-कर्तृ_वि)_प्रनि-गमन_वि)_वि)",
#         "sb_sentence": "(वर्तमान_प्रनि-(((प्रकृ-पाद_प्रनि-करण_वि)_प्रनि-(प्रकृ-गृह_प्रनि-कर्म_वि)_वि)_प्रनि-(((प्रकृ-बाल_प्रनि-त्यर्थ-बाल_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-गमन_वि)_वि)_वि)",
#         "traditional_view": "वर्तमानकालिकः पादकरणकः गृहकर्मकः बालभिन्न-प्रथमपुरुषैकवचन-कर्तृकः गमनानुकूलव्यापारः",
#     }),
#     ("गुरुः बालकं धर्मं ब्रूते।", {
#         "sb_words": "(प्रकृ-गुरु_प्रनि-त्यर्थ-गुरु_वि)(प्रकृ-बालक_प्रनि-गौणकर्म_वि)(प्रकृ-धर्म_प्रनि-मुख्यकर्म_वि)(वर्तमान_प्रनि-((प्रपु-एव_प्रनि-कर्तृ_वि)_प्रनि-वचन_वि)_वि)",
#         "sb_sentence": "(वर्तमान_प्रनि-((प्रकृ-बालक_प्रनि-गौणकर्म_वि)_प्रनि-((प्रकृ-धर्म_प्रनि-मुख्यकर्म_वि)_प्रनि-(((प्रकृ-गुरु_प्रनि-त्यर्थ-गुरु_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-वचन_वि)_वि)_वि)_वि)",
#         "traditional_view": "वर्तमानकालिकः बालकगौणकर्मकः धर्ममुख्यकर्मकः गुरुभिन्न-प्रथमपुरुषैकवचन-कर्तृकः वचनानुकूलव्यापारः",
#     }),
#     ("कृष्णः गोकुलात् आगच्छति।", {
#         "sb_words": "(प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)(प्रकृ-गोकुल_प्रनि-अपादान_वि)(वर्तमान_प्रनि-((प्रपु-एव_प्रनि-कर्तृ_वि)_प्रनि-आगमन_वि)_वि)",
#         "sb_sentence": "(वर्तमान_प्रनि-((प्रकृ-गोकुल_प्रनि-अपादान_वि)_प्रनि-(((प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-आगमन_वि)_वि)_वि)",
#         "traditional_view": "वर्तमानकालिकः गोकुल-अपादानकः कृष्ण-भिन्न-प्रथमपुरुषैकवचन-कर्तृकः आगमनानुकूलव्यापारः",
#     }),
#     ("देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते।", {
#         "sb_words": "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-वैयाकरण_प्रनि-निर्धारण_वि)(प्रकृ-श्रेष्ठ_प्रनि_विशेषण_वि)(वर्तमान_प्रनि-((प्रपु-एव_प्रनि-कर्तृ_वि)_प्रनि-वर्तन_वि)_वि)",
#         "sb_sentence": "(वर्तमान_प्रनि-(((प्रकृ-वैयाकरण_प्रनि-निर्धारण_वि)_प्रनि-(प्रकृ-श्रेष्ठ_प्रनि_विशेषण_वि)_वि)_प्रनि-(((प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-वर्तन_वि)_वि)_वि)",
#         "traditional_view": "वर्तमानकालिकः वैयाकरणनिर्धारणविशिष्ट-श्रेष्ठविशेषणविशिष्ट-देवदत्तभिन्न-प्रथमपुरुषैकवचन-कर्तृकः वर्तनानुकूलव्यापारः",
#     }),
#     ("वृद्धः पादाभ्यां खञ्जः वर्तते।", {
#         "sb_words": "(प्रकृ-वृद्ध_प्रनि-त्यर्थ-वृद्ध_वि)(प्रकृ-पाद_प्रनि-अङ्गविकार_वि)(प्रकृ-खञ्ज_प्रनि-त्यर्थ-खञ्ज_वि)(वर्तमान_प्रनि-((प्रपु-एव_प्रनि-कर्तृ_वि)_प्रनि-वर्तन_वि)_वि)",
#         "sb_sentence": "(वर्तमान_प्रनि-(((प्रकृ-पाद_प्रनि-अङ्गविकार_वि)_प्रनि-((प्रकृ-खञ्ज_प्रनि-त्यर्थ-खञ्ज_वि)_प्रनि-((प्रकृ-वृद्ध_प्रनि-त्यर्थ-वृद्ध_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_वि)_वि)_प्रनि-वर्तन_वि)_वि)",
#         "traditional_view": "वर्तमानकालिकः पादविकारविशिष्ट-खञ्जविशिष्ट-वृद्धभिन्न-प्रथमपुरुषैकवचन-कर्तृकः वर्तनानुकूलव्यापारः",
#     }),
# ]

# INSTRUCTIONS_HEADER = """Part 1:
# Instructions:
# You are a Sanskrit grammar expert. We want you to analyze the given sentences for their morphology in terms of POS tags and understand the Karaka and non-karaka mappings. Assuming you have root and suffix knowledge for the Sanskrit dataset, and the finite verb is the head, if missing, please add it as per the context.

# 1. Sentence and English meanings: Read the Sanskrit Sentence from the user input and give the English translation.
# 2. Shabdabodha (SB) of the word: Generate the Word Meaning (WM) of each Sanskrit word present in the given sentence for every word in the sentence.
# 3. Shabdabodha (SB) of the sentence: According to the Karaka and non-karaka information, generate the linking of word meanings as derived from step 2, i.e., Shabdabodha (SB) of the word.

# Note: At Step 2 "Shabdabodha (SB) of the word", regarding the निपातs in the form of this syntax (प्रकृ_अथ_प्रनि_त्यर्थ_अथ_वि), (replace the indeclinable "अथ" by the specific terms present in particular cases, for example, वा अनु, etc.) to maintain the word form itself as its meaning, as the dropped case suffixes do not convey any meaning for the निपातs. But, at step 3 "Shabdabodha (SB) of the sentence", निपात must be linked to their corresponding headwords as per the context. However, the उपसर्ग will be merged with the verbal root meaning at step 2.

# Part 2:
# Instructions:
# For the expected result as a final one line output, according to the traditional view, can be the result. for example:
# Take the output of part 1 i.e., step 3: Shabdabodha (SB) of the sentence, as input to this Part 2 :
# (वर्तमान_प्रनि-((प्रकृ-वन_प्रनि-कर्म_वि)_प्रनि-(((प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-गमन_वि)_वि)_वि)
# And generate the result in the following style:
# वर्तमानकालिकः ग्रामकर्मकः रामाभिन्न-प्रथमपुरुषैकवचन-कर्तृकः गमनानुकूलव्यापारः
# Hint: The meaning linked to the main head will be represented as one segment. The sublinks will be indicated by "-" to their respective heads. The main head is decided by counting the maximum number of "_वि)" tags. So who has the most number of "_वि)" is the main head for that sentence.


# {sentence}


# Give it as json"""


# def _build_contents(sentence: str):
#     contents = []
#     for i, (ex_sentence, ex_json) in enumerate(RAW_EXCHANGES):
#         user_text = (
#             INSTRUCTIONS_HEADER.format(sentence=ex_sentence) if i == 0
#             else f"Now for this\n{ex_sentence}"
#         )
#         contents.append(types.Content(role="user", parts=[_p(user_text)]))
#         contents.append(types.Content(
#             role="model",
#             parts=[_p("```json\n" + json.dumps(ex_json, ensure_ascii=False, indent=2) + "\n```")]
#         ))
#     contents.append(types.Content(role="user", parts=[_p(f"Now for this\n{sentence}")]))
#     return contents


# _JSON_FENCE_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)


# def _extract_json(full_text: str) -> dict:
#     """The model 'thinks out loud' then answers in a ```json fence — take
#     the LAST such fence in the response (the actual answer, not any fence
#     that might appear inside its reasoning text)."""
#     matches = _JSON_FENCE_RE.findall(full_text)
#     raw = matches[-1] if matches else full_text.strip()
#     try:
#         return json.loads(raw)
#     except json.JSONDecodeError as e:
#         raise ValueError(f"Model did not return valid JSON: {e}\nRaw output was:\n{full_text[:800]}")


# def generate_sb_words(sentence: str) -> dict:
#     """Calls the model with the same few-shot history as your Studio prompt,
#     swapping in `sentence` as the final example to solve. Returns a dict with
#     sb_words / sb_sentence / traditional_view. Raises RuntimeError/ValueError
#     on config or parsing problems."""
#     if not sentence or not sentence.strip():
#         raise ValueError("sentence is required")

#     client = _client()
#     contents = _build_contents(sentence.strip())

#     config = types.GenerateContentConfig(
#         temperature=1,
#         top_p=0.95,
#         max_output_tokens=65535,
#         safety_settings=[
#             types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
#             types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
#             types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
#             types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF"),
#         ],
#         tools=[types.Tool(google_search=types.GoogleSearch())],
#     )

#     full_text = []
#     for chunk in client.models.generate_content_stream(
#         model=MODEL_ID, contents=contents, config=config,
#     ):
#         if not chunk.candidates or not chunk.candidates[0].content or not chunk.candidates[0].content.parts:
#             continue
#         if chunk.text:
#             full_text.append(chunk.text)

#     text = "".join(full_text)
#     if not text:
#         raise RuntimeError("Model returned an empty response.")

#     data = _extract_json(text)
#     if "sb_words" not in data:
#         raise ValueError(f"Model response is missing 'sb_words': {data}")
#     return data


import os
import re
import json
import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig, SafetySetting, HarmCategory, HarmBlockThreshold

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "shabdabodha-503806")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
# Using your deployed endpoint ID:
ENDPOINT_ID = os.environ.get("GEMINI_ENDPOINT_ID", "8107363886371438592")

# Initialize Vertex AI with ADC
vertexai.init(project=PROJECT_ID, location=LOCATION)

RAW_EXCHANGES = [
    ("रामः वनम् गच्छति।", {
        "sb_words": "(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\n(प्रकृ-वन_प्रनि-त्यर्थ-वन_वि)(प्रकृ-अम्_प्रनि-कर्म_वि)\n(प्रकृ-गम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)",
        "sb_sentence": "(वर्तमान_प्रनि-((प्रकृ-वन_प्रनि-कर्म_वि)_प्रनि-(((प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-गमन_वि)_वि)_वि)",
        "traditional_view": "वर्तमानकालिकः वनकर्मकः रामाभिन्न-प्रथमपुरुषैकवचन-कर्तृकः गमनानुकूलव्यापारः",
    }),
    ("गुरुः बालकं धर्मं ब्रूते।", {
        "sb_words": "(प्रकृ-गुरु_प्रनि-त्यर्थ-गुरु_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\n(प्रकृ-बालक_प्रनि-त्यर्थ-बालक_वि)(प्रकृ-अम्_प्रनि-गौणकर्म_वि)\n(प्रकृ-धर्म_प्रनि-त्यर्थ-धर्म_वि)(प्रकृ-अम्_प्रनि-मुख्यकर्म_वि)\n(प्रकृ-ब्रू_प्रनि-व्यापार_वि)(प्रकृ-ते_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ते_प्रनि-वर्तमानकाल_वि)(प्रकृ-ते_प्रनि-एकवचन_वि)",
        "sb_sentence": "(वर्तमान_प्रनि-((प्रकृ-बालक_प्रनि-गौणकर्म_वि)_प्रनि-((प्रकृ-धर्म_प्रनि-मुख्यकर्म_वि)_प्रनि-(((प्रकृ-गुरु_प्रनि-त्यर्थ-गुरु_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-वचन_वि)_वि)_वि)_वि)",
        "traditional_view": "वर्तमानकालिकः बालकगौणकर्मकः धर्ममुख्यकर्मकः गुरुभिन्न-प्रथमपुरुषैकवचन-कर्तृकः वचनानुकूलव्यापारः",
    }),
    ("कृष्णः गोकुलात् आगच्छति।", {
        "sb_words": "(प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\n(प्रकृ-गोकुल_प्रनि-त्यर्थ-गोकुल_वि)(प्रकृ-ङसि_प्रनि-अपादान_वि)\n(प्रकृ-आगम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)",
        "sb_sentence": "(वर्तमान_प्रनि-((प्रकृ-गोकुल_प्रनि-अपादान_वि)_प्रनि-(((प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-आगमन_वि)_वि)_वि)",
        "traditional_view": "वर्तमानकालिकः गोकुल-अपादानकः कृष्ण-भिन्न-प्रथमपुरुषैकवचन-कर्तृकः आगमनानुकूलव्यापारः",
    }),
    ("देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते।", {
        "sb_words": "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\n(प्रकृ-वैयाकरण_प्रनि-त्यर्थ-वैयाकरण_वि)(प्रकृ-सुप्_प्रनि-अधिकरण_वि)\n(प्रकृ-श्रेष्ठ_प्रनि-विशेषण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\n(प्रकृ-वृत्_प्रनि-व्यापार_वि)(प्रकृ-ते_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ते_प्रनि-वर्तमानकाल_वि)(प्रकृ-ते_प्रनि-एकवचन_वि)",
        "sb_sentence": "(वर्तमान_प्रनि-(((प्रकृ-वैयाकरण_प्रनि-निर्धारण_वि)_प्रनि-(प्रकृ-श्रेष्ठ_प्रनि_विशेषण_वि)_वि)_प्रनि-(((प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-वर्तन_वि)_वि)_वि)",
        "traditional_view": "वर्तमानकालिकः वैयाकरणनिर्धारणविशिष्ट-श्रेष्ठविशेषणविशिष्ट-देवदत्तभिन्न-प्रथमपुरुषैकवचन-कर्तृकः वर्तनानुकूलव्यापारः",
    }),
    ("वृद्धः पादाभ्यां खञ्जः वर्तते।", {
        "sb_words": "(प्रकृ-वृद्ध_प्रनि-त्यर्थ-वृद्ध_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\n(प्रकृ-पाद_प्रनि-त्यर्थ-पाद_वि)(प्रकृ-भ्याम्_प्रनि-अङ्गविकार_वि)\n(प्रकृ-खञ्ज_प्रनि-विशेषण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\n(प्रकृ-वृत्_प्रनि-व्यापार_वि)(प्रकृ-ते_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ते_प्रनि-वर्तमानकाल_वि)(प्रकृ-ते_प्रनि-एकवचन_वि)",
        "sb_sentence": "(वर्तमान_प्रनि-(((प्रकृ-पाद_प्रनि-अङ्गविकार_वि)_प्रनि-((प्रकृ-खञ्ज_प्रनि-त्यर्थ-खञ्ज_वि)_प्रनि-((प्रकृ-वृद्ध_प्रनि-त्यर्थ-वृद्ध_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_वि)_वि)_प्रनि-वर्तन_वि)_वि)",
        "traditional_view": "वर्तमानकालिकः पादविकारविशिष्ट-खञ्जविशिष्ट-वृद्धभिन्न-प्रथमपुरुषैकवचन-कर्तृकः वर्तनानुकूलव्यापारः",
    }),
]

INSTRUCTIONS_HEADER = """Part 1:
Instructions:
You are a Sanskrit grammar expert. We want you to analyze the given sentences for their morphology in terms of POS tags and understand the Karaka and non-karaka mappings. Assuming you have root and suffix knowledge for the Sanskrit dataset, and the finite verb is the head, if missing, please add it as per the context.

1. Sentence and English meanings: Read the Sanskrit Sentence from the user input and give the English translation.
2. Shabdabodha (SB) of the word: Generate the Word Meaning (WM) of each Sanskrit word present in the given sentence for every word in the sentence.
3. Shabdabodha (SB) of the sentence: According to the Karaka and non-karaka information, generate the linking of word meanings as derived from step 2, i.e., Shabdabodha (SB) of the word.

Note: At Step 2 "Shabdabodha (SB) of the word", regarding the निपातs in the form of this syntax (प्रकृ_अथ_प्रनि_त्यर्थ_अथ_वि), (replace the indeclinable "अथ" by the specific terms present in particular cases, for example, वा अनु, etc.) to maintain the word form itself as its meaning, as the dropped case suffixes do not convey any meaning for the निपातs. But, at step 3 "Shabdabodha (SB) of the sentence", निपात must be linked to their corresponding headwords as per the context. However, the उपसर्ग will be merged with the verbal root meaning at step 2.

Part 2:
Instructions:
For the expected result as a final one line output, according to the traditional view, can be the result. for example:
Take the output of part 1 i.e., step 3: Shabdabodha (SB) of the sentence, as input to this Part 2 :
(वर्तमान_प्रनि-((प्रकृ-वन_प्रनि-कर्म_वि)_प्रनि-(((प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-गमन_वि)_वि)_वि)
And generate the result in the following style:
वर्तमानकालिकः ग्रामकर्मकः रामाभिन्न-प्रथमपुरुषैकवचन-कर्तृकः गमनानुकूलव्यापारः
Hint: The meaning linked to the main head will be represented as one segment. The sublinks will be indicated by "-" to their respective heads. The main head is decided by counting the maximum number of "_वि)" tags. So who has the most number of "_वि)" is the main head for that sentence.


{sentence}


Give it as json"""

_JSON_FENCE_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)

def _extract_json(full_text: str) -> dict:
    matches = _JSON_FENCE_RE.findall(full_text)
    raw = matches[-1] if matches else full_text.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"Model did not return valid JSON: {e}\nRaw output was:\n{full_text[:800]}")

def generate_sb_words(sentence: str) -> dict:
    if not sentence or not sentence.strip():
        raise ValueError("sentence is required")

    # Connect directly to your specific deployed Vertex AI Endpoint
    endpoint_resource = f"projects/{PROJECT_ID}/locations/{LOCATION}/endpoints/{ENDPOINT_ID}"
    model = GenerativeModel(endpoint_resource)

    # Build prompt with instruction header & few-shot history
    prompt_parts = []
    for i, (ex_sentence, ex_json) in enumerate(RAW_EXCHANGES):
        if i == 0:
            prompt_parts.append(INSTRUCTIONS_HEADER.format(sentence=ex_sentence))
        else:
            prompt_parts.append(f"Now for this\n{ex_sentence}")
        prompt_parts.append("```json\n" + json.dumps(ex_json, ensure_ascii=False, indent=2) + "\n```")

    prompt_parts.append(f"Now for this\n{sentence.strip()}")

    config = GenerationConfig(
        temperature=1.0,
        top_p=0.95,
        max_output_tokens=8192,
    )

    safety_settings = {
        HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
    }

    response = model.generate_content(
        prompt_parts,
        generation_config=config,
        safety_settings=safety_settings,
    )

    if not response.text:
        raise RuntimeError("Model returned an empty response.")

    data = _extract_json(response.text)
    if "sb_words" not in data:
        raise ValueError(f"Model response is missing 'sb_words': {data}")

    data["model_name"] = f"gemini-2.5-pro-sb:{ENDPOINT_ID}"
    return data