import { GoogleGenAI, ThinkingLevel, Type, type Content } from "@google/genai";

export interface SbWordsGenerationResult {
  sb_words: string;
  sb_sentence?: string;
  traditional_view?: string;
  model_name: string;
}

const DEFAULT_MODEL = "gemini-4-hydrogen";

const RAW_EXCHANGES: Array<[string, { sb_words: string; sb_sentence: string; traditional_view: string }]> = [
  [
    "रामः वनम् गच्छति।",
    {
      sb_words:
        "(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)(प्रकृ-सु_प्रनि-त्यर्थ-राम_वि)\n(प्रकृ-वन_प्रनि-त्यर्थ-वन_वि)(प्रकृ-अम्_प्रनि-कर्म_वि)\n(प्रकृ-गम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)",
      sb_sentence:
        "(वर्तमान_प्रनि-((प्रकृ-वन_प्रनि-कर्म_वि)_प्रनि-(((प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-गमन_वि)_वि)_वि)",
      traditional_view:
        "वर्तमानकालिकः वनकर्मकः रामाभिन्न-प्रथमपुरुषैकवचन-कर्तृकः गमनानुकूलव्यापारः",
    },
  ],
  [
    "गुरुः बालकं धर्मं ब्रूते।",
    {
      sb_words:
        "(प्रकृ-गुरु_प्रनि-त्यर्थ-गुरु_वि)(प्रकृ-सु_प्रनि-त्यर्थ-गुरु_वि)\n(प्रकृ-बालक_प्रनि-त्यर्थ-बालक_वि)(प्रकृ-अम्_प्रनि-गौणकर्म_वि)\n(प्रकृ-धर्म_प्रनि-त्यर्थ-धर्म_वि)(प्रकृ-अम्_प्रनि-मुख्यकर्म_वि)\n(प्रकृ-ब्रू_प्रनि-व्यापार_वि)(प्रकृ-ते_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ते_प्रनि-वर्तमानकाल_वि)(प्रकृ-ते_प्रनि-एकवचन_वि)",
      sb_sentence:
        "(वर्तमान_प्रनि-((प्रकृ-बालक_प्रनि-गौणकर्म_वि)_प्रनि-((प्रकृ-धर्म_प्रनि-मुख्यकर्म_वि)_प्रनि-(((प्रकृ-गुरु_प्रनि-त्यर्थ-गुरु_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-वचन_वि)_वि)_वि)_वि)",
      traditional_view:
        "वर्तमानकालिकः बालकगौणकर्मकः धर्ममुख्यकर्मकः गुरुभिन्न-प्रथमपुरुषैकवचन-कर्तृकः वचनानुकूलव्यापारः",
    },
  ],
  [
    "कृष्णः गोकुलात् आगच्छति।",
    {
      sb_words:
        "(प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)(प्रकृ-सु_प्रनि-त्यर्थ-कृष्ण_वि)\n(प्रकृ-गोकुल_प्रनि-त्यर्थ-गोकुल_वि)(प्रकृ-ङसि_प्रनि-अपादान_वि)\n(प्रकृ-आगम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)",
      sb_sentence:
        "(वर्तमान_प्रनि-((प्रकृ-गोकुल_प्रनि-अपादान_वि)_प्रनि-(((प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-आगमन_वि)_वि)_वि)",
      traditional_view:
        "वर्तमानकालिकः गोकुल-अपादानकः कृष्ण-भिन्न-प्रथमपुरुषैकवचन-कर्तृकः आगमनानुकूलव्यापारः",
    },
  ],
  [
    "देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते।",
    {
      sb_words:
        "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-सु_प्रनि-त्यर्थ-देवदत्त_वि)\n(प्रकृ-वैयाकरण_प्रनि-त्यर्थ-वैयाकरण_वि)(प्रकृ-सुप्_प्रनि-अधिकरण_वि)\n(प्रकृ-श्रेष्ठ_प्रनि-विशेषण_वि)(प्रकृ-सु_प्रनि-त्यर्थ-श्रेष्ठ_वि)\n(प्रकृ-वृत्_प्रनि-व्यापार_वि)(प्रकृ-ते_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ते_प्रनि-वर्तमानकाल_वि)(प्रकृ-ते_प्रनि-एकवचन_वि)",
      sb_sentence:
        "(वर्तमान_प्रनि-(((प्रकृ-वैयाकरण_प्रनि-निर्धारण_वि)_प्रनि-(प्रकृ-श्रेष्ठ_प्रनि_विशेषण_वि)_वि)_प्रनि-(((प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-वर्तन_वि)_वि)_वि)",
      traditional_view:
        "वर्तमानकालिकः वैयाकरणनिर्धारणविशिष्ट-श्रेष्ठविशेषणविशिष्ट-देवदत्तभिन्न-प्रथमपुरुषैकवचन-कर्तृकः वर्तनानुकूलव्यापारः",
    },
  ],
  [
    "वृद्धः पादाभ्यां खञ्जः वर्तते।",
    {
      sb_words:
        "(प्रकृ-वृद्ध_प्रनि-त्यर्थ-वृद्ध_वि)(प्रकृ-सु_प्रनि-त्यर्थ-वृद्ध_वि)\n(प्रकृ-पाद_प्रनि-त्यर्थ-पाद_वि)(प्रकृ-भ्याम्_प्रनि-अङ्गविकार_वि)\n(प्रकृ-खञ्ज_प्रनि-विशेषण_वि)(प्रकृ-सु_प्रनि-त्यर्थ-खञ्ज_वि)\n(प्रकृ-वृत्_प्रनि-व्यापार_वि)(प्रकृ-ते_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ते_प्रनि-वर्तमानकाल_वि)(प्रकृ-ते_प्रनि-एकवचन_वि)",
      sb_sentence:
        "(वर्तमान_प्रनि-(((प्रकृ-पाद_प्रनि-अङ्गविकार_वि)_प्रनि-((प्रकृ-खञ्ज_प्रनि-त्यर्थ-खञ्ज_वि)_प्रनि-((प्रकृ-वृद्ध_प्रनि-त्यर्थ-वृद्ध_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_वि)_वि)_प्रनि-वर्तन_वि)_वि)",
      traditional_view:
        "वर्तमानकालिकः पादविकारविशिष्ट-खञ्जविशिष्ट-वृद्धभिन्न-प्रथमपुरुषैकवचन-कर्तृकः वर्तनानुकूलव्यापारः",
    },
  ],
  [
    "पित्रा पुत्रः दृश्यते।",
    {
      sb_words:
        "(प्रकृ-पितृ_प्रनि-त्यर्थ-पितृ_वि)(प्रकृ-टा_प्रनि-कर्तृ_वि)\n(प्रकृ-पुत्र_प्रनि-त्यर्थ-पुत्र_वि)(प्रकृ-सु_प्रनि-त्यर्थ-पुत्र_वि)\n(प्रकृ-दृश्_प्रनि-व्यापार_वि)(प्रकृ-ते_प्रनि-कर्म_वि)(प्रकृ-ते_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ते_प्रनि-वर्तमानकाल_वि)(प्रकृ-ते_प्रनि-एकवचन_वि)",
      sb_sentence:
        "(वर्तमान_प्रनि-((प्रकृ-पितृ_प्रनि-कर्तृ_वि)_प्रनि-(((प्रकृ-पुत्र_प्रनि-त्यर्थ-पुत्र_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्म_वि)_वि)_प्रनि-दर्शन_वि)_वि)_वि)",
      traditional_view:
        "वर्तमानकालिकः पितृकर्तृकः पुत्राभिन्न-प्रथमपुरुषैकवचन-कर्मकः दर्शनानुकूलव्यापारः",
    },
  ],
];

