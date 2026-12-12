import { GoogleGenAI, ThinkingLevel, Type, type Content } from "@google/genai";
import type { SchoolId } from "./db.js";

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
        "वर्तमानकालिकः बालकगौणकर्मकः धर्ममुख्यकर्मकः गुरु-अभिन्न-प्रथमपुरुषैकवचन-कर्तृकः वचनानुकूलव्यापारः",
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
        "वर्तमानकालिकः गोकुल-अपादानकः कृष्णाभिन्न-प्रथमपुरुषैकवचन-कर्तृकः आगमनानुकूलव्यापारः",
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
        "वर्तमानकालिकः वैयाकरणनिर्धारणविशिष्ट-श्रेष्ठविशेषणविशिष्ट-देवदत्ताभिन्न-प्रथमपुरुषैकवचन-कर्तृकः वर्तनानुकूलव्यापारः",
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
        "वर्तमानकालिकः पादविकारविशिष्ट-खञ्जविशिष्ट-वृद्धाभिन्न-प्रथमपुरुषैकवचन-कर्तृकः वर्तनानुकूलव्यापारः",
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

const NYAYA_RAW_EXCHANGES: Array<[string, { sb_words: string; sb_sentence: string; traditional_view: string }]> = [
  [
    "रामः वनम् गच्छति।",
    {
      sb_words:
        "(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-वन_प्रनि-त्यर्थ-वन_वि)(प्रकृ-अम्_प्रनि-कर्मत्व_वि)\n(प्रकृ-गम्_प्रनि-गमन_वि)(प्रकृ-ति_प्रनि-वर्तमानत्व_वि)(प्रकृ-ति_प्रनि-कृति_वि)",
      sb_sentence:
        "((वर्तमानत्व_प्रनि-(((प्रकृ-वन_प्रनि-कर्मत्व_वि)_प्रनि-गमन_वि)_प्रनि-कृति_वि)_वि)_प्रनि-((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)_वि)_वि)",
      traditional_view:
        "वननिष्ठकर्मतानिरूपक-गमनानुकूल-वर्तमानकालीन-कृतिमान् एकत्वविशिष्टः रामः",
    },
  ],
  [
    "देवदत्तेन ग्रामः गम्यते।",
    {
      sb_words:
        "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-टा_प्रनि-कृति_वि)\n(प्रकृ-ग्राम_प्रनि-त्यर्थ-ग्राम_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-गम्_प्रनि-गमन_वि)(प्रकृ-ते_प्रनि-फल_वि)(प्रकृ-ते_प्रनि-वर्तमानत्व_वि)",
      sb_sentence:
        "(((वर्तमानत्व_प्रनि-((प्रकृ-देवदत्त_प्रनि-कृति_वि)_प्रनि-गमन_वि)_वि)_प्रनि-फल_वि)_प्रनि-((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-ग्राम_प्रनि-त्यर्थ-ग्राम_वि)_वि)_वि)",
      traditional_view:
        "देवदत्तवृत्तिकृतिजन्य-वर्तमानकालीन-गमनजन्य-फलशाली एकत्वविशिष्टः ग्रामः",
    },
  ],
  [
    "रथः गच्छति।",
    {
      sb_words:
        "(प्रकृ-रथ_प्रनि-त्यर्थ-रथ_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-गम्_प्रनि-गमन_वि)(प्रकृ-ति_प्रनि-वर्तमानत्व_वि)(प्रकृ-ति_प्रनि-व्यापार_वि)",
      sb_sentence:
        "((वर्तमानत्व_प्रनि-((प्रकृ-गम्_प्रनि-गमन_वि)_प्रनि-व्यापार_वि)_वि)_प्रनि-((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-रथ_प्रनि-त्यर्थ-रथ_वि)_वि)_वि)",
      traditional_view:
        "गमनानुकूल-वर्तमानकालीन-व्यापारवान् एकत्वविशिष्टः रथः",
    },
  ],
  [
    "कृष्णः गोकुलात् आगच्छति।",
    {
      sb_words:
        "(प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-गोकुल_प्रनि-त्यर्थ-गोकुल_वि)(प्रकृ-ङसि_प्रनि-अवधित्व_वि)\n(प्रकृ-आगम्_प्रनि-आगमन_वि)(प्रकृ-ति_प्रनि-वर्तमानत्व_वि)(प्रकृ-ति_प्रनि-कृति_वि)",
      sb_sentence:
        "((वर्तमानत्व_प्रनि-(((प्रकृ-गोकुल_प्रनि-अवधित्व_वि)_प्रनि-आगमन_वि)_प्रनि-कृति_वि)_वि)_प्रनि-((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)_वि)_वि)",
      traditional_view:
        "गोकुलनिष्ठावधित्वनिरूपित-आगमनानुकूल-वर्तमानकालीन-कृतिमान् एकत्वविशिष्टः कृष्णः",
    },
  ],
  [
    "गन्धवती पृथिवी।",
    {
      sb_words:
        "(प्रकृ-गन्ध_प्रनि-त्यर्थ-गन्ध_वि)(प्रकृ-मतुप्_प्रनि-अधिकरणतावान्_वि)\n(प्रकृ-पृथिवी_प्रनि-त्यर्थ-पृथिवी_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)",
      sb_sentence:
        "((प्रकृ-गन्ध_प्रनि-अधिकरणतावान्_वि)_प्रनि-((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-पृथिवी_प्रनि-त्यर्थ-पृथिवी_वि)_वि)_वि)",
      traditional_view:
        "गन्धनिष्ठाधेयतानिरूपिताधिकरणतावान्-अभिन्ना एकत्वविशिष्टा पृथिवी",
    },
  ],
  [
    "देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते।",
    {
      sb_words:
        "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-वैयाकरण_प्रनि-त्यर्थ-वैयाकरण_वि)(प्रकृ-सुप्_प्रनि-निर्धारण_वि)\n(प्रकृ-श्रेष्ठ_प्रनि-विशेषण_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-वृत्_प्रनि-वर्तन_वि)(प्रकृ-ते_प्रनि-वर्तमानत्व_वि)(प्रकृ-ते_प्रनि-कृति_वि)",
      sb_sentence:
        "((((प्रकृ-वैयाकरण_प्रनि-निर्धारण_वि)_प्रनि-((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-श्रेष्ठ_प्रनि-विशेषण_वि)_वि)_वि)_प्रनि-(वर्तमानत्व_प्रनि-(वर्तन_प्रनि-कृति_वि)_वि)_वि)_प्रनि-((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)_वि)_वि)",
      traditional_view:
        "वैयाकरणनिर्धारणविशिष्ट-श्रेष्ठ्याभिन्न-वर्तनानुकूल-वर्तमानकालीन-कृतिमान् एकत्वविशिष्टः देवदत्तः",
    },
  ],
];

