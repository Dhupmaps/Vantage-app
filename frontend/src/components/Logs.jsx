function Logs({ logs }) {
  return (
    <div className="bg-white rounded-lg shadow-md p-6 mb-6">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">Activity Logs</h2>
      <div className="space-y-2 max-h-96 overflow-y-auto">
        {logs.length === 0 ? (
          <p className="text-gray-500 text-sm">No logs yet. Start a conversation!</p>
        ) : (
          logs.map(log => (
            <div
              key={log.id}
              className={`border-l-4 pl-4 py-2 rounded ${log.sender === 'user' ? 'border-blue-500 bg-blue-50' :
                log.sender === 'ai' ? 'border-green-500 bg-green-50' :
                  'border-gray-500 bg-gray-50'
                }`}
            >
              <div className="flex justify-between items-center mb-1">
                <span className="text-xs font-bold uppercase text-gray-500">
                  {log.sender || 'unknown'}
                </span>
                <span className="text-xs text-gray-500">{log.timestamp}</span>
              </div>
              <p className="text-sm text-gray-800 whitespace-pre-wrap">{log.message}</p>
            </div>
          ))
        )}
      </div>
    </div>
  )
}

export default Logs
