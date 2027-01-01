import { useEffect, useRef, useState } from 'react';
import {
  Headphones,
  Languages,
  Mic,
  MicOff,
  Pause,
  Play,
  Send,
  Sparkles,
  Square,
  Volume2,
} from 'lucide-react';

import { Button } from '../../../components/ui/Button';
import { cn } from '../../../utils/cn';
import { getApiErrorMessage } from '../../../utils/errors';
import { askDietAssistant } from '../api/dietaryApi';

const PODCAST_LANGUAGES = [
  { id: 'English', label: 'English', speechCode: 'en-IN' },
  { id: 'Hindi', label: 'Hindi (हिन्दी)', speechCode: 'hi-IN' },
  { id: 'Gujarati', label: 'Gujarati (ગુજરાતી)', speechCode: 'gu-IN' },
  { id: 'Marathi', label: 'Marathi (मराठी)', speechCode: 'mr-IN' },
  { id: 'Tamil', label: 'Tamil (தமிழ்)', speechCode: 'ta-IN' },
  { id: 'Telugu', label: 'Telugu (తెలుగు)', speechCode: 'te-IN' },
  { id: 'Bengali', label: 'Bengali (বাংলা)', speechCode: 'bn-IN' },
  { id: 'Kannada', label: 'Kannada (ಕನ್ನಡ)', speechCode: 'kn-IN' },
];

function buildRecipePodcastScript(meal) {
  if (!meal) return '';
  const ingredientsText = meal.ingredients.join('. ');
  const stepsText = meal.steps.map((s, idx) => `Step ${idx + 1}: ${s}`).join('. ');
  return (
    `Welcome to your CareBuddy cooking podcast for ${meal.title}. ` +
    `This ${meal.meal_slot} dish takes about ${meal.prep_time_mins + meal.cook_time_mins} minutes ` +
    `and has around ${meal.calories_kcal} calories. ` +
    `Why it fits your plan: ${meal.why_recommended}. ` +
    `First, keep these ingredients ready: ${ingredientsText}. ` +
    `Now let's cook step by step. ${stepsText}. ` +
    `Nutritionist tip: ${meal.nutrition_tip || 'Enjoy fresh and warm!'}`
  );
}

function buildPlanPodcastScript(plan) {
  if (!plan) return '';
  const dishes = (plan.meal_items || [])
    .map((m) => `${m.meal_slot}: ${m.title}`)
    .join('. ');
  return (
    `Welcome to your CareBuddy personal diet podcast for ${plan.target_label}. ` +
    `${plan.plan_summary} ` +
    `Your daily calorie target is ${plan.daily_calories_target}. ` +
    `Here are today's meals: ${dishes}. ` +
    `Hydration reminder: ${plan.hydration_tip}`
  );
}

/**
 * Interactive Voice Podcast narrator & Personal Diet AI Q&A bar.
 */
