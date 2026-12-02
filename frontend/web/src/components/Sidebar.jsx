import {
  ChevronLeft,
  ChevronRight,
  SquarePen,
  FileText,
  History,
  Activity,
  SlidersHorizontal,
  MessageSquare,
  Trash2,
} from 'lucide-react'

export default function Sidebar({
  expanded,
  onToggle,
  chats,
  activeChatId,
  onNewChat,
  onSelectChat,
  onDeleteChat,
  onOpenDocs,
  onOpenHistory,
  onTogglePipeline,
  pipelineOpen,
  onOpenStatus,
  apiOnline,
  docCount,
}) {
  return (
    <aside
      className={`h-full shrink-0 flex flex-col justify-between transition-[width] duration-250 ease-out select-none
        border-r border-white/90 shadow-[8px_0_32px_rgba(29,26,24,0.045)]
        backdrop-blur-2xl bg-gradient-to-b from-white/70 via-[#f9f8f4]/55 to-[#fff7f2]/62
        ${expanded ? 'w-[252px] px-3 py-4' : 'w-[70px] px-2 py-4 items-center'}`}
    >
      <div className={`flex flex-col gap-1.5 ${expanded ? 'w-full' : 'items-center'}`}>
        {/* Arrow Expand / Collapse Toggle */}
        <button
          onClick={onToggle}
          className={`h-10 rounded-xl flex items-center transition-all duration-150 cursor-pointer
            border border-white/80 bg-white/55 hover:bg-white/95 hover:shadow-sm text-[#1d1a18]
            ${expanded ? 'w-full px-3 gap-2.5 justify-start' : 'w-10 justify-center'}`}
        >
          {expanded ? <ChevronLeft size={18} /> : <ChevronRight size={18} />}
          {expanded && <span className="text-[13.5px] font-medium">Collapse</span>}
        </button>

        <div className={`h-px bg-[#1d1a18]/8 my-1.5 ${expanded ? 'w-full' : 'w-7'}`} />

        {/* New Chat (Primary Ember Accent) */}
        <button
          onClick={onNewChat}
          className={`h-10 rounded-xl flex items-center transition-all duration-150 cursor-pointer
            border border-[#ff4a1c]/25 bg-gradient-to-br from-[#ff5c2a]/15 to-[#ff9466]/22
            hover:from-[#ff5c2a]/22 hover:to-[#ff9466]/30 text-[#c2330c] font-semibold
            shadow-[0_2px_8px_rgba(255,74,28,0.08)]
            ${expanded ? 'w-full px-3 gap-2.5 justify-start' : 'w-10 justify-center'}`}
        >
          <SquarePen size={17} />
          {expanded && <span className="text-[13.5px]">New Chat</span>}
        </button>

        {/* Knowledge Base Modal */}
        <button
          onClick={onOpenDocs}
          className={`h-10 rounded-xl flex items-center transition-all duration-150 cursor-pointer
            text-[#1d1a18] hover:bg-white/85 hover:shadow-xs
            ${
              expanded
                ? 'w-full px-3 gap-2.5 justify-start border border-transparent hover:border-[#1d1a18]/8'
                : 'w-10 justify-center bg-white/50 border border-white/80'
            }`}
        >
          <FileText size={17} />
          {expanded && <span className="text-[13.5px] font-medium">Knowledge Base</span>}
        </button>

        {/* Query & Document History Modal */}
        <button
          onClick={onOpenHistory}
          className={`h-10 rounded-xl flex items-center transition-all duration-150 cursor-pointer
            text-[#1d1a18] hover:bg-white/85 hover:shadow-xs
            ${
              expanded
                ? 'w-full px-3 gap-2.5 justify-start border border-transparent hover:border-[#1d1a18]/8'
                : 'w-10 justify-center bg-white/50 border border-white/80'
            }`}
        >
          <History size={17} />
          {expanded && <span className="text-[13.5px] font-medium">History</span>}
        </button>

        {/* Live RAG Pipeline Flow Drawer Toggle */}
        <button
          onClick={onTogglePipeline}
          className={`h-10 rounded-xl flex items-center transition-all duration-150 cursor-pointer
            ${
              pipelineOpen
                ? 'bg-[#1d1a18] text-white shadow-xs border border-[#1d1a18]'
                : expanded
                ? 'text-[#1d1a18] hover:bg-white/85 hover:shadow-xs border border-transparent hover:border-[#1d1a18]/8'
                : 'text-[#1d1a18] hover:bg-white/85 bg-white/50 border border-white/80'
            }
            ${expanded ? 'w-full px-3 gap-2.5 justify-start' : 'w-10 justify-center'}`}
        >
          <Activity size={17} className={pipelineOpen ? 'text-[#ff7c50]' : ''} />
          {expanded && <span className="text-[13.5px] font-medium">Pipeline Flow</span>}
        </button>

        {/* System Status Modal */}
        <button
          onClick={onOpenStatus}
          className={`h-10 rounded-xl flex items-center transition-all duration-150 cursor-pointer
            text-[#1d1a18] hover:bg-white/85 hover:shadow-xs
            ${
              expanded
                ? 'w-full px-3 gap-2.5 justify-start border border-transparent hover:border-[#1d1a18]/8'
                : 'w-10 justify-center bg-white/50 border border-white/80'
            }`}
        >
          <SlidersHorizontal size={17} />
          {expanded && <span className="text-[13.5px] font-medium">System Status</span>}
        </button>

        {/* Recent Chats (Expanded View) */}
        {expanded && (
          <div className="mt-3 pt-3 border-t border-[#1d1a18]/8 flex flex-col gap-1 overflow-y-auto max-h-[46vh]">
            <div className="px-2.5 pb-1.5 text-[10.5px] font-bold tracking-[0.1em] uppercase text-[#6e6760]">
              Recent Chats
            </div>
            {chats.map((chat) => {
              const isActive = chat.id === activeChatId
              return (
                <div
                  key={chat.id}
                  onClick={() => onSelectChat(chat.id)}
                  className={`group flex items-center justify-between gap-2 px-2.5 py-2 rounded-xl cursor-pointer transition-all text-[13px]
                    ${
                      isActive
                        ? 'bg-white/90 text-[#1d1a18] font-semibold shadow-xs border border-white'
                        : 'text-[#4a443f] hover:bg-white/60 border border-transparent'
                    }`}
                >
                  <div className="flex items-center gap-2 min-w-0">
                    <MessageSquare
                      size={14}
                      className={isActive ? 'text-[#ff4a1c] shrink-0' : 'text-[#8c847c] shrink-0'}
                    />
                    <span className="truncate">{chat.title}</span>
                  </div>
                  {chats.length > 1 && (
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        onDeleteChat(chat.id)
                      }}
                      className="opacity-0 group-hover:opacity-100 p-1 rounded-md hover:bg-[#ff4a1c]/12 hover:text-[#c2330c] transition-opacity cursor-pointer"
                    >
                      <Trash2 size={13} />
                    </button>
                  )}
                </div>
              )
            })}
          </div>
        )}
      </div>

      {/* Bottom API Status Footer */}
      <button
        onClick={onOpenStatus}
        className={`h-10 rounded-xl flex items-center transition-all cursor-pointer
          bg-white/70 border border-white/95 shadow-xs hover:bg-white
          ${expanded ? 'w-full px-3 justify-between' : 'w-10 justify-center'}`}
      >
        <div className="flex items-center gap-2">
          <span
            className={`w-2 h-2 rounded-full ${
              apiOnline
                ? 'bg-emerald-500 shadow-[0_0_0_3px_rgba(16,185,129,0.2)]'
                : 'bg-amber-500 shadow-[0_0_0_3px_rgba(245,158,11,0.2)]'
            }`}
          />
          {expanded && (
            <span className="text-[12.5px] font-semibold text-[#1d1a18]">
              {apiOnline ? 'API Online' : 'API Offline'}
            </span>
          )}
        </div>
        {expanded && (
          <span className="text-[11.5px] font-medium text-[#6e6760]">
            {docCount} {docCount === 1 ? 'PDF' : 'PDFs'}
          </span>
        )}
      </button>
    </aside>
  )
}
