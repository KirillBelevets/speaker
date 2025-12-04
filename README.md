# Speaker - Free High-Quality Text-to-Speech App

A free, local text-to-speech application using neural TTS models. Completely offline after initial model download. No API costs, no ongoing internet required.

## Features

- 🎤 **High-quality neural TTS** using Coqui TTS models
- 🎚️ **Voice configuration** - Multiple high-quality voice models
- ⏯️ **Play/Stop controls** - Full audio player with play, pause, and stop
- 🎵 **Speed control** - Adjustable speech rate (0.5x to 2.0x)
- 💾 **Completely offline** - Works offline after initial model download
- 🎨 **Simple, clean UI** - Modern, responsive interface

## Installation

1. Install Python dependencies using system Python (to avoid SSL issues):

```bash
/usr/bin/python3 -m pip install --user -r requirements.txt
```

Or if you prefer to use a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Note:** The first time you run the app, it will download TTS models (~100-500MB depending on the model). This is a one-time download and models are cached locally.

## Usage

1. Start the application:

```bash
/usr/bin/python3 app.py
```

Or use the run script:

```bash
./run.sh
```

2. Open your browser to `http://localhost:5000`

3. Paste or type your text, select a voice model, adjust speed, and click "Generate Audio"

4. Use the audio player controls to play, pause, stop, or download the audio

**Note:** If you're using pyenv and encounter SSL errors, use the system Python (`/usr/bin/python3`) instead.

## Voice Models

The app uses **Coqui TTS** which provides high-quality neural text-to-speech models:

- **Tacotron2-DDC** - High quality, natural-sounding speech
- **Glow-TTS** - Fast generation with natural intonation
- **Speedy Speech** - Very fast generation
- **VITS** - Multi-voice model with excellent quality
- **Tacotron2 (Alternative)** - Another high-quality option

All models are:

- ✅ Completely free
- ✅ Work offline (after initial download)
- ✅ High-quality neural TTS (much better than system voices)
- ✅ Cached locally for fast subsequent use

## Troubleshooting

### First Run Takes Time

- The first time you use a voice model, it needs to download (~100-500MB)
- Subsequent uses are instant (models are cached)
- Make sure you have internet connection for the first download

### Model Download Issues

- Check your internet connection
- Models are downloaded to `~/.local/share/tts/` (Linux/Mac) or `%LOCALAPPDATA%\tts\` (Windows)
- You can delete this folder to re-download models if needed

### Audio Quality

- Try different voice models - some sound better than others
- Adjust the speed slider for better naturalness
- Longer texts may take a moment to generate

## License

Free and open source - use as you wish!

## Credits

- Uses [Coqui TTS](https://github.com/coqui-ai/TTS) for high-quality neural TTS
- Built with Flask and modern web technologies
