# VibeNote - AI Meeting Assistant Platform

A comprehensive Flask-based web application for real-time meeting assistance with AI-powered features including live transcription, emotion analysis, jargon detection, and topic identification.

## 🚀 Features

- **Real-time Audio Streaming**: Capture and stream audio from browser to Flask backend
- **Live Transcription**: Real-time speech-to-text conversion with WebSocket communication
- **Emotion Analysis**: AI-powered sentiment and emotion detection from speech
- **Jargon Detection**: Automatic identification and explanation of technical terms
- **Topic Analysis**: Real-time topic trend identification and categorization
- **Meeting Management**: Create, join, and manage meetings with participant tracking
- **Modern UI**: Responsive, Bootstrap-based interface with real-time updates

## 🏗️ Project Structure

```
VibeNote/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
├── templates/            # HTML templates
│   ├── base.html         # Base template with navigation
│   ├── login.html        # User login page
│   ├── dashboard.html    # Meeting dashboard
│   └── meeting_room.html # Live meeting interface
└── static/               # Static assets
    ├── css/
    │   └── style.css     # Custom styles
    └── js/
        └── main.js       # JavaScript utilities
```

## 🛠️ Installation & Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Modern web browser with microphone access

### Installation Steps

1. **Clone or download the project**
   ```bash
   # If using git
   git clone <repository-url>
   cd VibeNote
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access the application**
   - Open your browser and go to `http://localhost:5000`
   - Allow microphone access when prompted
   - Enter any username to login (demo mode)

## 🎯 Usage Guide

### Getting Started

1. **Login**: Enter any username to access the platform
2. **Create Meeting**: Click "Start New Meeting" on the dashboard
3. **Join Meeting**: Click "Start Audio" in the meeting room
4. **Speak**: The application will capture and process your audio in real-time

### Meeting Features

- **Live Transcript**: See real-time transcription of your speech
- **Emotion Analysis**: View detected emotions and sentiment
- **Jargon Detection**: Get explanations for technical terms
- **Topic Trends**: See identified topics and trends
- **Audio Visualization**: Visual feedback of audio input

## 🔧 Technical Architecture

### Backend (Flask)

- **Flask-SocketIO**: Real-time WebSocket communication
- **Audio Processing**: Base64 audio decoding and processing
- **AI Integration Points**: Placeholder functions for AI services
- **Meeting Management**: In-memory meeting and participant tracking

### Frontend (HTML/CSS/JavaScript)

- **Bootstrap 5**: Responsive UI framework
- **Socket.IO Client**: Real-time communication
- **MediaRecorder API**: Browser audio capture
- **Web Audio API**: Audio visualization and processing

### AI Integration Points

The application includes placeholder functions for AI services:

```python
def process_audio_for_transcription(audio_data):
    # Integrate with: Google Speech-to-Text, Azure Speech, AWS Transcribe, OpenAI Whisper

def analyze_transcript_for_emotions(transcript_text):
    # Integrate with: Azure Text Analytics, AWS Comprehend, Google Cloud NL API

def identify_jargon_and_topics(transcript_text):
    # Integrate with: NER services, custom ML models, knowledge graphs
```

## 🔌 API Endpoints

### Web Routes
- `GET /` - Home page (redirects to dashboard)
- `GET /login` - Login page
- `POST /login` - User authentication
- `GET /dashboard` - Meeting dashboard
- `GET /meeting/<id>` - Meeting room
- `POST /create_meeting` - Create new meeting
- `GET /logout` - User logout

### WebSocket Events
- `connect` - Client connection
- `disconnect` - Client disconnection
- `join_meeting` - Join meeting room
- `leave_meeting` - Leave meeting room
- `audio_chunk` - Send audio data
- `transcript_update` - Receive transcript updates
- `ai_analysis` - Receive AI analysis results

## 🎨 Customization

### Adding AI Services

1. **Speech-to-Text**: Replace `process_audio_for_transcription()` with your preferred service
2. **Emotion Analysis**: Update `analyze_transcript_for_emotions()` with your emotion detection model
3. **Jargon Detection**: Modify `identify_jargon_and_topics()` with your NER or topic modeling service

### UI Customization

- **Styling**: Modify `static/css/style.css` for custom themes
- **Layout**: Update HTML templates in `templates/` directory
- **Functionality**: Extend JavaScript in `static/js/main.js`

## 🚨 Security Considerations

- **Production Setup**: Change the secret key in `app.py`
- **Database**: Replace in-memory storage with a proper database
- **Authentication**: Implement proper user authentication and authorization
- **HTTPS**: Use HTTPS in production for secure audio transmission
- **CORS**: Configure CORS settings for production deployment

## 🐛 Troubleshooting

### Common Issues

1. **Microphone Access Denied**
   - Ensure browser has microphone permissions
   - Check if microphone is being used by another application

2. **Audio Not Recording**
   - Verify browser supports MediaRecorder API
   - Check console for JavaScript errors

3. **WebSocket Connection Failed**
   - Ensure Flask-SocketIO is properly installed
   - Check firewall settings

4. **Dependencies Issues**
   - Ensure all packages in `requirements.txt` are installed
   - Use Python 3.8+ for compatibility

### Browser Compatibility

- **Chrome**: Full support
- **Firefox**: Full support
- **Safari**: Limited support (may need polyfills)
- **Edge**: Full support

## 📝 Development Notes

### Adding New Features

1. **Backend**: Add new routes in `app.py` or create separate modules
2. **Frontend**: Update templates and add JavaScript functionality
3. **WebSocket**: Add new events for real-time features
4. **AI Integration**: Replace placeholder functions with actual AI services

### Testing

- Test audio capture in different browsers
- Verify WebSocket communication stability
- Test meeting creation and joining functionality
- Validate AI integration points

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section
2. Review browser console for errors
3. Ensure all dependencies are installed
4. Verify microphone permissions

---

**VibeNote** - Empowering meetings with AI assistance 🎤✨
