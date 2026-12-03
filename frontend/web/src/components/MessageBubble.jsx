import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import {
  ChevronDown,
  ChevronUp,
  FileText,
  Copy,
  Check,
  RotateCcw,
  ThumbsUp,
  ThumbsDown,
  ExternalLink,
} from 'lucide-react'

/**
 * Replace inline `[filename.pdf, page N]` citations with compact Markdown links
 * `[p.N](#cite-N)` so ReactMarkdown renders them as sleek interactive pills.
 */
function preprocessCitations(text) {
  if (!text) return ''
  return text.replace(
    /\[([^\]\n]+?\.pdf),\s*page\s*(\d+)\]/gi,
    (_, filename, page) => {
      const shortName = filename.length > 18 ? `${filename.slice(0, 15)}…` : filename
      return `[${shortName} · p.${page}](#cite-${encodeURIComponent(filename)}-${page})`
    }
  )
}

function MiniCrystalOrb({ streaming = false }) {
  return (
    <div
      className={`w-7 h-7 rounded-full shrink-0 mt-2 relative
        transition-transform duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] hover:scale-110
        ${streaming ? 'orb-avatar-breathe' : ''}`}
      style={{
        background:
          'radial-gradient(circle at 32% 28%, #FFF0D9 0%, #FFA366 26%, #FF5526 64%, #D92E00 100%)',
        boxShadow: streaming
          ? undefined
          : '0 0 18px rgba(255, 85, 38, 0.55), 0 4px 12px rgba(255, 74, 28, 0.32), inset 0 1.5px 4px rgba(255, 255, 255, 0.65)',
      }}
    />
  )
}

