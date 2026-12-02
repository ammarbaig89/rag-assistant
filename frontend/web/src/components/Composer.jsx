import { useRef } from 'react'
import { Plus, ArrowUp, X } from 'lucide-react'

export default function Composer({
  value,
  onChange,
  attachedFiles,
  onAddFiles,
  onRemoveFile,
  onSend,
  disabled,
}) {
  const fileInputRef = useRef(null)
  const textareaRef = useRef(null)

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      if (!disabled && (value.trim() || attachedFiles.length > 0)) {
        onSend()
      }
    }
  }

  const handleInput = (e) => {
    onChange(e.target.value)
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
    <div
      className="w-full max-w-[700px] mx-auto rounded-[26px] px-3.5 py-2.5
        bg-white/88 backdrop-blur-2xl border border-white/95
        shadow-[0_18px_42px_rgba(29,26,24,0.08),0_4px_16px_rgba(255,92,42,0.08),inset_0_1px_0_#ffffff]
        focus-within:border-[#ff5c2a]/35 focus-within:bg-white/95
        focus-within:shadow-[0_20px_46px_rgba(29,26,24,0.09),0_0_0_4px_rgba(255,92,42,0.09)]
        transition-all duration-200"
    >
      {/* Attached PDF Chips Inside Composer (ChatGPT / Gemini Style) */}
      {attachedFiles.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-2 px-1">
          {attachedFiles.map((file, idx) => (
            <div
              key={`${file.name}-${idx}`}
              className="inline-flex items-center gap-2 pl-2.5 pr-1.5 py-1.5 rounded-xl
                bg-[#f3f2ec] border border-[#1d1a18]/8 text-[12.5px] font-medium text-[#1d1a18]"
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
          placeholder="Ask me anything…"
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
  )
}