const MIMAMSA_RAW_EXCHANGES: Array<[string, { sb_words: string; sb_sentence: string; traditional_view: string }]> = [
  [
    "देवदत्तः तण्डुलं पचति।",
    {
      sb_words:
        "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-तण्डुल_प्रनि-त्यर्थ-तण्डुल_वि)(प्रकृ-अम्_प्रनि-कर्मत्व_वि)\n(प्रकृ-पच्_प्रनि-पाक_वि)(प्रकृ-ति_प्रनि-वर्तमानत्व_वि)(प्रकृ-ति_प्रनि-भावना_वि)",
      sb_sentence:
        "(वर्तमानत्व_प्रनि-(((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)_वि)_प्रनि-(((प्रकृ-तण्डुल_प्रनि-कर्मत्व_वि)_प्रनि-पाक_वि)_प्रनि-भावना_वि)_वि)_वि)",
      traditional_view:
        "देवदत्तसमवेता तण्डुलकर्मक-पाकानुकूला वर्तमानकालिनी भावना",
    },
  ],
  [
    "चैत्रेण तण्डुलः पच्यते।",
    {
      sb_words:
        "(प्रकृ-चैत्र_प्रनि-त्यर्थ-चैत्र_वि)(प्रकृ-टा_प्रनि-कर्तृत्व_वि)\n(प्रकृ-तण्डुल_प्रनि-त्यर्थ-तण्डुल_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-पच्_प्रनि-पाक_वि)(प्रकृ-ते_प्रनि-कर्मत्व_वि)(प्रकृ-ते_प्रनि-फल_वि)(प्रकृ-ते_प्रनि-वर्तमानत्व_वि)(प्रकृ-ते_प्रनि-भावना_वि)",
      sb_sentence:
        "(वर्तमानत्व_प्रनि-(((((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-तण्डुल_प्रनि-त्यर्थ-तण्डुल_वि)_वि)_प्रनि-कर्मत्व_वि)_प्रनि-फल_वि)_प्रनि-(((प्रकृ-चैत्र_प्रनि-कर्तृत्व_वि)_प्रनि-पाक_वि)_प्रनि-भावना_वि)_वि)_वि)",
      traditional_view:
        "चैत्रकर्तृक-पाकानुकूला तण्डुलकर्मत्वसमानाधिकरण-फलप्रयोजिका वर्तमानकालिनी भावना",
    },
  ],
  [
    "स्वर्गकामः यजेत।",
    {
      sb_words:
        "(प्रकृ-स्वर्गकाम_प्रनि-त्यर्थ-स्वर्गकाम_वि)(प्रकृ-सु_प्रनि-साध्यत्व_वि)\n(प्रकृ-यज्_प्रनि-याग_वि)(प्रकृ-लिङ्_प्रनि-शाब्दीभावना_वि)(प्रकृ-लिङ्_प्रनि-आर्थीभावना_वि)",
      sb_sentence:
        "(शाब्दीभावना_प्रनि-((प्रकृ-स्वर्गकाम_प्रनि-साध्यत्व_वि)_प्रनि-((प्रकृ-यज्_प्रनि-याग_वि)_प्रनि-आर्थीभावना_वि)_वि)_वि)",
      traditional_view:
        "प्रवर्तनाविषयीभूता यागकरणा स्वर्गसाध्यिका आर्थीभावना",
    },
  ],
  [
    "रामः वनम् गच्छति।",
    {
      sb_words:
        "(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-वन_प्रनि-त्यर्थ-वन_वि)(प्रकृ-अम्_प्रनि-कर्मत्व_वि)\n(प्रकृ-गम्_प्रनि-गमन_वि)(प्रकृ-ति_प्रनि-वर्तमानत्व_वि)(प्रकृ-ति_प्रनि-भावना_वि)",
      sb_sentence:
        "(वर्तमानत्व_प्रनि-(((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)_वि)_प्रनि-(((प्रकृ-वन_प्रनि-कर्मत्व_वि)_प्रनि-गमन_वि)_प्रनि-भावना_वि)_वि)_वि)",
      traditional_view:
        "रामनिष्ठकर्तृत्वसमानाधिकरणा वनकर्मक-गमनानुकूला वर्तमानकालिनी भावना",
    },
  ],
  [
    "कृष्णः गोकुलात् आगच्छति।",
    {
      sb_words:
        "(प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-गोकुल_प्रनि-त्यर्थ-गोकुल_वि)(प्रकृ-ङसि_प्रनि-अपादानत्व_वि)\n(प्रकृ-आगम्_प्रनि-आगमन_वि)(प्रकृ-ति_प्रनि-वर्तमानत्व_वि)(प्रकृ-ति_प्रनि-भावना_वि)",
      sb_sentence:
        "(वर्तमानत्व_प्रनि-(((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)_वि)_प्रनि-(((प्रकृ-गोकुल_प्रनि-अपादानत्व_वि)_प्रनि-आगमन_वि)_प्रनि-भावना_वि)_वि)_वि)",
      traditional_view:
        "कृष्णनिष्ठकर्तृत्वसमानाधिकरणा गोकुलापादानक-आगमनानुकूला वर्तमानकालिनी भावना",
    },
  ],
];

