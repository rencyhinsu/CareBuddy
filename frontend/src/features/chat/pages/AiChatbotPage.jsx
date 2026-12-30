import { useEffect, useRef, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  AlertTriangle,
  Bot,
  History,
  Hospital,
  Languages,
  MessageSquarePlus,
  Mic,
  MicOff,
  Send,
  ShieldAlert,
  Sparkles,
  Square,
  Stethoscope,
  Trash2,
  UserCheck,
  Volume2,
  X,
} from 'lucide-react';
import { Link } from 'react-router-dom';

import { useAuthStore } from '../../../app/authStore';
import { Button } from '../../../components/ui/Button';
import { Card } from '../../../components/ui/Card';
import { cn } from '../../../utils/cn';
import { getApiErrorMessage } from '../../../utils/errors';
import { listProfiles } from '../../family/api/familyApi';
import {
  createChatSession,
  deleteChatSession,
  getChatMessages,
  getChatStatus,
  listChatSessions,
  sendChatMessage,
  updateChatSession,
} from '../api/chatApi';
import { FormattedMessageText } from '../components/FormattedMessageText';

const CHAT_LANGUAGES = [
  { id: 'English', label: 'English', speechCode: 'en-IN' },
  { id: 'Hindi', label: 'Hindi (हिन्दी)', speechCode: 'hi-IN' },
  { id: 'Gujarati', label: 'Gujarati (ગુજરાતી)', speechCode: 'gu-IN' },
  { id: 'Marathi', label: 'Marathi (मराठी)', speechCode: 'mr-IN' },
  { id: 'Tamil', label: 'Tamil (தமிழ்)', speechCode: 'ta-IN' },
  { id: 'Telugu', label: 'Telugu (తెలుగు)', speechCode: 'te-IN' },
  { id: 'Bengali', label: 'Bengali (বাংলা)', speechCode: 'bn-IN' },
  { id: 'Kannada', label: 'Kannada (ಕನ್ನಡ)', speechCode: 'kn-IN' },
];

const STARTER_PROMPTS = [
  'I have fever, body ache, and a sore throat since yesterday. What could it be and should I see a doctor?',
  'What is Dolo 650 (Paracetamol) used for, and what precautions should I keep in mind?',
  'My stomach has acidity and burning pain after spicy meals. What self-care helps?',
  'What warning signs with a persistent cough mean it is time to consult a doctor?',
];

function formatSessionAge(isoString) {
  if (!isoString) return '';
  try {
    const date = new Date(isoString);
    const diffDays = Math.floor((Date.now() - date.getTime()) / 86400000);
    if (diffDays <= 0) {
      return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }
    if (diffDays === 1) return 'Yesterday';
    if (diffDays < 30) return `${diffDays} days ago`;
    return date.toLocaleDateString();
  } catch {
    return '';
  }
}

function UrgencyBadge({ level }) {
  if (level === 'emergency') {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-rose-100 px-2.5 py-0.5 text-[11px] font-bold text-rose-800 dark:bg-rose-950/80 dark:text-rose-300">
        <AlertTriangle className="h-3 w-3" />
        Emergency Warning
      </span>
    );
  }
  if (level === 'consult_doctor') {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-amber-100 px-2.5 py-0.5 text-[11px] font-semibold text-amber-900 dark:bg-amber-950/70 dark:text-amber-300">
        <Stethoscope className="h-3 w-3" />
        Doctor Visit Advised
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 rounded-full bg-teal-50 px-2.5 py-0.5 text-[11px] font-semibold text-teal-800 dark:bg-teal-950/60 dark:text-teal-300">
      <Sparkles className="h-3 w-3" />
      General Guidance
    </span>
  );
}

