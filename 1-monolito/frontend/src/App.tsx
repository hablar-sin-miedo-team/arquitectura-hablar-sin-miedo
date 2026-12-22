import { Mic, UserRound } from 'lucide-react'
import { Consentimiento } from './Consentimiento'

function App() {
  return (
    <div className="flex min-h-dvh flex-col bg-bg-page text-text-primary">
      <header className="border-b border-border-default bg-bg-surface">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-2 px-4 py-4 sm:px-8">
          <div className="flex items-center gap-2 font-semibold text-text-brand sm:text-lg">
            <Mic aria-hidden="true" className="size-9 rounded-full bg-brand-primary p-2 text-text-on-brand" />
            Habla sin miedo
          </div>
          <span className="flex items-center gap-2 text-sm text-text-secondary">
            <UserRound size={18} aria-hidden="true" /> Invitado
          </span>
        </div>
      </header>
      <main className="grid flex-1 place-items-center px-4 py-6 sm:py-10">
        <div className="w-full max-w-xl rounded-xl border border-border-default bg-bg-surface p-5 shadow-sm sm:p-8">
          <Consentimiento />
        </div>
      </main>
    </div>
  )
}

export default App