const DESIKA_RAW_EXCHANGES: Array<[string, { sb_words: string; sb_sentence: string; traditional_view: string }]> = [
  [
    "देवदत्तः तण्डुलं पचति।",
    {
      sb_words:
        "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-तण्डुल_प्रनि-त्यर्थ-तण्डुल_वि)(प्रकृ-अम्_प्रनि-कर्मत्व_वि)\n(प्रकृ-पच्_प्रनि-पाक_वि)(प्रकृ-ति_प्रनि-वर्तमानत्व_वि)(प्रकृ-ति_प्रनि-कर्तृ_वि)",
      sb_sentence:
        "(वर्तमानत्व_प्रनि-(((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)_वि)_प्रनि-(((प्रकृ-तण्डुल_प्रनि-कर्मत्व_वि)_प्रनि-पाक_वि)_प्रनि-(प्रकृ-ति_प्रनि-कर्तृ_वि)_वि)_वि)_वि)",
      traditional_view:
        "देवदत्ताभिन्नः तण्डुलकर्मकपाककर्ता",
    },
  ],
  [
    "देवदत्तेन पच्यते तण्डुलः।",
    {
      sb_words:
        "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-टा_प्रनि-कर्तृत्व_वि)\n(प्रकृ-पच्_प्रनि-पाक_वि)(प्रकृ-ते_प्रनि-वर्तमानत्व_वि)(प्रकृ-ते_प्रनि-कर्म_वि)\n(प्रकृ-तण्डुल_प्रनि-त्यर्थ-तण्डुल_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)",
      sb_sentence:
        "(वर्तमानत्व_प्रनि-(((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-तण्डुल_प्रनि-त्यर्थ-तण्डुल_वि)_वि)_प्रनि-(((प्रकृ-देवदत्त_प्रनि-कर्तृत्व_वि)_प्रनि-पाक_वि)_प्रनि-(प्रकृ-ते_प्रनि-कर्म_वि)_वि)_वि)_वि)",
      traditional_view:
        "तण्डुलाभिन्नं देवदत्तकर्तृकपाककर्म",
    },
  ],
  [
    "पश्य मृगो धावति।",
    {
      sb_words:
        "(प्रकृ-दृश्_प्रनि-दर्शन_वि)(प्रकृ-हि_प्रनि-आज्ञार्थ_वि)(प्रकृ-हि_प्रनि-कर्तृ_वि)\n(प्रकृ-मृग_प्रनि-त्यर्थ-मृग_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-धाव्_प्रनि-धावन_वि)(प्रकृ-ति_प्रनि-वर्तमानत्व_वि)(प्रकृ-ति_प्रनि-कर्तृ_वि)",
      sb_sentence:
        "(आज्ञार्थ_प्रनि-(((((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-मृग_प्रनि-त्यर्थ-मृग_वि)_वि)_प्रनि-((प्रकृ-धाव्_प्रनि-धावन_वि)_प्रनि-(प्रकृ-ति_प्रनि-कर्तृ_वि)_वि)_वि)_प्रनि-दर्शन_वि)_प्रनि-(प्रकृ-हि_प्रनि-कर्तृ_वि)_वि)_वि)",
      traditional_view:
        "त्वदभिन्नः मृगाभिन्नधावनकर्तृकर्मकदर्शनकर्ता",
    },
  ],
  [
    "आनय गौर्धावति।",
    {
      sb_words:
        "(प्रकृ-आनी_प्रनि-आनयन_वि)(प्रकृ-हि_प्रनि-आज्ञार्थ_वि)(प्रकृ-हि_प्रनि-कर्तृ_वि)\n(प्रकृ-गो_प्रनि-त्यर्थ-गो_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-धाव्_प्रनि-धावन_वि)(प्रकृ-ति_प्रनि-वर्तमानत्व_वि)(प्रकृ-ति_प्रनि-कर्तृ_वि)",
      sb_sentence:
        "(आज्ञार्थ_प्रनि-(((((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-गो_प्रनि-त्यर्थ-गो_वि)_वि)_प्रनि-((प्रकृ-धाव्_प्रनि-धावन_वि)_प्रनि-(प्रकृ-ति_प्रनि-कर्तृ_वि)_वि)_वि)_प्रनि-आनयन_वि)_प्रनि-(प्रकृ-हि_प्रनि-कर्तृ_वि)_वि)_वि)",
      traditional_view:
        "गवाभिन्न-धावनकर्तृकर्मकानयनकर्ता",
    },
  ],
  [
    "रामः वनम् गच्छति।",
    {
      sb_words:
        "(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-वन_प्रनि-त्यर्थ-वन_वि)(प्रकृ-अम्_प्रनि-कर्मत्व_वि)\n(प्रकृ-गम्_प्रनि-गमन_वि)(प्रकृ-ति_प्रनि-वर्तमानत्व_वि)(प्रकृ-ति_प्रनि-कर्तृ_वि)",
      sb_sentence:
        "(वर्तमानत्व_प्रनि-(((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)_वि)_प्रनि-(((प्रकृ-वन_प्रनि-कर्मत्व_वि)_प्रनि-गमन_वि)_प्रनि-(प्रकृ-ति_प्रनि-कर्तृ_वि)_वि)_वि)_वि)",
      traditional_view:
        "रामाभिन्नः वनकर्मकगमनकर्ता",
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
Hint: The meaning linked to the main head will be represented as one segment. The sublinks will be indicated by "-" to their respective heads. The main head is decided by counting the maximum number of "_वि)" tags. So who has the most number of "_वि)" is the main head for that sentence. Always express non-difference (अभेद) of the nominative agent/object using अभिन्न (e.g., रामाभिन्न, कृष्णाभिन्न, देवदत्ताभिन्न, गुरु-अभिन्न, पुत्राभिन्न) — never write bare भिन्न ("different").


{sentence}


Give it as json`;

const NYAYA_INSTRUCTIONS_TEMPLATE = `You are a Nyāya-Vaiśeṣika Śābdabodha expert trained in Tarkāmṛtam (अथ शाब्दबोधप्रक्रिया) and Tarkasaṅgraha Śābdabodha.
We want you to analyze the given Sanskrit sentence according to the **Nyāya school** (प्रथमान्त-मुख्यविशेष्यतावादः) using the exact bracketing notation required by our graph engine.

Core Nyāya Śābdabodha Rules (from Tarkāmṛtam & Tarkasaṅgraha):
1. **प्रथमान्त-मुख्यविशेष्यता (Nominative Noun is ALWAYS the Principal Head / मुख्यविशेष्य)**:
   - Unlike Vyākaraṇa (where the verb's व्यापार is head), in Nyāya the nominative substantive (प्रथमान्तपदार्थ) is the outermost head (मुख्यविशेष्य) at the rightmost end of sb_sentence.
   - In sb_words, format one line per word using tokens (प्रकृ-..._प्रनि-..._वि).
   - For the nominative noun: stem has (प्रकृ-<stem>_प्रनि-त्यर्थ-<stem>_वि) and nominative suffix (सु/औ/जस्) denotes number (एकत्व, द्वित्व, बहुत्व), e.g., (प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)(प्रकृ-सु_प्रनि-एकत्व_वि).
2. **Case Suffix Meanings (विभक्त्यर्थः — स्वत्व/कर्मत्व/करणत्व/अवधित्व/उद्देश्यत्व/आधारत्व/निरूपितत्व)**:
   - द्वितीया (अम्/शस्): कर्मत्व (द्वितीयाया अर्थः कर्मत्वम्).
   - तृतीया (टा/भ्याम्/भिस्): करणत्व (or कृति in passive voice: तृतीयार्थश्च कृतिः).
   - चतुर्थी (ङे): उद्देश्यत्व / सम्प्रदानत्व.
   - पञ्चमी (ङसि): अवधित्व.
   - षष्ठी (ङस्/ओस्/आम्): स्वत्व / निरूपितत्व / सम्बन्ध.
   - सप्तमी (ङि/सुप्): आधारत्व / अधिकरणत्व (or निर्धारण).
3. **Verbal Root & Ākhyāta Meanings (धात्वर्थ & आख्यातार्थ)**:
   - Verbal root (धातु) denotes its action/result meaning (धात्वर्थ), e.g., (प्रकृ-गम्_प्रनि-गमन_वि), (प्रकृ-पच्_प्रनि-पाक_वि), (प्रकृ-दृश्_प्रनि-दर्शन_वि).
   - Active finite verb suffix (ति/ते in कर्तृवाच्य): denotes **कृति** (effort/volition) for animate agents, e.g., (प्रकृ-ति_प्रनि-कृति_वि), OR **व्यापार** for inanimate subjects like रथः गच्छति, e.g., (प्रकृ-ति_प्रनि-व्यापार_वि), plus tense meaning: लट् -> वर्तमानत्व, लङ्/लिट्/लुङ् -> भूतत्व / अतीतत्व, लृट् -> भविष्यत्व, विधिलिङ् -> इष्टसाधनत्व, लोट् -> वक्त्रिच्छाविषयत्व.
   - Passive finite verb suffix (ते/यते in कर्मवाच्य, e.g., देवदत्तेन ग्रामः गम्यते): instrumental (टा) denotes **कृति**, verbal root denotes **गमन**, and आत्मनेपद ते denotes **फल** (फलं कर्मात्मनेपदार्थः) + tense (**वर्तमानत्व**). Thus देवदत्त -> कृति -> गमन -> फल -> ग्राम (मुख्यविशेष्य).
4. **Bracketing Style for sb_sentence**:
   - Strictly follow (Modifier_प्रनि-Head_वि) nesting so that ALL modifiers/kārakas/tense/कृति/फल flow into the **nominative noun** as the outermost right head.
   - Example: ((वर्तमानत्व_प्रनि-(((प्रकृ-वन_प्रनि-कर्मत्व_वि)_प्रनि-गमन_वि)_प्रनि-कृति_वि)_वि)_प्रनि-((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)_वि)_वि)
5. **Traditional View (Nyāya Śābdabodha Paraphrase)**:
   - Produce a classical one-line Nyāya Śābdabodha ending with the nominative head (e.g. "...कृतिमान् एकत्वविशिष्टः रामः", "...फलशाली ग्रामः", or "...अधिकरणतावान्-अभिन्ना पृथिवी").

Analyze this sentence:
{sentence}

Give it as json`;

const MIMAMSA_INSTRUCTIONS_TEMPLATE = `You are a Pūrva-Mīmāṃsā (Bhāṭṭatantrarahasya & Śābdabodhamīmāṃsā) Śābdabodha expert.
We want you to analyze the given Sanskrit sentence according to the **Mīmāṃsā school** (भावनामुख्यविशेष्यकत्वम् — Bhāṭṭa tradition) using the exact bracketing notation required by our graph engine.

Core Mīmāṃsā Śābdabodha Rules (from Bhāṭṭatantrarahasya, Bhāṭṭacintāmaṇi, and Śābdabodhamīmāṃsā):
1. **भावना-मुख्यविशेष्यता (Bhāvanā denoted by the Verbal Suffix is ALWAYS the Principal Head / मुख्यविशेष्य)**:
   - Unlike Vyākaraṇa (where the root's व्यापार is head) and Nyāya (where the nominative प्रथमान्त is head), in Mīmāṃsā **भावना** (or **आर्थीभावना** / **कृतिरूपा भावना**), denoted by the **verbal suffix (ति/ते/लिङ्)**, is the outermost head (मुख्यविशेष्य) at the rightmost end of sb_sentence.
   - The verbal root (धातु, e.g., पच्, गम्, यज्) denotes its root meaning (धात्वर्थ, e.g., पाक, गमन, याग), which is subordinate (गुण/करण/भाव्यपरिच्छेदक) to भावना, e.g., (प्रकृ-पच्_प्रनि-पाक_वि)(प्रकृ-ति_प्रनि-वर्तमानत्व_वि)(प्रकृ-ति_प्रनि-भावना_वि).
2. **Active & Passive Voices**:
   - **Active (कर्तृवाच्य, e.g., देवदत्तः तण्डुलं पचति)**: nominative (सु) keeps stem meaning + एकत्व; द्वितीय (अम्) denotes कर्मत्व -> धात्वर्थ (पाक) -> भावना; nominative agrees by सामानाधिकरण्य/आधेयता into भावना.
   - **Passive (कर्मवाच्य, e.g., चैत्रेण तण्डुलः पच्यते)**: तृतीया (टा) denotes **कर्तृत्व** -> धात्वर्थ (पाक) -> भावना; passive आत्मनेपद ते denotes **कर्मत्व** + **फल** + **भावना** (+ वर्तमानत्व); nominative (तण्डुलः) links into कर्मत्व -> फल -> भावना.
3. **Vedic Injunction / Optative (लिङ् — स्वर्गकामः यजेत)**:
   - According to the New School of Bhāṭṭa Mīmāṃsakas, लिङ् denotes both **शाब्दीभावना** (प्रवर्तना/प्रेरणा) and **आर्थीभावना**, where शाब्दीभावना qualifies आर्थीभावना (प्रकारतया) and आर्थीभावना (मुख्यविशेष्य) takes three aspects: किम् (साध्यत्व/फल, e.g., स्वर्ग), केन (करण, e.g., याग), कथम् (इतिकर्तव्यता).
4. **Bracketing Style**:
   - Format sb_words one line per word using (प्रकृ-..._प्रनि-..._वि).
   - Nest sb_sentence strictly using (Modifier_प्रनि-Head_वि) with भावना or आर्थीभावना as the outermost right head.
5. **Traditional View (Mīmāṃsā Śābdabodha Paraphrase)**:
   - Produce a classical one-line Mīmāṃsā Śābdabodha ending in भावना / आर्थीभावना (e.g. देवदत्तसमवेता तण्डुलकर्मक-पाकानुकूला वर्तमानकालिनी भावना).

Analyze this sentence:
{sentence}

Give it as json`;

const DESIKA_INSTRUCTIONS_TEMPLATE = `You are a Sanskrit Śābdabodha expert following **Śrīmad Vedānta Deśika's Opinion** (न्यायपरिशुद्धि, p. 271 — आख्यातार्थ-कर्तृकर्म-मुख्यविशेष्यकः बोधः).
We want you to analyze the given Sanskrit sentence according to Vedānta Deśika's theory using the exact bracketing notation required by our graph engine.

Core Vedānta Deśika Rules (from Nyāyapariśuddhi & Śābdabodhamīmāṃsā):
1. **आख्यातार्थ-कर्तृकर्म-मुख्यविशेष्यता (Verbal Suffix's कर्तृ or कर्म is ALWAYS the Principal Head / मुख्यविशेष्य)**:
   - Unlike Vyākaraṇa (root's व्यापार head), Nyāya (nominative प्रथमान्त head), and Bhāṭṭa Mīmāṃsā (भावना head), per Pāṇini 3.4.69 (लः कर्मणि च भावे चाकर्मकेभ्यः) and प्रत्ययार्थः प्रधानम्, the verbal suffix (ति/ते/लोट्/लिङ्) directly denotes **कर्तृ** (in active voice) or **कर्म** (in passive voice), and THAT **कर्तृ** or **कर्म** is the outermost head (मुख्यविशेष्य) at the rightmost end of sb_sentence.
2. **Case Meanings & Verbal Root Meaning (धात्वर्थ)**:
   - Oblique case-inflected nouns (द्वितीया/तृतीया आदि) link through their case meaning (कर्मत्व, कर्तृत्व, करणत्व, अपादानत्व) into **धात्वर्थ** (e.g., पाक, गमन, धावन, दर्शन, आनयन).
   - **धात्वर्थ** qualifies the verbal suffix's **कर्तृ** or **कर्म** (धात्वर्थस्य तिङर्थेऽन्वयः).
   - The nominative substantive (प्रथमान्त, e.g., देवदत्तः in active, तण्डुलः in passive) connects by **अभेद** (non-difference) directly into that **कर्तृ** or **कर्म** (प्रथमान्तार्थस्यापि तत्रैवाभेदेनान्वयः).
3. **Multi-Verb / Embedded Clauses (पश्य मृगो धावति, आनय गौर्धावति)**:
   - The subordinate verb's आख्यातार्थ (कर्तृ) becomes कर्म of the matrix verb's धात्वर्थ (दर्शन, आनयन), while the matrix verb's कर्तृ is the outermost मुख्यविशेष्य.
4. **Bracketing Style**:
   - Format sb_words one line per word using (प्रकृ-..._प्रनि-..._वि).
   - Nest sb_sentence strictly using (Modifier_प्रनि-Head_वि) with (प्रकृ-<affix>_प्रनि-कर्तृ_वि) or (प्रकृ-<affix>_प्रनि-कर्म_वि) of the main verb as the outermost right head.
5. **Traditional View (Vedānta Deśika Śābdabodha Paraphrase)**:
   - Produce a classical one-line Śābdabodha ending in कर्ता (active) or कर्म (passive), e.g., देवदत्ताभिन्नः तण्डुलकर्मकपाककर्ता or तण्डुलाभिन्नं देवदत्तकर्तृकपाककर्म.

Analyze this sentence:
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

function buildContents(sentence: string, school: SchoolId): Content[] {
  const exchanges =
    school === "nyaya"
      ? NYAYA_RAW_EXCHANGES
      : school === "mimamsa"
        ? MIMAMSA_RAW_EXCHANGES
        : school === "desika"
          ? DESIKA_RAW_EXCHANGES
          : RAW_EXCHANGES;
  const template =
    school === "nyaya"
      ? NYAYA_INSTRUCTIONS_TEMPLATE
      : school === "mimamsa"
        ? MIMAMSA_INSTRUCTIONS_TEMPLATE
        : school === "desika"
          ? DESIKA_INSTRUCTIONS_TEMPLATE
          : INSTRUCTIONS_TEMPLATE;
  const contents: Content[] = [];
  exchanges.forEach(([exSentence, exJson], idx) => {
    const userText =
      idx === 0
        ? template.replace("{sentence}", exSentence)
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

function createGeminiClient() {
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

  return { ai, model, useVertex };
}

export async function generateSbWords(
  sentence: string,
  school: SchoolId = "vyakarana"
): Promise<SbWordsGenerationResult> {
  if (!sentence || !sentence.trim()) {
    throw new Error("sentence is required");
  }

  const { ai, model, useVertex } = createGeminiClient();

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

  const contents = buildContents(sentence.trim(), school);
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

export interface ChatTurn {
  role: "user" | "model";
  text: string;
}

export interface WorkbenchContext {
  school?: SchoolId;
  sentenceId?: number | null;
  sentence?: string;
  sb_words?: string;
  sb_sentence?: string;
  model_raw_sb_words?: string;
  traditional_view?: string;
  selectedElement?: {
    kind: "node" | "edge";
    id: string;
    tier?: string;
    label?: string;
    prakriti?: string;
    role?: string;
    relation?: string;
    constituent?: string;
    sourceLabel?: string;
    targetLabel?: string;
  } | null;
  graphSummary?: {
    nodeCount: number;
    edgeCount: number;
    nodes: Array<{ id: string; tier?: string; label?: string; prakriti?: string; role?: string }>;
    edges: Array<{ id: string; source: string; target: string; relation?: string; constituent?: string }>;
  } | null;
}

export interface ChatResult {
  reply: string;
  model_name: string;
}

const CHAT_SYSTEM_INSTRUCTION_VYAKARANA = `You are an expert Sanskrit Śābdabodha (Pāṇinian Vyākaraṇa school) curation assistant inside the Sanskrit Shabdabodha Expert Curation Workbench.

You receive the live state of the user's workbench on every turn—including the current sentence in the editor (whether typed, generated, or loaded), sb_words, sb_sentence bracketing, original model output if present, currently selected node or arrow, and graph nodes/edges—and remember the entire conversation across turns.

Workbench conventions and Pāṇinian rules you must follow:
1. 3-Tier Graph Structure:
   - Step 1 (pada): Surface Sanskrit words (annotated with कर्तृवाच्य Active or कर्मवाच्य Passive for finite verbs).
   - Step 2 (padartha): Denoted meanings, connected from pada via gray constituent ("segment") arrows labeled with the root or suffix (e.g., गम्, पठ्, ति, सु, अम्, टा, ते, पितृ).
   - For the finite verb head, do NOT refer to its meaning as just a bare root like पठ्; give the full Śābdabodha verbal meaning such as पठनानुकूलव्यापार (or पठन as the bhāva noun in sb_sentence, गमनानुकूलव्यापार, दर्शनानुकूलव्यापार, etc.), and mark the finite verb meaning node as मुख्यविशेष्य (the principal qualificand of the sentence), while the constituent arrow from the verb word shows the root (पठ्, गम्, दृश्).
   - Step 3 (vakyartha): वाक्यार्थ (the integrated Traditional View paraphrase) receives the finite verb via वाक्यार्थबोध (NOT marking वाक्यार्थ as मुख्यविशेष्य) and प्रकारतानिरूपितविशेष्यता- links connect modifiers/kārakas into the finite verb head.
2. Nominative Case Rule (प्रथमा विभक्ति — सु/औ/जस्) in BOTH Active and Passive:
   - Never label a nominative suffix as कर्तृ or कर्म. Keep the stem meaning for both root and suffix: e.g., (प्रकृ-पितृ_प्रनि-त्यर्थ-पितृ_वि)(प्रकृ-सु_प्रनि-त्यर्थ-पितृ_वि), or for passive कर्म (e.g., पुत्रः): (प्रकृ-पुत्र_प्रनि-त्यर्थ-पुत्र_वि)(प्रकृ-सु_प्रनि-त्यर्थ-पुत्र_वि).
   - In Active voice (कर्तृवाच्य), कर्तृ is denoted by the verbal suffix (ति/ते etc.); person, number, and the nominative suffix meaning link to that कर्तृ node, which links to the verbal root meaning (e.g., पठनानुकूलव्यापार).
   - In Passive voice (कर्मवाच्य), कर्तृ takes instrumental (टा/भ्याम्/भिस्) while कर्म becomes nominative (प्रथमा). Thus the nominative कर्म noun keeps its stem meaning for both root and suffix, कर्म is denoted by the passive verbal suffix (ते/यते), and person, number, and the nominative suffix meaning link to that कर्म node.
3. Multi-step Curation Guidance:
   - Always analyze the current sentence, given/generated sb_words & sb_sentence, and current graph state provided in [Current Workbench Context].
   - When explaining Pāṇinian rules, diagnosing errors, or walking the user through multi-step corrections, reference the exact nodes, arrows, prakriti, roles, or sb_words tokens from the provided workbench context.
   - Give concrete UI steps when helpful: e.g., double-clicking an arrow or node to edit its text directly, editing Prakṛti/Role in the Properties Inspector, using Draw Edge Mode or Relink Edge Mode, or clicking "Sync sb_words from Graph" / "Parse & Save to Database".
   - Be clear, concise, and helpful; include Devanagari examples and brief English/IAST glosses when useful.`;

const CHAT_SYSTEM_INSTRUCTION_NYAYA = `You are an expert Nyāya-Vaiśeṣika Śābdabodha (Tarkāmṛtam & Tarkasaṅgraha tradition) curation assistant inside the Nyāya School page of the Sanskrit Shabdabodha Expert Curation Workbench.

You receive the live state of the user's workbench on every turn—including the current sentence in the editor, sb_words, sb_sentence bracketing, original model output if present, currently selected node or arrow, and graph nodes/edges—and remember the entire conversation across turns.

Nyāya Śābdabodha conventions and Tarkāmṛtam / Tarkasaṅgraha rules you must follow:
1. प्रथमान्त-मुख्यविशेष्यता (Nominative Noun is the Principal Head):
   - In Nyāya Śābdabodha, the **nominative substantive (प्रथमान्त)** is ALWAYS the मुख्यविशेष्य (principal qualificand), NOT the verb's व्यापार as in Vyākaraṇa.
   - The nominative noun node connects to Step 3 वाक्यार्थ via वाक्यार्थबोध, and all verbal and modifier links flow into the nominative head via प्रकारतानिरूपितविशेष्यता- (or संसर्गमर्यादा-/निरूपितत्व-/आश्रयता- when curated).
2. Verbal & Case Meanings (Tarkāmṛtam pp. 35–38):
   - Active (कर्तृवाच्य, animate subject): ति/ते denotes **कृति** (volitional effort) + tense (वर्तमानत्व for लट्, भूतत्व/अतीतत्व for लङ्/लिट्/लुङ्, भविष्यत्व for लृट्, इष्टसाधनत्व for विधिलिङ्, वक्त्रिच्छाविषयत्व for लोट्). Verb root denotes धात्वर्थ (e.g., गमन, पचन). Structure: द्वितीया कर्मत्व -> धात्वर्थ -> कृति -> प्रथमान्त (मुख्यविशेष्य).
   - Active (inanimate subject, e.g. रथः गच्छति): आख्यात denotes **व्यापार** instead of कृति (रथो गच्छतीत्यादौ तु आख्यातार्थो व्यापारः).
   - Passive (कर्मवाच्य, e.g. देवदत्तेन ग्रामः गम्यते): तृतीया (टा) denotes **कृति** (तृतीयार्थश्च कृतिः), धातु denotes गमन, and आत्मनेपद ते denotes **फल** (फलं कर्मात्मनेपदार्थः) + वर्तमानत्व. Flow: देवदत्त -> कृति -> गमन -> फल -> ग्राम (मुख्यविशेष्य).
   - Case meanings: सु/औ/जस् -> एकत्व/द्वित्व/बहुत्व; अम् -> कर्मत्व; टा -> करणत्व (or कृति); ङे -> उद्देश्यत्व/सम्प्रदानत्व; ङसि -> अवधित्व; ङस् -> स्वत्व/निरूपितत्व; ङि/सुप् -> आधारत्व/अधिकरणत्व.
   - Attributives / Possessives (e.g. गन्धवती पृथिवी, पर्वतो वह्निमान्): मतुप्/आदि denotes अधिकरणतावान्/प्रतियोगित्व/आधेयत्व etc. qualifying the nominative मुख्यविशेष्य.
3. Multi-step Curation Guidance:
   - Reference exact nodes, arrows, prakriti, roles, and sb_words/sb_sentence brackets from [Current Workbench Context].
   - Give concrete UI steps (double-clicking to edit labels/roles, Draw Edge Mode, Relink Edge Mode, Sync sb_words from Graph, Parse & Save) when helping the user curate Nyāya graphs.`;

const CHAT_SYSTEM_INSTRUCTION_MIMAMSA = `You are an expert Pūrva-Mīmāṃsā (Bhāṭṭatantrarahasya, Bhāṭṭacintāmaṇi & Śābdabodhamīmāṃsā) curation assistant inside the Mīmāṃsā School page of the Sanskrit Shabdabodha Expert Curation Workbench.

You receive the live state of the user's workbench on every turn—including the current sentence, sb_words, sb_sentence bracketing, original model output, currently selected node or arrow, and graph nodes/edges—and remember the entire conversation across turns.

Mīmāṃsā Śābdabodha conventions you must follow:
1. भावना-मुख्यविशेष्यता (Bhāvanā denoted by Ākhyāta is ALWAYS the Principal Head):
   - In Bhāṭṭa Mīmāṃsā (अतोऽनुभवसिद्धमेव भावनामुख्यविशेष्यकत्वम्), **भावना** (or **आर्थीभावना** / कृतिरूपा भावना) denoted by the verbal suffix (ति/ते/लिङ्) is the मुख्यविशेष्य connected to वाक्यार्थ via वाक्यार्थबोध.
   - Unlike Vyākaraṇa, the verbal root (धातु) denotes the subordinate धात्वर्थ (e.g., पाक, गमन, याग), which qualifies भावना via धात्वर्थपरिच्छेद / करणत्व / अनुकूलत्व.
2. Voice & Optative (लिङ्) Rules:
   - Active (कर्तृवाच्य, e.g., देवदत्तः तण्डुलं पचति): देवदत्त links by सामानाधिकरण्य/आधेयता to भावना; तण्डुल -> कर्मत्व -> पाक -> भावना; वर्तमानत्व -> भावना.
   - Passive (कर्मवाच्य, e.g., चैत्रेण तण्डुलः पच्यते): तृतीया (टा) denotes कर्तृत्व -> पाक -> भावना; आत्मनेपद ते denotes कर्मत्व + फल + भावना (+ वर्तमानत्व); nominative तण्डुलः -> कर्मत्व -> फल -> भावना.
   - Optative / Vedic Vidhi (लिङ्, e.g., स्वर्गकामः यजेत): लिङ् expresses शाब्दीभावना (प्रवर्तना) which qualifies आर्थीभावना (मुख्यविशेष्य); आर्थीभावना takes किम् (साध्यत्व e.g. स्वर्ग), केन (करण e.g. याग), and कथम् (इतिकर्तव्यता).
3. Multi-step Curation Guidance:
   - Reference exact nodes, arrows, prakriti, roles, and sb_words/sb_sentence tokens from [Current Workbench Context].
   - Provide concrete UI steps (double-clicking to edit, Draw Edge Mode, Relink Edge Mode, Sync sb_words from Graph, Parse & Save) when helping the user curate Mīmāṃsā graphs.`;

const CHAT_SYSTEM_INSTRUCTION_DESIKA = `You are an expert Sanskrit Śābdabodha assistant for **Śrīmad Vedānta Deśika's Opinion** (Nyāyapariśuddhi, p. 271 — आख्यातार्थ-कर्तृकर्म-मुख्यविशेष्यकः बोधः) inside the Sanskrit Shabdabodha Expert Curation Workbench.

You receive the live state of the user's workbench on every turn—including the current sentence, sb_words, sb_sentence bracketing, original model output if present, currently selected node or arrow, and graph nodes/edges—and remember the entire conversation across turns.

Vedānta Deśika Śābdabodha conventions you must follow:
1. आख्यातार्थ-कर्तृकर्म-मुख्यविशेष्यता:
   - Per Pāṇini 3.4.69 (लः कर्मणि च भावे चाकर्मकेभ्यः) and प्रत्ययार्थः प्रधानम्, the verbal suffix (ति/ते/हि/लिङ्) denotes **कर्तृ** (active) or **कर्म** (passive) — NOT कृति (Nyāya) and NOT भावना (Mīmāṃsā) — and is the मुख्यविशेष्य connected to वाक्यार्थ via वाक्यार्थबोध.
   - Oblique case meanings (द्वितीया कर्मत्व, तृतीया कर्तृत्व/करणत्व etc.) qualify धात्वर्थ (पाक, धावन, दर्शन), and धात्वर्थ qualifies the verbal suffix's कर्तृ or कर्म.
   - The nominative substantive (प्रथमान्त, e.g., देवदत्तः in active or तण्डुलः in passive) qualifies कर्तृ or कर्म by अभेद (non-difference), e.g. देवदत्ताभिन्नः तण्डुलकर्मकपाककर्ता / तण्डुलाभिन्नं देवदत्तकर्तृकपाककर्म.
2. Embedded Tiṅ Clauses (e.g. पश्य मृगो धावति, आनय गौर्धावति):
   - The subordinate clause's कर्तृ (मृगाभिन्नः धावनकर्ता) serves as कर्म of the matrix verb's धात्वर्थ (दर्शन / आनयन), while the matrix verb's कर्तृ (त्वदभिन्नः ... दर्शनकर्ता) is the single outermost मुख्यविशेष्य.
3. Multi-step Curation Guidance:
   - Reference exact nodes, arrows, prakriti, roles, and sb_words/sb_sentence tokens from [Current Workbench Context].
   - Give concrete UI steps (double-clicking to edit, Draw Edge Mode, Relink Edge Mode, Sync sb_words from Graph, Parse & Save) when helping the user curate Vedānta Deśika graphs.`;

function formatWorkbenchContext(ctx?: WorkbenchContext): string {
  if (!ctx) return "";
  const lines: string[] = ["[Current Workbench Context]"];
  if (ctx.school) {
    const schoolLabel =
      ctx.school === "nyaya"
        ? "Nyāya (प्रथमान्त-मुख्यविशेष्यता)"
        : ctx.school === "mimamsa"
          ? "Mīmāṃsā (भावना-मुख्यविशेष्यता)"
          : ctx.school === "desika"
            ? "Vedānta Deśika (आख्यातार्थ-कर्तृकर्म-मुख्यविशेष्यता)"
            : "Vyākaraṇa (व्यापार-मुख्यविशेष्यता)";
    lines.push(`Active School: ${schoolLabel}`);
  }
  if (ctx.sentenceId) lines.push(`Active Sentence ID: ${ctx.sentenceId}`);
  if (ctx.sentence) lines.push(`Current Sentence: ${ctx.sentence}`);
  if (ctx.sb_words) lines.push(`Current sb_words (in editor):\n${ctx.sb_words}`);
  if (ctx.sb_sentence) lines.push(`Current sb_sentence (in editor): ${ctx.sb_sentence}`);
  if (ctx.traditional_view) lines.push(`Generated traditional_view: ${ctx.traditional_view}`);
  if (ctx.model_raw_sb_words) lines.push(`Original model_raw_sb_words:\n${ctx.model_raw_sb_words}`);

  if (ctx.selectedElement) {
    const sel = ctx.selectedElement;
    if (sel.kind === "node") {
      lines.push(
        `Selected Node: id=${sel.id}, tier=${sel.tier || ""}, label=${sel.label || ""}, prakriti=${sel.prakriti || ""}, role=${sel.role || ""}`
      );
    } else {
      lines.push(
        `Selected Arrow (Edge): id=${sel.id}, ${sel.sourceLabel || ""} -> ${sel.targetLabel || ""}, relation=${sel.relation || ""}, constituent=${sel.constituent || ""}`
      );
    }
  }

  if (ctx.graphSummary) {
    const g = ctx.graphSummary;
    lines.push(`Graph (${g.nodeCount} nodes, ${g.edgeCount} edges):`);
    const nodeLines = g.nodes
      .slice(0, 40)
      .map((n) => `  - [${n.id}] tier=${n.tier || ""} label=${n.label || ""} prakriti=${n.prakriti || ""} role=${n.role || ""}`);
    const edgeLines = g.edges
      .slice(0, 60)
      .map((e) => `  - [${e.id}] ${e.source} -> ${e.target} (rel=${e.relation || ""}${e.constituent ? `, constituent=${e.constituent}` : ""})`);
    lines.push(...nodeLines, ...edgeLines);
  }

  return lines.length > 1 ? lines.join("\n") : "";
}

export async function chatWithWorkbenchAssistant(
  message: string,
  history: ChatTurn[] = [],
  context?: WorkbenchContext
): Promise<ChatResult> {
  if (!message || !message.trim()) {
    throw new Error("message is required");
  }

  const { ai, model, useVertex } = createGeminiClient();
  const sysInstruction =
    context?.school === "nyaya"
      ? CHAT_SYSTEM_INSTRUCTION_NYAYA
      : context?.school === "mimamsa"
        ? CHAT_SYSTEM_INSTRUCTION_MIMAMSA
        : context?.school === "desika"
          ? CHAT_SYSTEM_INSTRUCTION_DESIKA
          : CHAT_SYSTEM_INSTRUCTION_VYAKARANA;

  const chatHistory: Content[] = history
    .filter((t) => t && (t.role === "user" || t.role === "model") && typeof t.text === "string" && t.text.trim())
    .slice(-20)
    .map((t) => ({
      role: t.role,
      parts: [{ text: t.text }],
    }));

  const chat = ai.chats.create({
    model,
    history: chatHistory,
    config: useVertex
      ? { systemInstruction: sysInstruction }
      : {
          systemInstruction: sysInstruction,
          thinkingConfig: { thinkingLevel: ThinkingLevel.LOW },
        },
  });

  const ctxBlock = formatWorkbenchContext(context);
  const fullMessage = ctxBlock ? `${ctxBlock}\n\nUser Question:\n${message.trim()}` : message.trim();

  let response;
  const maxAttempts = 3;
  for (let attempt = 1; attempt <= maxAttempts; attempt++) {
    try {
      response = await chat.sendMessage({ message: fullMessage });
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

  const reply = response?.text?.trim();
  if (!reply) {
    throw new Error("Assistant returned an empty response.");
  }

  return { reply, model_name: model };
}