export function DietVoicePodcastBar({
  plan = null,
  recipe = null,
  compact = false,
}) {
  const [selectedLanguage, setSelectedLanguage] = useState('English');
  const [podcastState, setPodcastState] = useState('idle'); // 'idle' | 'playing' | 'paused'
  const [question, setQuestion] = useState('');
  const [interimTranscript, setInterimTranscript] = useState('');
  const [isListening, setIsListening] = useState(false);
  const [isAsking, setIsAsking] = useState(false);
  const [autoSpeakReply, setAutoSpeakReply] = useState(true);
  const [qaHistory, setQaHistory] = useState([]);
  const [voiceError, setVoiceError] = useState('');

  const recognitionRef = useRef(null);

  const speechSupported =
    typeof window !== 'undefined' &&
    Boolean(window.SpeechRecognition || window.webkitSpeechRecognition);
  const ttsSupported =
    typeof window !== 'undefined' &&
    'speechSynthesis' in window &&
    Boolean(window.SpeechSynthesisUtterance);

  const activeLang =
    PODCAST_LANGUAGES.find((l) => l.id === selectedLanguage) || PODCAST_LANGUAGES[0];

  useEffect(() => {
    return () => {
      recognitionRef.current?.stop();
      if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  function speakText(text, { isPodcast = false } = {}) {
    if (!ttsSupported || !text) return;
    const synth = window.speechSynthesis;
    synth.cancel();
    const utterance = new window.SpeechSynthesisUtterance(text);
    utterance.lang = activeLang.speechCode;
    utterance.rate = 0.98;
    utterance.onend = () => {
      if (isPodcast) setPodcastState('idle');
    };
    utterance.onerror = () => {
      if (isPodcast) setPodcastState('idle');
    };
    if (isPodcast) setPodcastState('playing');
    synth.speak(utterance);
  }

  function handlePodcastToggle() {
    if (!ttsSupported) {
      setVoiceError('Audio playback is not supported in this browser.');
      return;
    }
    const synth = window.speechSynthesis;
    if (podcastState === 'playing') {
      synth.pause();
      setPodcastState('paused');
      return;
    }
    if (podcastState === 'paused') {
      synth.resume();
      setPodcastState('playing');
      return;
    }
    const script = recipe ? buildRecipePodcastScript(recipe) : buildPlanPodcastScript(plan);
    speakText(script, { isPodcast: true });
  }

  function handleStopAudio() {
    if (ttsSupported) {
      window.speechSynthesis.cancel();
    }
    setPodcastState('idle');
  }

  async function submitQuestion(textToAsk) {
    const trimmed = textToAsk.trim();
    if (!trimmed || isAsking) return;

    setVoiceError('');
    setIsAsking(true);
    setQuestion('');
    try {
      const res = await askDietAssistant({
        question: trimmed,
        plan_id: plan?.id || null,
        recipe: recipe || null,
        language: selectedLanguage,
      });
      setQaHistory((prev) => [
        ...prev.slice(-4),
        {
          id: `${Date.now()}`,
          q: trimmed,
          a: res.answer,
          aiPowered: res.ai_powered,
        },
      ]);
      if (autoSpeakReply && ttsSupported) {
        speakText(res.answer);
      }
    } catch (err) {
      setVoiceError(getApiErrorMessage(err, 'Unable to answer right now.'));
    } finally {
      setIsAsking(false);
    }
  }

  function handleToggleMic() {
    if (!speechSupported) {
      setVoiceError('Voice input requires Chrome or Edge.');
      return;
    }
    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
      return;
    }

    setVoiceError('');
    if (ttsSupported) {
      window.speechSynthesis.cancel();
      setPodcastState('idle');
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    recognition.lang = activeLang.speechCode;
    recognition.continuous = false;
    recognition.interimResults = true;

    let finalSpoken = '';

    recognition.onresult = (event) => {
      let interim = '';
      for (let i = event.resultIndex; i < event.results.length; i += 1) {
        const piece = event.results[i][0].transcript;
        if (event.results[i].isFinal) {
          finalSpoken += `${piece} `;
        } else {
          interim += piece;
        }
      }
      setInterimTranscript(interim.trim());
      if (finalSpoken.trim()) {
        setQuestion(finalSpoken.trim());
      }
    };

    recognition.onerror = (event) => {
      setIsListening(false);
      setInterimTranscript('');
      if (event.error === 'not-allowed') {
        setVoiceError('Microphone access was blocked. Allow mic permission in browser.');
      }
    };

    recognition.onend = () => {
      setIsListening(false);
      setInterimTranscript('');
      if (finalSpoken.trim()) {
        submitQuestion(finalSpoken.trim());
      }
    };

    recognitionRef.current = recognition;
    try {
      recognition.start();
      setIsListening(true);
    } catch {
      setVoiceError('Unable to start microphone right now.');
    }
  }

  return (
    <div
      className={cn(
        'rounded-2xl border border-indigo-200 bg-gradient-to-br from-indigo-50/80 to-teal-50/70 p-4 dark:border-indigo-900/70 dark:from-indigo-950/40 dark:to-teal-950/30',
        compact && 'p-3.5',
      )}
    >
      {/* Top Podcast Controls */}
      <div className="flex flex-wrap items-center justify-between gap-2.5">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-indigo-600 text-white">
            <Headphones className="h-4 w-4" />
          </div>
          <div>
            <p className="text-xs font-bold text-slate-900 sm:text-sm dark:text-white">
              {recipe ? 'Hands-Free Cooking Podcast & AI Chef' : 'Personal Diet AI Podcast'}
            </p>
            <p className="text-[11px] text-slate-600 dark:text-slate-300">
              {recipe
                ? 'Listen to this recipe or ask by voice (swaps, oil, portion, spice).'
                : 'Listen to your daily diet summary or ask any nutrition question by voice.'}
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="inline-flex items-center gap-1 rounded-xl border border-slate-300 bg-white px-2 py-1 text-[11px] dark:border-slate-700 dark:bg-slate-900">
            <Languages className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
            <select
              aria-label="Podcast language"
              value={selectedLanguage}
              onChange={(e) => {
                handleStopAudio();
                setSelectedLanguage(e.target.value);
              }}
              className="bg-transparent font-semibold text-slate-800 focus:outline-none dark:text-slate-100"
            >
              {PODCAST_LANGUAGES.map((l) => (
                <option key={l.id} value={l.id}>
                  {l.label}
                </option>
              ))}
            </select>
          </div>

          <Button type="button" size="sm" variant="primary" onClick={handlePodcastToggle}>
            {podcastState === 'playing' ? (
              <>
                <Pause className="h-3.5 w-3.5" />
                Pause Podcast
              </>
            ) : podcastState === 'paused' ? (
              <>
                <Play className="h-3.5 w-3.5" />
                Resume
              </>
            ) : (
              <>
                <Play className="h-3.5 w-3.5" />
                {recipe ? 'Speak Recipe' : 'Play Diet Podcast'}
              </>
            )}
          </Button>

          {podcastState !== 'idle' && (
            <button
              type="button"
              onClick={handleStopAudio}
              aria-label="Stop audio"
              title="Stop audio"
              className="inline-flex h-8 w-8 items-center justify-center rounded-xl border border-slate-300 bg-white text-slate-700 hover:bg-slate-100 cursor-pointer dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
            >
              <Square className="h-3.5 w-3.5" />
            </button>
          )}
        </div>
      </div>

      {/* Ask AI Anything by Voice or Text */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          submitQuestion(question);
        }}
        className="mt-3 flex flex-wrap items-center gap-2"
      >
        <button
          type="button"
          onClick={handleToggleMic}
          title={isListening ? 'Stop listening' : 'Tap to speak your question'}
          aria-label={isListening ? 'Stop voice question' : 'Ask diet question by voice'}
          className={cn(
            'inline-flex h-9 items-center gap-1.5 rounded-xl border px-3 text-xs font-bold transition-all cursor-pointer',
            isListening
              ? 'border-rose-500 bg-rose-600 text-white animate-pulse'
              : 'border-indigo-300 bg-white text-indigo-700 hover:bg-indigo-50 dark:border-indigo-700 dark:bg-slate-900 dark:text-indigo-300',
          )}
        >
          {isListening ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
          {isListening ? 'Listening...' : 'Voice Ask'}
        </button>

        <input
          type="text"
          value={interimTranscript ? `${question} ${interimTranscript}`.trim() : question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder={
            recipe
              ? `Ask about ${recipe.title} (e.g., substitute, less oil, kid portion)...`
              : 'Ask Diet AI anything (e.g., swap breakfast, evening snack for diabetes)...'
          }
          className="min-w-[180px] flex-1 rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs text-slate-900 placeholder:text-slate-400 focus:border-teal-600 focus:outline-none dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
        />

        <Button type="submit" size="sm" variant="secondary" disabled={isAsking || !question.trim()}>
          <Send className="h-3.5 w-3.5" />
          {isAsking ? 'Thinking...' : 'Ask AI'}
        </Button>

        <label className="inline-flex items-center gap-1 text-[11px] font-medium text-slate-600 dark:text-slate-300 cursor-pointer">
          <input
            type="checkbox"
            checked={autoSpeakReply}
            onChange={(e) => setAutoSpeakReply(e.target.checked)}
            className="accent-teal-600"
          />
          Auto-speak reply
        </label>
      </form>

      {voiceError && (
        <p className="mt-2 text-xs font-medium text-rose-700 dark:text-rose-300">{voiceError}</p>
      )}

      {/* Podcast Q&A Conversation Replies */}
      {qaHistory.length > 0 && (
        <div className="mt-3 space-y-2 border-t border-indigo-200/70 pt-3 dark:border-indigo-900/50">
          {qaHistory.map((item) => (
            <div
              key={item.id}
              className="rounded-xl border border-white/80 bg-white/90 p-3 text-xs shadow-2xs dark:border-slate-800 dark:bg-slate-900/90"
            >
              <p className="font-bold text-slate-800 dark:text-slate-100">You asked: {item.q}</p>
              <p className="mt-1 leading-relaxed text-slate-700 dark:text-slate-300">{item.a}</p>
              <div className="mt-1.5 flex items-center justify-between text-[11px]">
                <span className="inline-flex items-center gap-1 text-teal-700 dark:text-teal-400">
                  <Sparkles className="h-3 w-3" />
                  {item.aiPowered ? 'AI Dietitian' : 'CareBuddy Diet Guide'}
                </span>
                {ttsSupported && (
                  <button
                    type="button"
                    onClick={() => speakText(item.a)}
                    className="inline-flex items-center gap-1 font-semibold text-indigo-700 hover:underline dark:text-indigo-300 cursor-pointer"
                  >
                    <Volume2 className="h-3.5 w-3.5" />
                    Listen again
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
