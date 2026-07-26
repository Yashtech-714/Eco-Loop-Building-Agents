import React, { useEffect } from 'react'
import { BrowserRouter } from 'react-router-dom'
import { AppRoutes } from './routes/AppRoutes'
import { TelemetryWebSocketClient } from './services/ws'
import { useDashboardStore } from './store/useDashboardStore'

export function App() {
  const { updateFromWebSocket, setWsConnected } = useDashboardStore()

  useEffect(() => {
    // Initialize WebSocket live telemetry stream
    const wsClient = new TelemetryWebSocketClient()
    wsClient.connect(
      (record) => updateFromWebSocket(record),
      (connected) => setWsConnected(connected)
    )

    return () => wsClient.disconnect()
  }, [updateFromWebSocket, setWsConnected])

  return (
    <BrowserRouter>
      <AppRoutes />
    </BrowserRouter>
  )
}

export default App