export default function MessageBubble({ message, onRegenerate, onFeedback }) {
  const [sourcesOpen, setSourcesOpen] = useState(false)
  const [copied, setCopied] = useState(false)
  const [sendingFeedback, setSendingFeedback] = useState(false)

  const handleVote = async (score) => {
    if (!onFeedback || sendingFeedback) return
    setSendingFeedback(true)
    try {
      await onFeedback(score)
    } finally {
      setSendingFeedback(false)
    }
  }

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content || '')
    setCopied(true)
    setTimeout(() => setCopied(false), 1600)
  }

  if (message.role === 'user') {
    return (
      <div className="flex flex-col items-end gap-2 my-5 animate-fade-up">
        {message.attachments?.length > 0 && (
          <div className="flex flex-wrap justify-end gap-1.5">
            {message.attachments.map((name, idx) => (
              <div
                key={idx}
                className="inline-flex items-center gap-2 pl-2 pr-3 py-1.5 rounded-2xl
                  bg-white/85 backdrop-blur-xl border border-white
                  shadow-[0_8px_22px_rgba(29,26,24,0.06),inset_0_1px_0_#ffffff]
                  text-[12.5px] font-semibold text-[#1d1a18]"
              >
                <span className="inline-flex items-center justify-center px-1.5 py-0.5 rounded-lg bg-gradient-to-br from-[#ff5526]/15 to-[#ff7c50]/20 text-[#c2330c] text-[10px] font-bold tracking-wide">
                  PDF
                </span>
                <span className="max-w-[230px] truncate">{name}</span>
              </div>
            ))}
          </div>
        )}
        <div
          className="max-w-[76%] px-5 py-3.5 rounded-[22px_22px_6px_22px]
            bg-gradient-to-br from-[#292422] via-[#1f1b19] to-[#171412] text-[#faf9f6]
            text-[14.5px] leading-relaxed border border-white/10
            shadow-[0_14px_32px_rgba(29,26,24,0.16),inset_0_1px_0_rgba(255,255,255,0.08)]"
        >
          <div className="whitespace-pre-wrap">{message.content}</div>
          <div className="text-[10.5px] tracking-wide opacity-45 mt-1.5 text-right">
            {message.time}
          </div>
        </div>
      </div>
    )
  }

  const sources = message.sources || []
  const formattedContent = preprocessCitations(message.content)

  return (
    <div className="flex items-start gap-3.5 my-5 animate-fade-up">
      {/* 3D Crystal Ember Mini Orb Avatar (Matches Hero CrystalOrb) */}
      <MiniCrystalOrb streaming={message.streaming} />

      <div className="flex-1 min-w-0">
        <div
          className="px-6 py-5 rounded-[8px_24px_24px_24px]
            bg-white/78 backdrop-blur-2xl border border-white/95
            text-[#1d1a18] text-[14.5px]
            shadow-[0_20px_50px_rgba(29,26,24,0.055),inset_0_1px_0_#ffffff]"
        >
          {message.streaming && !message.content ? (
            <div className="text-[#6e6760] italic text-[13.5px] flex items-center py-0.5">
              <span>{message.status || 'Thinking…'}</span>
              <span className="stream-cursor" />
            </div>
          ) : (
            <div className="prose-rag">
              <ReactMarkdown
                remarkPlugins={[remarkGfm]}
                components={{
                  a: ({ href, children, ...props }) => {
                    if (href?.startsWith('#cite-')) {
                      return (
                        <button
                          type="button"
                          onClick={() => setSourcesOpen(true)}
                          className="cite-pill"
                        >
                          {children}
                        </button>
                      )
                    }
                    return (
                      <a
                        href={href}
                        target="_blank"
                        rel="noreferrer"
                        className="text-[#c2330c] underline decoration-[#ff4a1c]/40 hover:decoration-[#ff4a1c]"
                        {...props}
                      >
                        {children}
                      </a>
                    )
                  },
                }}
              >
                {formattedContent}
              </ReactMarkdown>
              {message.streaming && <span className="stream-cursor" />}
            </div>
          )}

          {/* Refined Action Footer (Copy · Regenerate · Sources Toggle · Time) */}
          {!message.streaming && (
            <div className="flex items-center justify-between gap-2 mt-4 pt-3 border-t border-[#1d1a18]/6">
              <div className="flex items-center gap-1.5">
                <button
                  onClick={handleCopy}
                  className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11.5px] font-medium
                    text-[#6e6760] hover:text-[#1d1a18] hover:bg-[#1d1a18]/6 active:scale-95
                    transition-all duration-200 ease-[cubic-bezier(0.22,1,0.36,1)] cursor-pointer"
                >
                  {copied ? (
                    <Check size={13} className="text-emerald-600" />
                  ) : (
                    <Copy size={13} />
                  )}
                  <span>{copied ? 'Copied' : 'Copy'}</span>
                </button>

                {onRegenerate && (
                  <button
                    onClick={onRegenerate}
                    className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11.5px] font-medium
                      text-[#6e6760] hover:text-[#1d1a18] hover:bg-[#1d1a18]/6 active:scale-95
                      transition-all duration-200 ease-[cubic-bezier(0.22,1,0.36,1)] cursor-pointer"
                  >
                    <RotateCcw size={12.5} />
                    <span>Retry</span>
                  </button>
                )}

                {onFeedback && (
                  <div className="inline-flex items-center gap-0.5 ml-0.5 pl-1.5 border-l border-[#1d1a18]/10">
                    <button
                      type="button"
                      disabled={sendingFeedback}
                      onClick={() => handleVote(1)}
                      aria-label="Helpful answer"
                      className={`p-1.5 rounded-full active:scale-90 transition-all duration-200 cursor-pointer ${
                        message.feedbackScore === 1
                          ? 'bg-emerald-500/15 text-emerald-700'
                          : 'text-[#6e6760] hover:text-emerald-700 hover:bg-emerald-500/10'
                      }`}
                    >
                      <ThumbsUp size={12.5} />
                    </button>
                    <button
                      type="button"
                      disabled={sendingFeedback}
                      onClick={() => handleVote(0)}
                      aria-label="Unhelpful answer"
                      className={`p-1.5 rounded-full active:scale-90 transition-all duration-200 cursor-pointer ${
                        message.feedbackScore === 0
                          ? 'bg-rose-500/15 text-rose-700'
                          : 'text-[#6e6760] hover:text-rose-700 hover:bg-rose-500/10'
                      }`}
                    >
                      <ThumbsDown size={12.5} />
                    </button>
                  </div>
                )}

                {message.traceUrl && (
                  <a
                    href={message.traceUrl}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11.5px] font-medium
                      text-[#6e6760] hover:text-[#c2330c] hover:bg-[#ff4a1c]/8 active:scale-95
                      transition-all duration-200 ease-[cubic-bezier(0.22,1,0.36,1)]"
                  >
                    <span>View Trace</span>
                    <ExternalLink size={11.5} />
                  </a>
                )}

                {sources.length > 0 && (
                  <button
                    onClick={() => setSourcesOpen((v) => !v)}
                    className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11.5px] font-medium transition-all cursor-pointer ${
                      sourcesOpen
                        ? 'bg-[#ff4a1c]/12 text-[#c2330c]'
                        : 'text-[#6e6760] hover:text-[#1d1a18] hover:bg-[#1d1a18]/5'
                    }`}
                  >
                    <FileText size={12.5} className="text-[#ff4a1c]" />
                    <span>{sources.length} Sources</span>
                    {sourcesOpen ? <ChevronUp size={12.5} /> : <ChevronDown size={12.5} />}
                  </button>
                )}
              </div>

              <span className="text-[11px] tracking-wide text-[#9a928a]">{message.time}</span>
            </div>
          )}
        </div>

        {/* Expandable Glass Evidence Cards */}
        {!message.streaming && sourcesOpen && sources.length > 0 && (
          <div className="mt-2.5 grid gap-2 animate-fade-up">
            {sources.map((src, idx) => (
              <div
                key={idx}
                className="p-3.5 rounded-2xl bg-white/86 backdrop-blur-xl border border-white
                  shadow-[0_8px_22px_rgba(29,26,24,0.05)] hover:border-[#ff4a1c]/28 transition-colors"
              >
                <div className="flex items-center gap-2 mb-1.5 font-mono-code text-[11px]">
                  <span className="px-2 py-0.5 rounded-full bg-[#ff4a1c]/10 text-[#c2330c] font-medium">
                    {src.source}
                  </span>
                  <span className="px-2 py-0.5 rounded-full bg-[#1d1a18]/6 text-[#1d1a18]">
                    Page {src.page ?? '—'}
                  </span>
                </div>
                <p className="text-[12.5px] text-[#5e5852] leading-relaxed m-0">
                  {src.preview}…
                </p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
