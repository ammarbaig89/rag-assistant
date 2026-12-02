import { useRef, useState } from 'react'
import { Plus, ArrowUp, X, AtSign, FileText } from 'lucide-react'

export default function Composer({
  value,
  onChange,
  attachedFiles,
  onAddFiles,
  onRemoveFile,
  kbDocs = [],
  mentionedDocs = [],
  onSelectMention,
  onRemoveMention,
  onSend,
  disabled,
}) {
  const fileInputRef = useRef(null)
  const textareaRef = useRef(null)
  const [highlightIdx, setHighlightIdx] = useState(0)

  // Detect active `@query` mention at the end of the composer text
  const mentionMatch = value.match(/(?:^|\s)@([^\s@]*)$/)
  const mentionQuery = mentionMatch ? mentionMatch[1].toLowerCase() : null
  const matchingDocs =
    mentionQuery !== null
      ? kbDocs.filter(
          (d) =>
            d.source.toLowerCase().includes(mentionQuery) &&
            !mentionedDocs.includes(d.source)
        )
      : []
  const showMentionMenu = mentionQuery !== null

  const applyMention = (sourceName) => {
    const cleaned = value.replace(/(?:^|\s)@([^\s@]*)$/, (m) => (m.startsWith(' ') ? ' ' : ''))
    onChange(cleaned)
    onSelectMention(sourceName)
    setHighlightIdx(0)
    setTimeout(() => textareaRef.current?.focus(), 0)
  }

  const handleKeyDown = (e) => {
    if (showMentionMenu && matchingDocs.length > 0) {
      if (e.key === 'ArrowDown') {
        e.preventDefault()
        setHighlightIdx((i) => (i + 1) % matchingDocs.length)
        return
      }
      if (e.key === 'ArrowUp') {
        e.preventDefault()
        setHighlightIdx((i) => (i - 1 + matchingDocs.length) % matchingDocs.length)
        return
      }
      if (e.key === 'Enter' || e.key === 'Tab') {
        e.preventDefault()
        applyMention(matchingDocs[Math.min(highlightIdx, matchingDocs.length - 1)].source)
        return
      }
      if (e.key === 'Escape') {
        e.preventDefault()
        onChange(value.replace(/(?:^|\s)@([^\s@]*)$/, ''))
        return
      }
    }

    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      if (!disabled && (value.trim() || attachedFiles.length > 0)) {
        onSend()
      }
    }
  }

  const handleInput = (e) => {
    onChange(e.target.value)
    setHighlightIdx(0)
    const el = textareaRef.current
    if (el) {
      el.style.height = 'auto'
      el.style.height = `${Math.min(el.scrollHeight, 140)}px`
    }
  }

  const handleFileChange = (e) => {
    const files = Array.from(e.target.files || []).filter((f) =>
      f.name.toLowerCase().endsWith('.pdf')
    )
    if (files.length) onAddFiles(files)
    e.target.value = ''
  }

  const canSend = !disabled && (value.trim().length > 0 || attachedFiles.length > 0)

  return (
    <div className="relative w-full max-w-[700px] mx-auto">
      {/* Floating @ Mention PDF Picker Menu */}
      {showMentionMenu && (
        <div
          className="absolute bottom-full left-0 right-0 mb-2.5 z-40 rounded-2xl p-2
            bg-white/94 backdrop-blur-2xl border border-white
            shadow-[0_18px_46px_rgba(29,26,24,0.14),0_4px_14px_rgba(255,74,28,0.08)]
            animate-menu-pop"
        >
          <div className="px-2.5 py-1 flex items-center justify-between text-[10.5px] font-bold uppercase tracking-[0.09em] text-[#6e6760]">
            <span className="inline-flex items-center gap-1">
              <AtSign size={12} className="text-[#ff4a1c]" />
              Select PDF from Knowledge Base
            </span>
            <span className="font-normal normal-case text-[#9a928a]">Starts focused chat</span>
          </div>

          {matchingDocs.length === 0 ? (
            <div className="px-3 py-2.5 text-[12.5px] text-[#8d857d]">
              {kbDocs.length === 0
                ? 'No PDFs in Knowledge Base yet — upload one using + or Knowledge Base.'
                : 'No matching PDFs found.'}
            </div>
          ) : (
            <div className="max-h-[210px] overflow-y-auto space-y-1 mt-1">
              {matchingDocs.map((doc, idx) => {
                const active = idx === Math.min(highlightIdx, matchingDocs.length - 1)
                return (
                  <button
                    key={doc.source}
                    type="button"
                    onMouseEnter={() => setHighlightIdx(idx)}
                    onClick={() => applyMention(doc.source)}
                    className={`w-full px-3 py-2 rounded-xl flex items-center justify-between gap-2 text-left transition-all cursor-pointer ${
                      active
                        ? 'bg-[#ff4a1c]/10 text-[#1d1a18] border border-[#ff4a1c]/25'
                        : 'hover:bg-[#f4f3ee] text-[#1d1a18] border border-transparent'
                    }`}
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <FileText size={15} className="text-[#ff4a1c] shrink-0" />
                      <span className="text-[13px] font-semibold truncate">{doc.source}</span>
                    </div>
                    <span className="font-mono-code text-[11px] text-[#6e6760] shrink-0">
                      {doc.chunks} ch · {doc.pages || 1}p
                    </span>
                  </button>
                )
              })}
            </div>
          )}
        </div>
      )}

      {/* Sculpted Single-Layer Frosted Glass Composer */}
      <div
        className="w-full rounded-[26px] px-3.5 py-2.5
          bg-white/88 backdrop-blur-2xl border border-white/95
          shadow-[0_18px_42px_rgba(29,26,24,0.08),0_4px_16px_rgba(255,92,42,0.08),inset_0_1px_0_#ffffff]
          focus-within:border-[#ff5c2a]/35 focus-within:bg-white/95
          focus-within:shadow-[0_20px_46px_rgba(29,26,24,0.09),0_0_0_4px_rgba(255,92,42,0.09)]
          transition-all duration-200"
      >
        {/* Active @Mentioned KB PDFs & Attached Local PDF Chips */}
        {(mentionedDocs.length > 0 || attachedFiles.length > 0) && (
          <div className="flex flex-wrap gap-2 mb-2 px-1">
            {mentionedDocs.map((sourceName) => (
              <div
                key={`mention-${sourceName}`}
                className="inline-flex items-center gap-1.5 pl-2.5 pr-1.5 py-1.5 rounded-xl
                  bg-[#fff3ee] border border-[#ff4a1c]/30 text-[12.5px] font-semibold text-[#9e2708] animate-chip-pop"
              >
                <AtSign size={12.5} className="text-[#ff4a1c]" />
                <span className="max-w-[190px] truncate">{sourceName}</span>
                <button
                  type="button"
                  onClick={() => onRemoveMention(sourceName)}
                  className="w-5 h-5 rounded-full flex items-center justify-center hover:bg-[#ff4a1c]/15 text-[#c2330c] cursor-pointer"
                >
                  <X size={12} />
                </button>
              </div>
            ))}

            {attachedFiles.map((file, idx) => (
              <div
                key={`${file.name}-${idx}`}
                className="inline-flex items-center gap-2 pl-2.5 pr-1.5 py-1.5 rounded-xl
                  bg-[#f3f2ec] border border-[#1d1a18]/8 text-[12.5px] font-medium text-[#1d1a18] animate-chip-pop"
              >
                <span className="px-1.5 py-0.5 rounded-md bg-[#1d1a18] text-white text-[10px] font-bold">
                  PDF
                </span>
                <span className="max-w-[180px] truncate">{file.name}</span>
                <span className="text-[11px] text-[#7a736b]">
                  {(file.size / 1024).toFixed(0)}KB
                </span>
                <button
                  type="button"
                  onClick={() => onRemoveFile(idx)}
                  className="w-5 h-5 rounded-full flex items-center justify-center hover:bg-[#1d1a18]/10 text-[#6e6760] cursor-pointer"
                >
                  <X size={12} />
                </button>
              </div>
            ))}
          </div>
        )}

        {/* Input Row */}
        <div className="flex items-end gap-2.5">
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,application/pdf"
            multiple
            onChange={handleFileChange}
            className="hidden"
          />

          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            disabled={disabled}
            className="w-9 h-9 rounded-full shrink-0 flex items-center justify-center
              bg-[#1d1a18]/5 border border-[#1d1a18]/6 text-[#5f5953]
              hover:bg-[#ff4a1c]/12 hover:text-[#ff4a1c] hover:border-[#ff4a1c]/25
              disabled:opacity-40 transition-all cursor-pointer"
          >
            <Plus size={18} />
          </button>

          <textarea
            ref={textareaRef}
            rows={1}
            value={value}
            onChange={handleInput}
            onKeyDown={handleKeyDown}
            disabled={disabled}
            placeholder="Ask anything… or type @ to select a PDF from Knowledge Base"
            className="flex-1 resize-none bg-transparent border-none outline-none
              text-[14.5px] text-[#1d1a18] placeholder:text-[#9a938b]
              py-1.5 leading-snug max-h-[140px]"
          />

          <button
            type="button"
            onClick={() => onSend()}
            disabled={!canSend}
            className="w-9 h-9 rounded-full shrink-0 flex items-center justify-center
              bg-gradient-to-br from-[#ff5526] to-[#ff7c50] text-white
              border border-white/35 shadow-[0_6px_16px_rgba(255,74,28,0.34),inset_0_1px_0_rgba(255,255,255,0.45)]
              hover:scale-105 hover:-translate-y-0.5 active:scale-95
              disabled:opacity-40 disabled:hover:scale-100 disabled:hover:translate-y-0
              transition-all cursor-pointer"
          >
            <ArrowUp size={18} strokeWidth={2.4} />
          </button>
        </div>
      </div>
    </div>
  )
}