const INSTRUCTIONS_TEMPLATE = `Part 1:
Instructions:
You are a Sanskrit grammar expert. We want you to analyze the given sentences for their morphology in terms of POS tags and understand the Karaka and non-karaka mappings. Assuming you have root and suffix knowledge for the Sanskrit dataset, and the finite verb is the head, if missing, please add it as per the context.

1. Sentence and English meanings: Read the Sanskrit Sentence from the user input and give the English translation.
2. Shabdabodha (SB) of the word: Generate the Word Meaning (WM) of each Sanskrit word present in the given sentence for every word in the sentence. Format sb_words with one line per word using tokens like (प्रकृ-..._प्रनि-त्यर्थ-..._वि)(प्रकृ-..._प्रनि-..._वि).
3. Shabdabodha (SB) of the sentence: According to the Karaka and non-karaka information, generate the linking of word meanings as derived from step 2, i.e., Shabdabodha (SB) of the word.

Critical rules for Nominative Cases (प्रथमा विभक्ति — सु/औ/जस्) in Active (कर्तृवाच्य) and Passive (कर्मवाच्य):
- In nominative cases, NEVER label the nominative suffix (सु/औ/जस्) as कर्तृ or कर्म. Keep the stem meaning (प्रकृ-<stem>_प्रनि-त्यर्थ-<stem>_वि) for BOTH the stem and the nominative suffix — for example, for पिता: (प्रकृ-पितृ_प्रनि-त्यर्थ-पितृ_वि)(प्रकृ-सु_प्रनि-त्यर्थ-पितृ_वि), and for पुत्रः in passive: (प्रकृ-पुत्र_प्रनि-त्यर्थ-पुत्र_वि)(प्रकृ-सु_प्रनि-त्यर्थ-पुत्र_वि) (and similarly for neuter nominative in passive like वनम्: (प्रकृ-वन_प्रनि-त्यर्थ-वन_वि)(प्रकृ-सु_प्रनि-त्यर्थ-वन_वि)).
- In Active voice (कर्तृवाच्य), कर्तृ is denoted by the verbal suffix, to which the person and number denoted by the verbal suffix and the nominative suffix meaning are linked in sb_sentence: ((प्रकृ-<stem>_प्रनि-त्यर्थ-<stem>_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि).
- In Passive voice (कर्मवाच्य), कर्तृ takes instrumental (टा/भ्याम्/भिस्, e.g., (प्रकृ-पितृ_प्रनि-त्यर्थ-पितृ_वि)(प्रकृ-टा_प्रनि-कर्तृ_वि)), while कर्म becomes nominative (प्रथमा). Therefore, follow the same nominative rule for कर्म: keep the stem meaning for both root and nominative suffix, include (प्रकृ-ते_प्रनि-कर्म_वि) on the passive verb, and link the nominative suffix meaning with the person and number denoted by the verbal suffix to कर्म: ((प्रकृ-<stem>_प्रनि-त्यर्थ-<stem>_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्म_वि)_वि).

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


Give it as json`;

