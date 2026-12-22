import { useEffect, useRef, useState } from "react";
import { AudioLines, ChevronDown, LoaderCircle, Mic, Square, Volume2 } from "lucide-react";

interface Recognition {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onstart: (() => void) | null;
  onspeechstart: (() => void) | null;
  onspeechend: (() => void) | null;
  onend: (() => void) | null;
  onerror: ((event: { error: string }) => void) | null;
  onresult: ((event: { results: ArrayLike<{
    isFinal: boolean;
    0: { transcript: string };
  }> }) => void) | null;
  start(): void;
  stop(): void;
  abort(): void;
}

const speechWindow = window as Window & {
  SpeechRecognition?: new () => Recognition;
  webkitSpeechRecognition?: new () => Recognition;
};
const locales = { English: "en-IN", Hindi: "hi-IN", Hinglish: "hi-IN", Tamil: "ta-IN" };
type Language = keyof typeof locales;
type Phase = "inactive" | "starting" | "listening" | "speech" | "processing";

const control = "btn-press inline-flex min-h-10 justify-center items-center gap-1.5 rounded-[var(--radius-control)] border border-border-control bg-surface px-3 text-xs font-medium text-ink-primary hover:border-accent disabled:opacity-50";

export function VoiceControls({ appendDraft, reply, languageHint }: {
  languageHint?: string;
  appendDraft: (text: string) => void;
  reply?: string;
}) {
  const [open, setOpen] = useState(false);
  const [override, setOverride] = useState<Language | "">("");
  const detected: Language = /\p{Script=Tamil}/u.test(reply ?? "") ? "Tamil"
    : /\p{Script=Devanagari}/u.test(reply ?? "") ? "Hindi"
    : languageHint === "hinglish" ? "Hinglish"
    : reply ? "English"
    : (languageHint ?? navigator.language).startsWith("hi") ? "Hindi"
    : (languageHint ?? navigator.language).startsWith("ta") ? "Tamil" : "English";
  const language = override || detected;
  const [phase, setPhase] = useState<Phase>("inactive");
  const [notice, setNotice] = useState("");
  const active = useRef<Recognition | null>(null);
  const playback = useRef<SpeechSynthesisUtterance | null>(null);
  const [speaking, setSpeaking] = useState(false);
  const Constructor = speechWindow.SpeechRecognition ?? speechWindow.webkitSpeechRecognition;
  const synthesis = window.speechSynthesis;

  function cancelInput() {
    const session = active.current;
    active.current = null;
    session?.abort();
  }

  useEffect(() => () => {
    cancelInput();
  }, []);

  useEffect(() => {
    setSpeaking(false);
    return () => {
      if (playback.current) {
        playback.current = null;
        synthesis.cancel();
      }
    };
  }, [reply, language, open, synthesis]);

  function start() {
    if (!Constructor || active.current) return;
    setNotice("");
    try {
      const session = new Constructor();
      active.current = session;
      session.lang = locales[language];
      session.continuous = false;
      session.interimResults = false;
      let received = false;
      session.onstart = () => {
        if (active.current === session) setPhase("listening");
      };
      session.onspeechstart = () => {
        if (active.current === session)
          setPhase(current => current === "listening" ? "speech" : current);
      };
      session.onspeechend = () => {
        if (active.current === session) setPhase("processing");
      };
      session.onresult = ({ results }) => {
        if (active.current !== session || received) return;
        const text = Array.from(results).filter(r => r.isFinal)
          .map(r => r[0].transcript.trim()).join(" ").trim();
        if (text) {
          received = true;
          appendDraft(text);
          setNotice("Review your draft, then send when ready.");
        }
        setPhase("processing");
      };
      session.onerror = ({ error }) => {
        if (active.current !== session) return;
        active.current = null;
        setPhase("inactive");
        setNotice(error === "not-allowed" || error === "service-not-allowed"
          ? "Microphone permission denied. You can type below."
          : "Voice input was unavailable. Try again or type below.");
      };
      session.onend = () => {
        if (active.current !== session) return;
        active.current = null;
        setPhase("inactive");
        if (!received) setNotice("No speech recognized. Try again or type below.");
      };
      setPhase("starting");
      session.start();
    } catch {
      cancelInput();
      setPhase("inactive");
      setNotice("Could not start voice input. You can type below.");
    }
  }

  function readReply() {
    if (!synthesis || !reply) return;
    if (playback.current) {
      playback.current = null;
      synthesis.cancel();
      setSpeaking(false);
      return;
    }
    const locale = locales[detected];
    const local = synthesis.getVoices().filter(v => v.localService);
    const voice = local.find(v => v.lang === locale)
      ?? local.find(v => v.lang.split("-")[0] === locale.split("-")[0]);
    if (!voice) {
      setNotice("No installed voice for this language. Read the reply in chat.");
      return;
    }
    const utterance = new SpeechSynthesisUtterance(reply);
    utterance.voice = voice;
    utterance.lang = voice.lang;
    playback.current = utterance;
    const finish = () => {
      if (playback.current !== utterance) return false;
      playback.current = null;
      setSpeaking(false);
      return true;
    };
    utterance.onend = finish;
    utterance.onerror = () => {
      if (finish()) setNotice("Playback unavailable. Read the reply in chat.");
    };
    setNotice("");
    setSpeaking(true);
    try {
      synthesis.speak(utterance);
    } catch {
      if (finish()) setNotice("Playback unavailable. Read the reply in chat.");
    }
  }

  return (
    <div className="voice-tools mb-2 text-xs text-ink-secondary" data-phase={phase}>
      <button type="button" aria-expanded={open} className="inline-flex min-h-10 items-center gap-2 rounded px-1 font-medium hover:text-accent"
        onClick={() => {
          cancelInput();
          setPhase("inactive");
          setNotice("");
          setOpen(!open);
        }}>
        <Mic size={15} aria-hidden="true" /> Voice assistance
        <ChevronDown size={14} aria-hidden="true" />
      </button>
      {open && (
        <div className="voice-options space-y-2 rounded-[var(--radius-panel)] bg-rail p-3">
          <p>Your browser may send audio to its speech provider. RelayNDR does not record audio. Only the message you send enters chat.</p>
          <div className="flex flex-wrap items-center gap-2">
            <select aria-label="Speech language" value={override} className={control} disabled={phase !== "inactive"}
              onChange={e => { setOverride(e.target.value as Language | ""); setNotice(""); }}>
              <option value="">Follow chat ({detected})</option>
              {Object.keys(locales).map(name => <option key={name}>{name}</option>)}
            </select>
            {phase === "listening" || phase === "speech" ? (
              <button type="button" className={control} onClick={() => { setPhase("processing"); active.current?.stop(); }}>
                <Square size={12} className="text-accent" /> Finish listening
              </button>
            ) : (
              <button type="button" className={control} disabled={!Constructor || phase !== "inactive" || speaking} onClick={start}>
                <Mic size={14} /> Allow microphone and dictate
              </button>
            )}
            {reply && synthesis && <button type="button" className={control} disabled={phase !== "inactive"} onClick={readReply}>
              <Volume2 size={14} /> {speaking ? "Stop playback" : "Read latest reply aloud"}
            </button>}
          </div>
          {language === "Hinglish" && <p>Uses Hindi recognition. Check mixed English words and script before sending.</p>}
          <p role="status" className="voice-status">
            {(phase === "processing" || phase === "starting") && (
              <LoaderCircle size={15} aria-hidden="true" className="motion-safe:animate-spin" />
            )}
            {phase === "speech" && <AudioLines size={16} aria-hidden="true" />}
            {phase === "starting" ? "Starting microphone…" : phase === "listening" ? "Listening…" :
            phase === "speech" ? "Speech detected" : phase === "processing" ? "Processing speech…" : notice || (Constructor ? "Microphone off." : "Voice input unavailable in this browser. Type below.")}</p>
        </div>
      )}
    </div>
  );
}
