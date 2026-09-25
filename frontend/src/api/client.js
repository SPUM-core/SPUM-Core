import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

// REST 实例：/health 不可达时进入降级模式，不崩溃
export const api = axios.create({
  baseURL: API_BASE,
  timeout: 15000
})

export const healthCheck = async () => {
  try {
    const res = await api.get('/health', { timeout: 3000 })
    return { ok: true, data: res.data }
  } catch (e) {
    return { ok: false, error: e.message || 'backend unreachable' }
  }
}

// WebSocket 封装：指数退避重连
class WsClient {
  constructor() {
    this.ws = null
    this.url = ''
    this.handlers = {}
    this.reconnectDelay = 1000
    this.maxDelay = 15000
    this.manualClose = false
  }

  connect(path, handlers = {}) {
    this.handlers = handlers
    this.manualClose = false
    const wsBase = (import.meta.env.VITE_WS_BASE || 'ws://localhost:8000').replace(/\/$/, '')
    this.url = `${wsBase}${path}`
    this._open()
  }

  _open() {
    try {
      this.ws = new WebSocket(this.url)
    } catch (e) {
      this._scheduleReconnect()
      return
    }
    this.ws.onopen = (ev) => this.handlers.onopen?.(ev)
    this.ws.onclose = (ev) => {
      this.handlers.onclose?.(ev)
      if (!this.manualClose) this._scheduleReconnect()
    }
    this.ws.onerror = () => {
      try { this.ws?.close() } catch { /* noop */ }
    }
    this.ws.onmessage = (ev) => {
      try {
        const msg = JSON.parse(ev.data)
        this.handlers.onmessage?.(msg)
      } catch { /* ignore malformed */ }
    }
  }

  _scheduleReconnect() {
    const delay = this.reconnectDelay
    this.reconnectDelay = Math.min(this.reconnectDelay * 2, this.maxDelay)
    setTimeout(() => this._open(), delay)
  }

  disconnect() {
    this.manualClose = true
    try { this.ws?.close() } catch { /* noop */ }
    this.ws = null
  }
}

export const wsClient = new WsClient()