export function AiChatbotPage() {
  const queryClient = useQueryClient();
  const storeProfiles = useAuthStore((state) => state.profiles);
  const setStoreProfiles = useAuthStore((state) => state.setProfiles);

  const [activeSessionId, setActiveSessionId] = useState(null);
  const [selectedProfileId, setSelectedProfileId] = useState('');
  const [selectedLanguage, setSelectedLanguage] = useState('English');
  const [inputText, setInputText] = useState('');
  const [interimTranscript, setInterimTranscript] = useState('');
  const [isListening, setIsListening] = useState(false);
  const [speakingMessageId, setSpeakingMessageId] = useState(null);
  const [errorMsg, setErrorMsg] = useState('');
  const [showHistory, setShowHistory] = useState(false);

  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);

  const speechSupported =
    typeof window !== 'undefined' &&
    Boolean(window.SpeechRecognition || window.webkitSpeechRecognition);
  const ttsSupported =
    typeof window !== 'undefined' &&
    'speechSynthesis' in window &&
    Boolean(window.SpeechSynthesisUtterance);
  const activeLanguageConfig =
    CHAT_LANGUAGES.find((lang) => lang.id === selectedLanguage) || CHAT_LANGUAGES[0];

  const { data: chatStatus } = useQuery({
    queryKey: ['chat-status'],
    queryFn: getChatStatus,
    staleTime: 60000,
  });

  const { data: profiles = storeProfiles } = useQuery({
    queryKey: ['profiles'],
    queryFn: async () => {
      const items = await listProfiles();
      setStoreProfiles(items);
      return items;
    },
  });

  const { data: sessions = [], isLoading: isLoadingSessions } = useQuery({
    queryKey: ['chat-sessions'],
    queryFn: listChatSessions,
  });

  const { data: activeThread, isLoading: isLoadingMessages } = useQuery({
    queryKey: ['chat-messages', activeSessionId],
    queryFn: () => getChatMessages(activeSessionId),
    enabled: Boolean(activeSessionId),
  });

  useEffect(() => {
    if (!activeSessionId && sessions.length > 0) {
      setActiveSessionId(sessions[0].id);
    }
  }, [sessions, activeSessionId]);

  useEffect(() => {
    if (activeThread?.session) {
      setSelectedProfileId(activeThread.session.profile_id || '');
    }
  }, [activeThread?.session]);

  const messages = activeThread?.messages || [];

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages.length, activeSessionId]);

  useEffect(() => {
    return () => {
      try {
        recognitionRef.current?.stop();
      } catch {
        // Ignore cleanup errors.
      }
      if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  const createSessionMutation = useMutation({
    mutationFn: ({ profileId }) => createChatSession({ profileId }),
    onSuccess: async (created) => {
      await queryClient.invalidateQueries({ queryKey: ['chat-sessions'] });
      setActiveSessionId(created.id);
      setSelectedProfileId(created.profile_id || '');
      setShowHistory(false);
    },
  });

  const updateSessionMutation = useMutation({
    mutationFn: ({ sessionId, profileId }) => updateChatSession(sessionId, { profileId }),
    onSuccess: async (_, vars) => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ['chat-sessions'] }),
        queryClient.invalidateQueries({ queryKey: ['chat-messages', vars.sessionId] }),
      ]);
    },
  });

  const sendMessageMutation = useMutation({
    mutationFn: async ({ sessionId, content, profileId, language }) => {
      let targetSessionId = sessionId;
      if (!targetSessionId) {
        const created = await createChatSession({ profileId: profileId || null });
        targetSessionId = created.id;
        setActiveSessionId(targetSessionId);
      }
      return sendChatMessage(targetSessionId, content, language);
    },
    onSuccess: async (reply) => {
      setInputText('');
      setErrorMsg('');
      setActiveSessionId(reply.session.id);
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ['chat-sessions'] }),
        queryClient.invalidateQueries({ queryKey: ['chat-messages', reply.session.id] }),
      ]);
    },
    onError: (err) => {
      setErrorMsg(getApiErrorMessage(err));
    },
  });

  const deleteSessionMutation = useMutation({
    mutationFn: deleteChatSession,
    onSuccess: async (_, deletedId) => {
      if (activeSessionId === deletedId) {
        setActiveSessionId(null);
      }
      await queryClient.invalidateQueries({ queryKey: ['chat-sessions'] });
    },
  });

  const selectedProfile = profiles.find((p) => p.id === selectedProfileId) || null;
  const isSending = sendMessageMutation.isPending;

  async function handleStartNewChat() {
    setErrorMsg('');
    const created = await createSessionMutation.mutateAsync({
      profileId: selectedProfileId || null,
    });
    setActiveSessionId(created.id);
  }

  async function handleProfileContextChange(nextProfileId) {
    setSelectedProfileId(nextProfileId);
    if (activeSessionId) {
      await updateSessionMutation.mutateAsync({
        sessionId: activeSessionId,
        profileId: nextProfileId || null,
      });
    }
  }

  async function handleSubmitPrompt(rawPrompt) {
    const trimmed = (rawPrompt ?? inputText).trim();
    if (!trimmed || isSending) return;
    if (isListening) {
      try {
        recognitionRef.current?.stop();
      } catch {
        // Ignore stop errors.
      }
      setIsListening(false);
      setInterimTranscript('');
    }
    setErrorMsg('');
    await sendMessageMutation.mutateAsync({
      sessionId: activeSessionId,
      content: trimmed,
      profileId: selectedProfileId || null,
      language: selectedLanguage,
    });
  }

  function handleToggleVoiceInput() {
    if (!speechSupported) {
      setErrorMsg('Voice typing is not supported in this browser. Please use Chrome or Edge.');
      return;
    }

    if (isListening) {
      try {
        recognitionRef.current?.stop();
      } catch {
        // Ignore stop errors.
      }
      setIsListening(false);
      setInterimTranscript('');
      return;
    }

    setErrorMsg('');
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    recognition.lang = activeLanguageConfig.speechCode;
    recognition.interimResults = true;
    recognition.continuous = false;

    recognition.onresult = (event) => {
      let finalChunk = '';
      let interimChunk = '';
      for (let i = event.resultIndex; i < event.results.length; i += 1) {
        const transcript = event.results[i][0]?.transcript || '';
        if (event.results[i].isFinal) {
          finalChunk += transcript;
        } else {
          interimChunk += transcript;
        }
      }
      if (finalChunk.trim()) {
        setInputText((prev) => (prev.trim() ? `${prev.trim()} ${finalChunk.trim()}` : finalChunk.trim()));
      }
      setInterimTranscript(interimChunk);
    };

    recognition.onerror = (event) => {
      setIsListening(false);
      setInterimTranscript('');
      if (event.error === 'not-allowed' || event.error === 'service-not-allowed') {
        setErrorMsg('Microphone access was blocked. Please allow microphone permission.');
      } else if (event.error !== 'no-speech' && event.error !== 'aborted') {
        setErrorMsg(`Voice input error (${event.error}). Please try again.`);
      }
    };

    recognition.onend = () => {
      setIsListening(false);
      setInterimTranscript('');
    };

    recognitionRef.current = recognition;
    try {
      recognition.start();
      setIsListening(true);
    } catch {
      setIsListening(false);
      setErrorMsg('Unable to start microphone right now. Please try again.');
    }
  }

  function handleSpeakMessage(message) {
    if (!ttsSupported) return;
    const synth = window.speechSynthesis;
    if (speakingMessageId === message.id) {
      synth.cancel();
      setSpeakingMessageId(null);
      return;
    }

    synth.cancel();
    const plainText = String(message.content || '').replace(/\*\*/g, '');
    const utterance = new window.SpeechSynthesisUtterance(plainText);
    utterance.lang = activeLanguageConfig.speechCode;
    utterance.onend = () => setSpeakingMessageId(null);
    utterance.onerror = () => setSpeakingMessageId(null);
    setSpeakingMessageId(message.id);
    synth.speak(utterance);
  }

  function renderHistorySidebarContent() {
    return (
      <div className="flex h-full flex-col gap-3">
        <Button type="button" size="sm" onClick={handleStartNewChat} className="w-full">
          <MessageSquarePlus className="h-4 w-4" />
          New Consultation
        </Button>

        <div className="flex-1 space-y-1.5 overflow-y-auto pr-1">
          {isLoadingSessions ? (
            <p className="py-4 text-center text-xs text-slate-400">Loading history...</p>
          ) : sessions.length === 0 ? (
            <p className="rounded-xl border border-dashed border-slate-200 p-4 text-center text-xs text-slate-500 dark:border-slate-800 dark:text-slate-400">
              Your past health chats will stay saved here so CareBuddy remembers context even days
              later.
            </p>
          ) : (
            sessions.map((sess) => {
              const isSelected = sess.id === activeSessionId;
              return (
                <div
                  key={sess.id}
                  className={cn(
                    'group flex items-start justify-between gap-2 rounded-xl border p-2.5 transition-colors cursor-pointer',
                    isSelected
                      ? 'border-teal-300 bg-teal-50/90 dark:border-teal-700 dark:bg-teal-950/50'
                      : 'border-slate-200 bg-white hover:bg-slate-50 dark:border-slate-800 dark:bg-slate-900 dark:hover:bg-slate-800/70',
                  )}
                  onClick={() => {
                    setErrorMsg('');
                    setActiveSessionId(sess.id);
                    setShowHistory(false);
                  }}
                >
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-xs font-semibold text-slate-900 dark:text-white">
                      {sess.title}
                    </p>
                    <div className="mt-1 flex flex-wrap items-center gap-1.5 text-[10px] text-slate-500 dark:text-slate-400">
                      <span>{formatSessionAge(sess.updated_at)}</span>
                      {sess.member_name && (
                        <span className="rounded-full bg-teal-100/80 px-1.5 py-0.5 font-semibold text-teal-800 dark:bg-teal-950 dark:text-teal-300">
                          {sess.member_name}
                        </span>
                      )}
                    </div>
                  </div>

                  <button
                    type="button"
                    aria-label="Delete conversation"
                    onClick={(e) => {
                      e.stopPropagation();
                      deleteSessionMutation.mutate(sess.id);
                    }}
                    className="rounded-lg p-1 text-slate-400 opacity-75 hover:bg-rose-50 hover:text-rose-600 group-hover:opacity-100 dark:hover:bg-rose-950/50 cursor-pointer"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              );
            })
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-[calc(100vh-8.5rem)] min-h-[540px] flex-col gap-4 md:flex-row">
      {/* Expandable Desktop Chat History Panel (hidden by default) */}
      {showHistory && (
        <Card className="hidden w-72 shrink-0 flex-col p-3.5 lg:flex">
          <div className="mb-3 flex items-center justify-between border-b border-slate-200 pb-2.5 dark:border-slate-800">
            <div className="flex items-center gap-2">
              <History className="h-4 w-4 text-teal-600 dark:text-teal-400" />
              <h2 className="text-sm font-bold text-slate-900 dark:text-white">Chat History</h2>
            </div>
            <button
              type="button"
              onClick={() => setShowHistory(false)}
              aria-label="Collapse chat history"
              className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700 dark:hover:bg-slate-800 cursor-pointer"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
          {renderHistorySidebarContent()}
        </Card>
      )}

      {/* Main Chat Container */}
      <Card className="flex min-w-0 flex-1 flex-col overflow-hidden">
        {/* Top Bar: Title, Family Member Context Selector, Status */}
        <div className="flex flex-col gap-3 border-b border-slate-200 bg-slate-50/80 p-4 dark:border-slate-800 dark:bg-slate-900/80">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2.5">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-teal-600 text-white">
                <Bot className="h-5 w-5" />
              </div>
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <h1 className="text-base font-bold text-slate-900 dark:text-white">
                    CareBuddy AI Health Assistant
                  </h1>
                  {chatStatus?.configured ? (
                    <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2 py-0.5 text-[10px] font-semibold text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300">
                      <Sparkles className="h-2.5 w-2.5" />
                      Gemini Ready
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-2 py-0.5 text-[10px] font-semibold text-amber-800 dark:bg-amber-950/60 dark:text-amber-300">
                      Add GEMINI_API_KEY in backend/.env
                    </span>
                  )}
                </div>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Ask about symptoms, medicines, doctor guidance, and previous consultations.
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setShowHistory((prev) => !prev)}
                aria-expanded={showHistory}
                className={cn(
                  'inline-flex items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-semibold transition-colors cursor-pointer',
                  showHistory
                    ? 'border-teal-300 bg-teal-50 text-teal-800 dark:border-teal-700 dark:bg-teal-950/60 dark:text-teal-300'
                    : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800',
                )}
              >
                <History className="h-3.5 w-3.5" />
                History ({sessions.length})
              </button>
              <Button type="button" variant="outline" size="sm" onClick={handleStartNewChat}>
                <MessageSquarePlus className="h-3.5 w-3.5" />
                New Chat
              </Button>
            </div>
          </div>

          {/* Optional Family Member Context Bar */}
          <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex flex-wrap items-center gap-2">
              <label
                htmlFor="chat-member-context"
                className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-700 dark:text-slate-300"
              >
                <UserCheck className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
                Asking for:
              </label>
              <select
                id="chat-member-context"
                value={selectedProfileId}
                onChange={(e) => handleProfileContextChange(e.target.value)}
                className="rounded-xl border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-800 focus:border-teal-600 focus:outline-none dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
              >
                <option value="">General Health (No member selected)</option>
                {profiles.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.full_name} ({p.relationship_label}
                    {p.age_years !== null && p.age_years !== undefined ? `, ${p.age_years}y` : ''})
                  </option>
                ))}
              </select>

              <label
                htmlFor="chat-language"
                className="ml-1 inline-flex items-center gap-1 text-xs font-semibold text-slate-700 dark:text-slate-300"
              >
                <Languages className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
                Language:
              </label>
              <select
                id="chat-language"
                value={selectedLanguage}
                onChange={(e) => setSelectedLanguage(e.target.value)}
                className="rounded-xl border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-800 focus:border-teal-600 focus:outline-none dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
              >
                {CHAT_LANGUAGES.map((lang) => (
                  <option key={lang.id} value={lang.id}>
                    {lang.label}
                  </option>
                ))}
              </select>
            </div>

            {selectedProfile && (
              <div className="flex flex-wrap items-center gap-1.5 text-[11px]">
                {selectedProfile.allergies_summary && (
                  <span className="rounded-full bg-amber-50 px-2 py-0.5 font-medium text-amber-800 dark:bg-amber-950/60 dark:text-amber-300">
                    Allergies: {selectedProfile.allergies_summary}
                  </span>
                )}
                {selectedProfile.chronic_conditions && (
                  <span className="rounded-full bg-rose-50 px-2 py-0.5 font-medium text-rose-800 dark:bg-rose-950/60 dark:text-rose-300">
                    Conditions: {selectedProfile.chronic_conditions}
                  </span>
                )}
              </div>
            )}
          </div>

          <p className="flex items-center gap-1.5 text-[11px] text-slate-500 dark:text-slate-400">
            <ShieldAlert className="h-3.5 w-3.5 shrink-0 text-amber-600 dark:text-amber-400" />
            AI guidance is informational only and not a medical diagnosis. In an emergency, call
            108/112 or visit the nearest hospital.
          </p>
        </div>

        {/* Messages Area */}
        <div className="flex-1 space-y-4 overflow-y-auto p-4 sm:p-5">
          {isLoadingMessages && activeSessionId ? (
            <p className="py-10 text-center text-sm text-slate-500 dark:text-slate-400">
              Loading conversation...
            </p>
          ) : messages.length === 0 ? (
            <div className="mx-auto flex max-w-2xl flex-col items-center justify-center py-6 text-center">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-teal-50 text-teal-700 dark:bg-teal-950/60 dark:text-teal-300">
                <Bot className="h-6 w-6" />
              </div>
              <h2 className="mt-3 text-lg font-bold text-slate-900 dark:text-white">
                How can CareBuddy AI help today?
              </h2>
              <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">
                Ask any everyday health question—symptoms, whether to visit a doctor, or what a
                medicine is used for. Your chat history stays saved so follow-ups days later keep
                context.
              </p>

              <div className="mt-5 grid w-full gap-2 sm:grid-cols-2 text-left">
                {STARTER_PROMPTS.map((prompt, idx) => (
                  <button
                    key={idx}
                    type="button"
                    disabled={isSending}
                    onClick={() => handleSubmitPrompt(prompt)}
                    className="rounded-xl border border-slate-200 bg-slate-50/70 p-3 text-xs font-medium text-slate-700 transition-colors hover:border-teal-300 hover:bg-teal-50/60 dark:border-slate-800 dark:bg-slate-800/40 dark:text-slate-200 dark:hover:border-teal-700 cursor-pointer disabled:opacity-50"
                  >
                    {prompt}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((msg) => {
              const isUser = msg.role === 'user';
              return (
                <div
                  key={msg.id}
                  className={cn('flex flex-col gap-1', isUser ? 'items-end' : 'items-start')}
                >
                  {isUser ? (
                    <div className="max-w-[85%] rounded-2xl rounded-br-sm bg-teal-600 px-4 py-2.5 text-sm text-white shadow-xs sm:max-w-[75%]">
                      <p className="whitespace-pre-wrap leading-relaxed">{msg.content}</p>
                    </div>
                  ) : (
                    <div
                      className={cn(
                        'max-w-[92%] rounded-2xl rounded-bl-sm border p-4 shadow-xs sm:max-w-[82%]',
                        msg.urgency_level === 'emergency'
                          ? 'border-rose-300 bg-rose-50/70 dark:border-rose-800 dark:bg-rose-950/30'
                          : 'border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900',
                      )}
                    >
                      <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                        <UrgencyBadge level={msg.urgency_level} />
                        <div className="flex items-center gap-2">
                          {ttsSupported && (
                            <button
                              type="button"
                              onClick={() => handleSpeakMessage(msg)}
                              aria-label={
                                speakingMessageId === msg.id ? 'Stop reading aloud' : 'Read aloud'
                              }
                              title={
                                speakingMessageId === msg.id
                                  ? 'Stop reading'
                                  : `Listen in ${selectedLanguage}`
                              }
                              className={cn(
                                'inline-flex items-center gap-1 rounded-lg px-2 py-0.5 text-[11px] font-medium transition-colors cursor-pointer',
                                speakingMessageId === msg.id
                                  ? 'bg-teal-100 text-teal-800 dark:bg-teal-950/70 dark:text-teal-300'
                                  : 'text-slate-500 hover:bg-slate-100 hover:text-slate-800 dark:text-slate-400 dark:hover:bg-slate-800',
                              )}
                            >
                              {speakingMessageId === msg.id ? (
                                <>
                                  <Square className="h-3 w-3" />
                                  Stop
                                </>
                              ) : (
                                <>
                                  <Volume2 className="h-3.5 w-3.5" />
                                  Listen
                                </>
                              )}
                            </button>
                          )}
                          {msg.model_name && (
                            <span className="text-[10px] text-slate-400">{msg.model_name}</span>
                          )}
                        </div>
                      </div>

                      <FormattedMessageText text={msg.content} />

                      {(msg.urgency_level === 'emergency' ||
                        msg.urgency_level === 'consult_doctor') && (
                        <div className="mt-3 flex flex-wrap items-center gap-2 border-t border-slate-200/70 pt-2.5 dark:border-slate-800">
                          <Link
                            to="/nearby-hospitals"
                            className={cn(
                              'inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-semibold transition-colors',
                              msg.urgency_level === 'emergency'
                                ? 'bg-rose-600 text-white hover:bg-rose-700'
                                : 'bg-teal-50 text-teal-800 hover:bg-teal-100 dark:bg-teal-950/60 dark:text-teal-300',
                            )}
                          >
                            <Hospital className="h-3.5 w-3.5" />
                            {msg.urgency_level === 'emergency'
                              ? 'Find Nearest Emergency Hospital Now'
                              : 'Find Nearby Hospitals & Doctors'}
                          </Link>
                        </div>
                      )}
                    </div>
                  )}

                  <span className="px-1 text-[10px] text-slate-400">
                    {formatSessionAge(msg.created_at)}
                  </span>
                </div>
              );
            })
          )}

          {isSending && (
            <div className="flex items-start">
              <div className="rounded-2xl rounded-bl-sm border border-slate-200 bg-white px-4 py-3 text-xs font-medium text-slate-500 shadow-xs dark:border-slate-800 dark:bg-slate-900 dark:text-slate-300">
                CareBuddy AI is analyzing your question...
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Error Banner */}
        {errorMsg && (
          <div className="mx-4 mb-2 rounded-xl bg-rose-50 px-3.5 py-2 text-xs font-medium text-rose-700 dark:bg-rose-950/60 dark:text-rose-300">
            {errorMsg}
          </div>
        )}

        {/* Composer */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSubmitPrompt();
          }}
          className="border-t border-slate-200 bg-white p-3 sm:p-4 dark:border-slate-800 dark:bg-slate-900"
        >
          {isListening && (
            <div className="mb-2 flex items-center justify-between rounded-xl border border-teal-200 bg-teal-50 px-3 py-1.5 text-xs text-teal-900 dark:border-teal-800 dark:bg-teal-950/50 dark:text-teal-200">
              <span className="flex items-center gap-2 font-medium">
                <span className="h-2 w-2 animate-ping rounded-full bg-rose-500" />
                Listening ({activeLanguageConfig.label}):{' '}
                <span className="italic">{interimTranscript || 'Speak clearly...'}</span>
              </span>
              <button
                type="button"
                onClick={handleToggleVoiceInput}
                className="font-semibold text-rose-700 underline dark:text-rose-300 cursor-pointer"
              >
                Stop
              </button>
            </div>
          )}

          <div className="flex items-end gap-2">
            <textarea
              rows={2}
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSubmitPrompt();
                }
              }}
              placeholder={`Ask in ${selectedLanguage} or tap mic to speak... (Enter to send)`}
              className="min-h-11 max-h-36 flex-1 resize-none rounded-xl border border-slate-300 bg-slate-50 px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-teal-600 focus:bg-white focus:outline-none focus:ring-2 focus:ring-teal-100 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100 dark:focus:bg-slate-900"
            />
            <button
              type="button"
              onClick={handleToggleVoiceInput}
              aria-label={isListening ? 'Stop voice recording' : 'Voice to text'}
              title={
                speechSupported
                  ? isListening
                    ? 'Stop listening'
                    : `Speak in ${activeLanguageConfig.label}`
                  : 'Voice typing requires Chrome or Edge'
              }
              className={cn(
                'inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border transition-colors cursor-pointer',
                isListening
                  ? 'border-rose-400 bg-rose-50 text-rose-700 animate-pulse dark:border-rose-700 dark:bg-rose-950/60 dark:text-rose-300'
                  : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 dark:hover:bg-slate-700',
              )}
            >
              {isListening ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
            </button>
            <Button
              type="submit"
              size="lg"
              disabled={isSending || !inputText.trim()}
              className="h-11 shrink-0 px-4"
            >
              <Send className="h-4 w-4" />
              <span className="hidden sm:inline">{isSending ? 'Sending...' : 'Ask AI'}</span>
            </Button>
          </div>
        </form>
      </Card>

      {/* Mobile History Drawer */}
      {showHistory && (
        <div
          className="fixed inset-0 z-50 flex bg-slate-950/60 backdrop-blur-xs lg:hidden"
          role="dialog"
          aria-modal="true"
          aria-label="Chat history"
        >
          <div className="flex h-full w-72 flex-col bg-white p-4 shadow-2xl dark:bg-slate-900">
            <div className="mb-3 flex items-center justify-between border-b border-slate-200 pb-2.5 dark:border-slate-800">
              <div className="flex items-center gap-2">
                <History className="h-4 w-4 text-teal-600 dark:text-teal-400" />
                <h2 className="text-sm font-bold text-slate-900 dark:text-white">Chat History</h2>
              </div>
              <button
                type="button"
                onClick={() => setShowHistory(false)}
                className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 cursor-pointer"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            {renderHistorySidebarContent()}
          </div>
          <div className="flex-1" onClick={() => setShowHistory(false)} />
        </div>
      )}
    </div>
  );
}
