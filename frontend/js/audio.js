class AudioPlayer {
    constructor() {
        this.audioContext = null;
        this.analyser = null;
        this.isPlaying = false;
        this.onVolumeUpdate = null;
        this.onPlayEnd = null;
        this._animFrame = null;
    }

    _ensureContext() {
        if (!this.audioContext) {
            this.audioContext = new (window.AudioContext || window.webkitAudioContext)();
            this.analyser = this.audioContext.createAnalyser();
            this.analyser.fftSize = 256;
            this.analyser.connect(this.audioContext.destination);
        }
    }

    async playBase64(base64Audio) {
        this._ensureContext();

        const binaryStr = atob(base64Audio);
        const bytes = new Uint8Array(binaryStr.length);
        for (let i = 0; i < binaryStr.length; i++) {
            bytes[i] = binaryStr.charCodeAt(i);
        }

        const audioBuffer = await this.audioContext.decodeAudioData(bytes.buffer);
        const source = this.audioContext.createBufferSource();
        source.buffer = audioBuffer;
        source.connect(this.analyser);

        this.isPlaying = true;
        source.start();
        this._startVolumeMonitor();

        source.onended = () => {
            this.isPlaying = false;
            this._stopVolumeMonitor();
            if (this.onPlayEnd) this.onPlayEnd();
        };
    }

    _startVolumeMonitor() {
        const dataArray = new Uint8Array(this.analyser.frequencyBinCount);

        const update = () => {
            if (!this.isPlaying) return;

            this.analyser.getByteFrequencyData(dataArray);
            let sum = 0;
            for (let i = 0; i < dataArray.length; i++) {
                sum += dataArray[i];
            }
            const average = sum / dataArray.length;
            const volume = Math.min(average / 128, 1.0);

            if (this.onVolumeUpdate) this.onVolumeUpdate(volume);
            this._animFrame = requestAnimationFrame(update);
        };

        update();
    }

    _stopVolumeMonitor() {
        if (this._animFrame) {
            cancelAnimationFrame(this._animFrame);
            this._animFrame = null;
        }
        if (this.onVolumeUpdate) this.onVolumeUpdate(0);
    }
}