const JSON_FENCE_RE = /```(?:json)?\s*(\{[\s\S]*?\})\s*```/g;

function extractJson(fullText: string): Record<string, unknown> {
  const matches = Array.from(fullText.matchAll(JSON_FENCE_RE), (m) => m[1]);
  const raw = matches.length > 0 ? matches[matches.length - 1] : fullText.trim();
  try {
    return JSON.parse(raw) as Record<string, unknown>;
  } catch (err) {
    throw new Error(
      `Model did not return valid JSON: ${err instanceof Error ? err.message : String(err)}`
    );
  }
}

function buildContents(sentence: string): Content[] {
  const contents: Content[] = [];
  RAW_EXCHANGES.forEach(([exSentence, exJson], idx) => {
    const userText =
      idx === 0
        ? INSTRUCTIONS_TEMPLATE.replace("{sentence}", exSentence)
        : `Now for this\n${exSentence}`;
    contents.push({ role: "user", parts: [{ text: userText }] });
    contents.push({
      role: "model",
      parts: [{ text: JSON.stringify(exJson, null, 2) }],
    });
  });
  contents.push({ role: "user", parts: [{ text: `Now for this\n${sentence}` }] });
  return contents;
}

export async function generateSbWords(sentence: string): Promise<SbWordsGenerationResult> {
  if (!sentence || !sentence.trim()) {
    throw new Error("sentence is required");
  }

  const vertexApiKey = process.env.GOOGLE_CLOUD_API_KEY;
  const geminiApiKey =
    process.env.GEMINI_API_KEY ||
    process.env.GOOGLE_API_KEY ||
    process.env.API_KEY;
  const apiKey = geminiApiKey || vertexApiKey;
  if (!apiKey) {
    throw new Error(
      "GEMINI_API_KEY is not configured. Please add your Gemini API key in Settings > Secrets."
    );
  }

  const useVertex = Boolean(!geminiApiKey && vertexApiKey && process.env.GEMINI_ENDPOINT_ID);
  const envModel = (process.env.GEMINI_MODEL_ID || "").trim();
  const isGeminiModelName =
    envModel.startsWith("gemini-") &&
    !envModel.startsWith("gemini-1.5-") &&
    !envModel.startsWith("gemini-2.0-") &&
    !/^\d+$/.test(envModel);
  let model = isGeminiModelName ? envModel : DEFAULT_MODEL;
  if (useVertex) {
    const project = process.env.GOOGLE_CLOUD_PROJECT || "shabdabodha-503806";
    const location = process.env.GOOGLE_CLOUD_LOCATION || "us-central1";
    const endpointId = process.env.GEMINI_ENDPOINT_ID!;
    model = `projects/${project}/locations/${location}/endpoints/${endpointId}`;
  }

  const ai = new GoogleGenAI({
    vertexai: useVertex,
    apiKey,
    httpOptions: {
      headers: {
        "User-Agent": "aistudio-build",
      },
    },
  });

  const requestConfig = useVertex
    ? undefined
    : {
        thinkingConfig: { thinkingLevel: ThinkingLevel.LOW },
        responseMimeType: "application/json",
        responseSchema: {
          type: Type.OBJECT,
          properties: {
            sb_words: {
              type: Type.STRING,
              description: "Word-by-word Shabdabodha notation separated by newlines.",
            },
            sb_sentence: {
              type: Type.STRING,
              description: "Sentence-level linked Shabdabodha representation.",
            },
            traditional_view: {
              type: Type.STRING,
              description: "Traditional one-line Sanskrit Shabdabodha summary.",
            },
          },
          required: ["sb_words", "sb_sentence", "traditional_view"],
        },
      };

  const contents = buildContents(sentence.trim());
  let response;
  const maxAttempts = 3;
  for (let attempt = 1; attempt <= maxAttempts; attempt++) {
    try {
      response = await ai.models.generateContent({
        model,
        contents,
        config: requestConfig,
      });
      break;
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      const isTransient =
        msg.includes('"code":503') ||
        msg.includes("UNAVAILABLE") ||
        msg.includes('"code":429') ||
        msg.includes("RESOURCE_EXHAUSTED");
      if (!isTransient || attempt === maxAttempts) {
        throw err;
      }
      await new Promise((r) => setTimeout(r, 800 * attempt));
    }
  }

  if (!response) {
    throw new Error("Model did not return a response.");
  }

  const text = response.text;
  if (!text) {
    throw new Error("Model returned an empty response.");
  }

  const data = extractJson(text);
  if (typeof data.sb_words !== "string" || !data.sb_words.trim()) {
    throw new Error("Model response is missing 'sb_words'.");
  }

  return {
    sb_words: data.sb_words,
    sb_sentence: typeof data.sb_sentence === "string" ? data.sb_sentence : undefined,
    traditional_view: typeof data.traditional_view === "string" ? data.traditional_view : undefined,
    model_name: model,
  };
}
