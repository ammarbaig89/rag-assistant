import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { ChevronDown, ChevronUp, FileText, Copy, Check } from 'lucide-react'

export default function MessageBubble({ message }) {
  const [sourcesOpen, setSourcesOpen] = useState(false)
  const [copied, setCopied] = useState(false)

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content || '')
    setCopied(true)
    setTimeout(() => setCopied(false), 1600)
  }

  if (message.role === 'user') {
    return (
      <div className="flex flex-col items-end gap-1.5 my-3.5 animate-fade-up">
        {message.attachments?.length > 0 && (
          <div className="flex flex-wrap justify-end gap-1.5">
            {message.attachments.map((name, idx) => (
              <div
                key={idx}
                className="inline-flex items-center gap-2 px-3 py-1.5 rounded-2xl
                  bg-white/92 border border-[#1d1a18]/10 shadow-[0_6px_16px_rgba(29,26,24,0.06)]
                  text-[12.5px] font-semibold text-[#1d1a18]"
              >
                <span className="inline-flex items-center justify-center px-1.5 py-0.5 rounded-md bg-[#ff4a1c]/12 text-[#d6390f] text-[10.5px] font-bold">
                  PDF
                </span>
                <span className="max-w-[220px] truncate">{name}</span>
              </div>
            ))}
          </div>
        )}
        <div
          className="max-w-[78%] px-4 py-3 rounded-[20px_20px_6px_20px]
            bg-gradient-to-br from-[#272220] to-[#1b1816] text-[#faf9f6]
            text-[14.5px] leading-relaxed shadow-[0_10px_24px_rgba(29,26,24,0.14)]"
        >
          <div className="whitespace-pre-wrap">{message.content}</div>
          <div className="text-[11px] opacity-55 mt-1.5 text-right">{message.time}</div>
        </div>
      </div>
    )
  }

  const sources = message.sources || []

  return (
    <div className="flex items-start gap-3 my-4 animate-fade-up">
      {/* 3D Ember Mini Orb Avatar */}
      <div
        className="w-8 h-8 rounded-full shrink-0 mt-1 shadow-[0_6px_14px_rgba(255,74,28,0.26),inset_0_1px_4px_rgba(255,255,255,0.75)]"
        style={{
          background:
            'radial-gradient(circle at 36% 28%, #FFD2C2 0%, #FF5526 52%, #241C1E 100%)',
        }}
      />

      <div className="flex-1 min-w-0">
        <div
          className="px-5 py-4 rounded-[6px_22px_22px_22px]
            bg-white/88 backdrop-blur-xl border border-white
            text-[#1d1a18] text-[14.5px] shadow-[0_12px_28px_rgba(29,26,24,0.06)]"
        >
          {message.streaming && !message.content ? (
            <div className="text-[#6e6760] italic text-[13.5px] flex items-center">
              <span>{message.status || 'Thinking…'}</span>
              <span className="stream-cursor" />
            </div>
          ) : (
            <div className="prose-rag">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content}</ReactMarkdown>
              {message.streaming && <span className="stream-cursor" />}
            </div>
          )}

          {!message.streaming && (
            <div className="flex items-center justify-between mt-3 pt-2.5 border-t border-[#1d1a18]/6">
              <button
                onClick={handleCopy}
                className="inline-flex items-center gap-1.5 text-[11.5px] font-medium text-[#6e6760] hover:text-[#1d1a18] transition-colors cursor-pointer"
              >
                {copied ? <Check size={13} className="text-emerald-600" /> : <Copy size={13} />}
                <span>{copied ? 'Copied' : 'Copy'}</span>
              </button>
              <span className="text-[11px] text-[#8d857d]">{message.time}</span>
            </div>
          )}
        </div>

        {/* Expandable Sources Drawer */}
        {!message.streaming && sources.length > 0 && (
          <div className="mt-2">
            <button
              onClick={() => setSourcesOpen((v) => !v)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-[12px] font-medium
                bg-white/75 hover:bg-white border border-white/95 text-[#4e4842] shadow-xs transition-all cursor-pointer"
            >
              <FileText size={13} className="text-[#ff4a1c]" />
              <span>Sources ({sources.length})</span>
              {sourcesOpen ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
            </button>

            {sourcesOpen && (
              <div className="mt-2 grid gap-2 animate-fade-up">
                {sources.map((src, idx) => (
                  <div
                    key={idx}
                    className="p-3 rounded-2xl bg-white/90 border border-[#ff4a1c]/16 shadow-xs"
                  >
                    <div className="flex items-center gap-2 mb-1.5 font-mono-code text-[11.5px]">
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
        )}
      </div>
    </div>
  )
}
