import Link from 'next/link'

export default function FeaturesPage() {
  return (
    <div className="max-w-3xl mx-auto p-6 space-y-6">
      <Link href="/" className="text-primary text-xs uppercase font-medium">
        ← Back to Chat
      </Link>
      <h1 className="text-2xl font-bold">Features & Tools</h1>
      <section>
        <h2 className="text-xl font-semibold mt-4">Agents & Tools</h2>
        <ul className="list-disc list-inside mt-2 space-y-1 text-sm">
          <li>Web Agent 🌐: DuckDuckGo search & news analysis</li>
          <li>Finance Agent 💹: Stock data, analyst recommendations, company news</li>
          <li>Knowledge Agent 📚: PDF, CSV, DOCX, JSON, Text ingestion with RAG</li>
          <li>File Upload Agent 📁: Multi-format ingestion & immediate query</li>
          <li>Image Agent 🎨: DALL·E image generation and descriptive analysis</li>
          <li>YouTube Agent ▶️: Video analysis, transcription & Q&A</li>
          <li>Admin Blueprint Agent 🛠️: MongoDB Lens MCP for live DB introspection</li>
          <li>Analytics Agent 📊: Usage metrics, session dashboards & performance insights</li>
          <li>Multi-Agent Playground 🤖: Seamless switching between all agents</li>
        </ul>
      </section>
      <section>
        <h2 className="text-xl font-semibold mt-4">UI Features</h2>
        <ul className="list-disc list-inside mt-2 space-y-1 text-sm">
          <li>Real-time streaming chat with typing indicators</li>
          <li>Tool call visualization with results and metadata</li>
          <li>Chain-of-thought reasoning steps display</li>
          <li>Source references & citations alongside answers</li>
          <li>Multi-modal content support: images, video embeds, audio</li>
          <li>Markdown & rich-text message formatting</li>
          <li>Tailwind CSS & shadcn/ui for easy theming</li>
          <li>Smooth animations & transitions via Framer Motion</li>
          <li>Session persistence & history management (MongoDB Atlas)</li>
          <li>Endpoint configuration with live status indicator</li>
        </ul>
      </section>
    </div>
  )
} 