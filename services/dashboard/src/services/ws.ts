/**
 * Live WebSocket Client for Streaming Telemetry
 * Connects through the API Gateway WebSocket reverse proxy
 */

import { DashboardRecord } from '../types'

const WS_BASE_URL = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000'

export class TelemetryWebSocketClient {
  private socket: WebSocket | null = null
  private onMessageCallback: ((data: DashboardRecord) => void) | null = null
  private onStatusChangeCallback: ((connected: boolean) => void) | null = null
  private reconnectInterval: any = null

  connect(
    onMessage: (data: DashboardRecord) => void,
    onStatusChange?: (connected: boolean) => void
  ) {
    this.onMessageCallback = onMessage
    this.onStatusChangeCallback = onStatusChange || null

    try {
      const url = `${WS_BASE_URL}/ws/live`
      this.socket = new WebSocket(url)

      this.socket.onopen = () => {
        if (this.onStatusChangeCallback) this.onStatusChangeCallback(true)
        if (this.reconnectInterval) {
          clearInterval(this.reconnectInterval)
          this.reconnectInterval = null
        }
      }

      this.socket.onmessage = (event) => {
        try {
          const record: DashboardRecord = JSON.parse(event.data)
          if (this.onMessageCallback) this.onMessageCallback(record)
        } catch (e) {
          // Ignore invalid JSON
        }
      }

      this.socket.onclose = () => {
        if (this.onStatusChangeCallback) this.onStatusChangeCallback(false)
        this.scheduleReconnect()
      }

      this.socket.onerror = () => {
        if (this.socket) this.socket.close()
      }
    } catch (e) {
      this.scheduleReconnect()
    }
  }

  private scheduleReconnect() {
    if (!this.reconnectInterval) {
      this.reconnectInterval = setInterval(() => {
        if (this.onMessageCallback) {
          this.connect(this.onMessageCallback, this.onStatusChangeCallback || undefined)
        }
      }, 5000)
    }
  }

  disconnect() {
    if (this.reconnectInterval) clearInterval(this.reconnectInterval)
    if (this.socket) this.socket.close()
  }
}
