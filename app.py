from flask import Flask, render_template, request, jsonify, send_file
from TTS.api import TTS
from gtts import gTTS
import os
import tempfile
import threading
import time

app = Flask(__name__)

# Global TTS instance
tts_engine = None
current_audio_process = None
stop_flag = threading.Event()

# Available high-quality TTS voices
AVAILABLE_VOICES = [
    {"id": "tts_models/en/ljspeech/tacotron2-DDC", "name": "English - Tacotron2 (High Quality)", "language": "en", "type": "coqui"},
    {"id": "tts_models/en/ljspeech/glow-tts", "name": "English - Glow-TTS (Fast & Natural)", "language": "en", "type": "coqui"},
    {"id": "tts_models/en/ljspeech/speedy-speech", "name": "English - Speedy Speech (Very Fast)", "language": "en", "type": "coqui"},
    {"id": "tts_models/en/vctk/vits", "name": "English - VITS (Multi-Voice)", "language": "en", "type": "coqui"},
    {"id": "tts_models/en/ek1/tacotron2", "name": "English - Tacotron2 (Alternative)", "language": "en", "type": "coqui"},
    {"id": "gtts-ru", "name": "Russian - Google TTS (Online)", "language": "ru", "type": "gtts"},
    {"id": "gtts-uk", "name": "Ukrainian - Google TTS (Online)", "language": "uk", "type": "gtts"},
]

def init_tts():
    """Initialize the TTS engine with a default model"""
    global tts_engine
    if tts_engine is None:
        try:
            print("Loading TTS model (this may take a minute on first run)...")
            # Use a fast, high-quality model by default
            model_name = "tts_models/en/ljspeech/glow-tts"
            tts_engine = TTS(model_name=model_name, progress_bar=False)
            print(f"TTS model loaded: {model_name}")
        except Exception as e:
            print(f"Error loading TTS: {e}")
            print("Falling back to basic model...")
            try:
                tts_engine = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC", progress_bar=False)
            except Exception as e2:
                print(f"Failed to load fallback model: {e2}")
                raise
    return tts_engine

@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')

@app.route('/api/voices', methods=['GET'])
def get_voices():
    """Get available voices"""
    try:
        return jsonify({'voices': AVAILABLE_VOICES})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/speak', methods=['POST'])
def speak():
    """Convert text to speech and return audio file"""
    try:
        data = request.json
        text = data.get('text', '')
        voice_id = data.get('voice_id', 0)
        speed = data.get('speed', 1.0)  # 0.5 to 2.0

        if not text:
            return jsonify({'error': 'No text provided'}), 400

        # Get voice configuration
        if 0 <= voice_id < len(AVAILABLE_VOICES):
            voice_config = AVAILABLE_VOICES[voice_id]
        else:
            voice_config = AVAILABLE_VOICES[0]

        model_name = voice_config['id']
        voice_type = voice_config['type']
        language = voice_config['language']

        # Create temporary file for audio
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav' if voice_type == 'coqui' else '.mp3')
        temp_path = temp_file.name
        temp_file.close()

        # Generate speech based on voice type
        try:
            if voice_type == 'gtts':
                # Use Google TTS
                tts = gTTS(text=text, lang=language, slow=(speed < 0.8))
                tts.save(temp_path)
            else:
                # Use Coqui TTS
                tts = TTS(model_name=model_name, progress_bar=False)
                tts.tts_to_file(text=text, file_path=temp_path, speed=speed)
        except Exception as e:
            os.unlink(temp_path)
            return jsonify({'error': f'Failed to generate speech: {str(e)}'}), 500
        
        # Return the audio file
        mimetype = 'audio/mpeg' if voice_type == 'gtts' else 'audio/wav'
        download_name = 'speech.mp3' if voice_type == 'gtts' else 'speech.wav'
        return send_file(
            temp_path,
            mimetype=mimetype,
            as_attachment=False,
            download_name=download_name
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/preview', methods=['POST'])
def preview():
    """Generate audio for preview (returns audio URL)"""
    try:
        data = request.json
        text = data.get('text', '')
        voice_id = data.get('voice_id', 0)
        speed = data.get('speed', 1.0)

        if not text:
            return jsonify({'error': 'No text provided'}), 400

        # Get voice configuration
        if 0 <= voice_id < len(AVAILABLE_VOICES):
            voice_config = AVAILABLE_VOICES[voice_id]
        else:
            voice_config = AVAILABLE_VOICES[0]

        model_name = voice_config['id']
        voice_type = voice_config['type']
        language = voice_config['language']

        # Create temporary file for audio
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav' if voice_type == 'coqui' else '.mp3')
        temp_path = temp_file.name
        temp_file.close()

        # Generate speech based on voice type
        try:
            if voice_type == 'gtts':
                # Use Google TTS
                tts = gTTS(text=text, lang=language, slow=(speed < 0.8))
                tts.save(temp_path)
            else:
                # Use Coqui TTS
                tts = TTS(model_name=model_name, progress_bar=False)
                tts.tts_to_file(text=text, file_path=temp_path, speed=speed)
        except Exception as e:
            os.unlink(temp_path)
            return jsonify({'error': f'Failed to generate speech: {str(e)}'}), 500

        # Return the audio file path (will be served as static)
        mimetype = 'audio/mpeg' if voice_type == 'gtts' else 'audio/wav'
        return send_file(
            temp_path,
            mimetype=mimetype,
            as_attachment=False
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stop', methods=['POST'])
def stop():
    """Stop current audio playback"""
    global stop_flag
    stop_flag.set()
    return jsonify({'status': 'stopped'})

if __name__ == '__main__':
    # Check if running in virtual environment
    import sys
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  WARNING: Not running in a virtual environment!")
        print("Please use the virtual environment:")
        print("  source venv/bin/activate")
        print("  python app.py")
        print("\nOr use the run script:")
        print("  ./run.sh")
        print("\nAttempting to continue anyway...\n")
    
    # Initialize TTS on startup
    try:
        print("Initializing Speaker app...")
        print("Note: First run will download TTS models (~100-500MB). This is a one-time download.")
        init_tts()
        print("Speaker app starting...")
        print("Open http://localhost:5000 in your browser")
        app.run(debug=True, port=5000)
    except ImportError as e:
        if "bangla" in str(e) or "bool | None" in str(e):
            print("\n❌ ERROR: Python version compatibility issue detected!")
            print("The TTS library requires Python 3.10+ or a properly configured virtual environment.")
            print("\nSolution: Use the virtual environment:")
            print("  source venv/bin/activate")
            print("  python app.py")
            print("\nOr use the run script:")
            print("  ./run.sh")
        else:
            print(f"\n❌ Import error: {e}")
            print("Make sure all dependencies are installed:")
            print("  source venv/bin/activate")
            print("  pip install -r requirements.txt")
        raise
    except Exception as e:
        print(f"Error initializing TTS engine: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure you have internet connection for first-time model download")
        print("2. Check that TTS library is installed: pip install TTS")
        print("3. Models will be cached locally after first download")
        print("4. Use the virtual environment: source venv/bin/activate")
        raise