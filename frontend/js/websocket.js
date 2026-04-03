class WebSocketClient {
    constructor(url) {
        this.url = url;
        this.ws = null;
        this.onMessage = null;
        this.onStatusChange = null;
        this._reconnectDelay = 1000;
    }

    connect() {
        this.ws = new WebSocket(this.url);

        this.ws.onopen = () => {
            console.log("WebSocket connected");
            this._reconnectDelay = 1000;
            if (this.onStatusChange) this.onStatusChange("connected");
        };

        this.ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            if (this.onMessage) this.onMessage(data);
        };

        this.ws.onclose = () => {
            console.log("WebSocket disconnected, reconnecting...");
            if (this.onStatusChange) this.onStatusChange("disconnected");
            setTimeout(() => this.connect(), this._reconnectDelay);
            this._reconnectDelay = Math.min(this._reconnectDelay * 2, 10000);
        };

        this.ws.onerror = (err) => {
            console.error("WebSocket error:", err);
        };
    }

    send(data) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify(data));
        }
    }
}
