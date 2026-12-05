// App.tsx - This is the main component of our app
// Think of it like the "root" of a tree - everything starts here

import { useState } from 'react'

// TypeScript: we define what a "Message" looks like
// Every message must have a role (user or ai) and content (the text)
interface Message {
  role: 'user' | 'ai'  // only these two values allowed
  content: string       // the actual message text
}

function App() {
  // useState is like a variable that React watches
  // When it changes, the screen automatically updates!
  const [messages, setMessages] = useState<Message[]>([])  // list of chat messages
  const [input, setInput] = useState('')                    // what user is typing
  const [loading, setLoading] = useState(false)            // is AI thinking?

  // This function runs when user clicks Send
  const sendMessage = async () => {
    if (!input.trim()) return  // don't send empty messages

    // Add user message to chat
    const userMessage: Message = { role: 'user', content: input }
    setMessages(prev => [...prev, userMessage])
    setInput('')        // clear the input box
    setLoading(true)    // show "AI is thinking..."

    try {
      // Call our FastAPI backend (uses VITE_API_URL if set, otherwise defaults to localhost)
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';
      const response = await fetch(`${apiBaseUrl}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: input, session_id: 'default' })
      })

      const data = await response.json()

      // Add AI response to chat
      const aiMessage: Message = { role: 'ai', content: data.response }
      setMessages(prev => [...prev, aiMessage])

    } catch {
      // If something goes wrong, show error
      setMessages(prev => [...prev, { role: 'ai', content: 'Error: Could not connect to AI' }])
    }

    setLoading(false)  // hide "AI is thinking..."
  }

  return (
    // Main container - dark background, full screen
    <div className="min-h-screen bg-gray-900 text-white flex flex-col">

      {/* Header */}
      <div className="bg-gray-800 p-4 text-center border-b border-gray-700">
        <h1 className="text-2xl font-bold text-purple-400">ðŸŽ“ Priya Mentor AI</h1>
        <p className="text-gray-400 text-sm">Your Personal AI Learning Companion</p>
      </div>

      {/* Chat messages area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {/* Show welcome message if no messages yet */}
        {messages.length === 0 && (
          <div className="text-center text-gray-500 mt-20">
            <p className="text-4xl mb-4">ðŸ‘‹</p>
            <p className="text-xl">Hi! I'm your AI mentor.</p>
            <p>Ask me anything to get started!</p>
          </div>
        )}

        {/* Loop through all messages and display them */}
        {messages.map((msg, index) => (
          <div
            key={index}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-2xl p-3 rounded-lg ${
                msg.role === 'user'
                  ? 'bg-purple-600 text-white'      // user messages: purple, right side
                  : 'bg-gray-700 text-gray-100'     // AI messages: gray, left side
              }`}
            >
              {/* Show who sent the message */}
              <p className="text-xs opacity-70 mb-1">
                {msg.role === 'user' ? 'You' : 'ðŸ¤– Priya AI'}
              </p>
              <p className="whitespace-pre-wrap">{msg.content}</p>
            </div>
          </div>
        ))}

        {/* Show loading indicator while AI is thinking */}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-gray-700 p-3 rounded-lg">
              <p className="text-xs opacity-70 mb-1">ðŸ¤– Priya AI</p>
              <p className="animate-pulse">Thinking...</p>
            </div>
          </div>
        )}
      </div>

      {/* Input area at the bottom */}
      <div className="p-4 bg-gray-800 border-t border-gray-700 flex gap-2">
        <input
          type="text"
          value={input}
          onChange={e => setInput(e.target.value)}  // update input as user types
          onKeyDown={e => e.key === 'Enter' && sendMessage()}  // send on Enter key
          placeholder="Ask me anything..."
          className="flex-1 bg-gray-700 text-white p-3 rounded-lg outline-none focus:ring-2 focus:ring-purple-500"
        />
        <button
          onClick={sendMessage}
          disabled={loading}
          className="bg-purple-600 hover:bg-purple-700 px-6 py-3 rounded-lg font-bold disabled:opacity-50"
        >
          Send
        </button>
      </div>

    </div>
  )
}

export default App
