import { useState } from 'react'
import Header from './components/Header'
import Logs from './components/Logs'
import Input from './components/Input'

function App() {
  const [logs, setLogs] = useState([])

  const handleSubmit = async (message) => {
    // Add user message immediately
    const userMsgId = Date.now();
    setLogs(prev => [...prev, {
      id: userMsgId,
      message,
      sender: 'user',
      timestamp: new Date().toLocaleTimeString()
    }])

    try {
      const response = await fetch('http://localhost:8000/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      // Add AI response
      setLogs(prev => [...prev, {
        id: Date.now(),
        message: data.response,
        sender: 'ai',
        timestamp: new Date().toLocaleTimeString()
      }])
    } catch (error) {
      console.error('Error fetching response:', error);

      setLogs(prev => [...prev, {
        id: Date.now(),
        message: `Error: ${error.message}`,
        sender: 'system',
        timestamp: new Date().toLocaleTimeString()
      }])
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          <Logs logs={logs} />
          <Input onSubmit={handleSubmit} />
        </div>
      </main>
    </div>
  )
}

export default App
