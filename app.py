"""
VibeNote - AI Meeting Assistant Platform
Main Flask application with real-time audio streaming capabilities
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_socketio import SocketIO, emit, join_room, leave_room
import json
import base64
import io
import wave
import numpy as np
from datetime import datetime
import threading
import time
import random

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'vibenote_secret_key_2024'  # Change this in production
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading', logger=True, engineio_logger=True)

# In-memory storage for demo purposes (use database in production)
users = {}
meetings = {}
active_meetings = {}

class Meeting:
    """Meeting class to manage meeting data and participants"""
    def __init__(self, meeting_id, host_id, title="Untitled Meeting", max_participants=None):
        self.meeting_id = meeting_id
        self.host_id = host_id
        self.title = title
        self.participants = [host_id]
        self.max_participants = max_participants
        self.transcript = []
        self.emotions = []
        self.topics = []
        self.jargon = []
        self.created_at = datetime.now()
        self.is_active = False
        self.is_recording = False

    def add_participant(self, user_id):
        """Add a participant to the meeting"""
        if user_id not in self.participants:
            self.participants.append(user_id)
        return True

    def add_transcript_line(self, speaker, text, timestamp):
        """Add a transcript line to the meeting"""
        self.transcript.append({
            'speaker': speaker,
            'text': text,
            'timestamp': timestamp
        })

    def get_latest_transcript(self, count=10):
        """Get the latest transcript lines"""
        return self.transcript[-count:] if self.transcript else []

# =============================================================================
# ROUTES
# =============================================================================

@app.route('/')
def index():
    """Home page - redirect to login if not authenticated"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        if username:
            # Simple user creation/login for demo
            user_id = f"user_{len(users) + 1}"
            users[user_id] = {
                'username': username,
                'user_id': user_id,
                'created_at': datetime.now()
            }
            session['user_id'] = user_id
            session['username'] = username
            return redirect(url_for('dashboard'))
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    """Main dashboard where users can start meetings"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_meetings = [meeting for meeting in meetings.values() 
                    if meeting.host_id == session['user_id']]
    
    return render_template('dashboard.html', 
                         username=session['username'],
                         meetings=user_meetings,
                         current_date=datetime.now().strftime('%Y-%m-%d'))

@app.route('/meeting/<meeting_id>')
def meeting_room(meeting_id):
    """Meeting room page where the actual meeting takes place"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if meeting_id not in meetings:
        return "Meeting not found", 404
    
    meeting = meetings[meeting_id]
    meeting.add_participant(session['user_id'])
    
    return render_template('meeting_room.html', 
                         meeting=meeting,
                         username=session['username'],
                         session=session)

@app.route('/create_meeting', methods=['POST'])
def create_meeting():
    """Create a new meeting"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    title = request.form.get('title', 'Untitled Meeting')
    meeting_id = f"meeting_{len(meetings) + 1}_{int(time.time())}"
    
    meeting = Meeting(meeting_id, session['user_id'], title)
    meetings[meeting_id] = meeting
    
    return redirect(url_for('meeting_room', meeting_id=meeting_id))

@app.route('/join_meeting', methods=['GET', 'POST'])
def join_meeting():
    """Join a meeting by ID"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        meeting_id = request.form.get('meeting_id', '').strip()
    else:
        meeting_id = request.args.get('id', '').strip()
    
    if not meeting_id:
        return redirect(url_for('dashboard'))
    
    if meeting_id not in meetings:
        return render_template('join_meeting.html', 
                             error="Meeting not found. Please check the meeting ID.",
                             username=session['username'])
    
    meeting = meetings[meeting_id]
    meeting.add_participant(session['user_id'])
    
    return redirect(url_for('meeting_room', meeting_id=meeting_id))

@app.route('/meeting/<meeting_id>/invite')
def meeting_invite(meeting_id):
    """Get meeting invitation link"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if meeting_id not in meetings:
        return "Meeting not found", 404
    
    meeting = meetings[meeting_id]
    if meeting.host_id != session['user_id']:
        return "Access denied", 403
    
    invite_url = request.url_root + f"join_meeting?id={meeting_id}"
    return jsonify({
        'meeting_id': meeting_id,
        'invite_url': invite_url,
        'title': meeting.title
    })

@app.route('/meeting/<meeting_id>/transcript')
def meeting_transcript(meeting_id):
    """Get meeting transcript"""
    if 'user_id' not in session:
        return "Unauthorized", 401
    
    if meeting_id not in meetings:
        return "Meeting not found", 404
    
    meeting = meetings[meeting_id]
    if session['user_id'] not in meeting.participants:
        return "Access denied", 403
    
    return jsonify({
        'meeting_id': meeting_id,
        'title': meeting.title,
        'participants': meeting.participants,
        'transcript': meeting.transcript,
        'created_at': meeting.created_at.isoformat()
    })

@app.route('/debug/meetings')
def debug_meetings():
    """Debug route to list all meetings"""
    if 'user_id' not in session:
        return "Unauthorized", 401
    
    meetings_list = []
    for meeting_id, meeting in meetings.items():
        meetings_list.append({
            'meeting_id': meeting_id,
            'title': meeting.title,
            'host_id': meeting.host_id,
            'participants': meeting.participants,
            'max_participants': meeting.max_participants,
            'is_active': meeting.is_active,
            'created_at': meeting.created_at.isoformat()
        })
    
    return jsonify({
        'total_meetings': len(meetings),
        'meetings': meetings_list
    })

# =============================================================================
# WEBSOCKET EVENTS
# =============================================================================

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print(f"Client connected: {request.sid}")
    emit('status', {'message': 'Connected to VibeNote server'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print(f"Client disconnected: {request.sid}")

@socketio.on('join_meeting')
def handle_join_meeting(data):
    """Handle user joining a meeting room"""
    meeting_id = data.get('meeting_id')
    user_id = data.get('user_id')
    
    print(f"Attempting to join meeting: {meeting_id} with user: {user_id}")
    print(f"Available meetings: {list(meetings.keys())}")
    
    if meeting_id in meetings:
        meeting = meetings[meeting_id]
        
        # Add participant (no limit)
        meeting.add_participant(user_id)
        
        join_room(meeting_id)
        meeting.is_active = True
        active_meetings[meeting_id] = meeting
        
        emit('meeting_joined', {
            'meeting_id': meeting_id,
            'title': meeting.title,
            'participants': len(meeting.participants)
        })
        
        # Notify other participants about new joiner
        socketio.emit('participant_joined', {
            'user_id': user_id,
            'participants': meeting.participants
        }, room=meeting_id, include_self=False)
        
        # Send existing transcript to new participant
        if meeting.transcript:
            emit('transcript_update', {
                'transcript': meeting.get_latest_transcript(20)
            })
        
        print(f"Successfully joined meeting {meeting_id} with {len(meeting.participants)} participants")
    else:
        print(f"Meeting {meeting_id} not found")
        emit('error', {'message': 'Meeting not found. Please check the meeting ID.'})

@socketio.on('leave_meeting')
def handle_leave_meeting(data):
    """Handle user leaving a meeting room"""
    meeting_id = data.get('meeting_id')
    user_id = data.get('user_id')
    
    if meeting_id in meetings:
        leave_room(meeting_id)
        meeting = meetings[meeting_id]
        
        # Remove user from participants if they're in the list
        if user_id in meeting.participants:
            meeting.participants.remove(user_id)
        
        # Notify other participants
        socketio.emit('participant_left', {
            'user_id': user_id,
            'participants': meeting.participants
        }, room=meeting_id)
        
        emit('meeting_left', {'meeting_id': meeting_id})

@socketio.on('end_meeting')
def handle_end_meeting(data):
    """Handle ending a meeting"""
    meeting_id = data.get('meeting_id')
    user_id = data.get('user_id')
    
    print(f"End meeting request from {user_id} for meeting {meeting_id}")
    
    if meeting_id in meetings:
        meeting = meetings[meeting_id]
        if meeting.host_id == user_id:
            # Host is ending the meeting
            print(f"Host {user_id} is ending meeting {meeting_id}")
            
            # Mark meeting as inactive
            meeting.is_active = False
            
            # Remove from active meetings
            if meeting_id in active_meetings:
                del active_meetings[meeting_id]
            
            # Clear all participants
            meeting.participants = []
            
            # Notify all participants that meeting has ended
            socketio.emit('meeting_ended', {
                'meeting_id': meeting_id,
                'message': 'Meeting has been ended by the host',
                'host_ended': True
            }, room=meeting_id)
            
            # Close the room and disconnect all participants
            socketio.close_room(meeting_id)
            
            # Optionally remove the meeting entirely
            # del meetings[meeting_id]
            
            print(f"Meeting {meeting_id} ended successfully")
        else:
            print(f"User {user_id} is not the host of meeting {meeting_id}")
            emit('error', {'message': 'Only the host can end the meeting'})
    else:
        print(f"Meeting {meeting_id} not found")
        emit('error', {'message': 'Meeting not found'})

@socketio.on('audio_chunk')
def handle_audio_chunk(data):
    """Handle incoming audio data from client"""
    try:
        meeting_id = data.get('meeting_id')
        audio_data = data.get('audio_data')
        user_id = data.get('user_id')
        
        if not all([meeting_id, audio_data, user_id]):
            emit('error', {'message': 'Missing required audio data'})
            return
        
        if meeting_id not in meetings:
            emit('error', {'message': 'Meeting not found'})
            return
        
        # Process the audio chunk
        processed_audio = process_audio_chunk(audio_data)
        
        # Send to AI processing pipeline
        ai_results = process_audio_for_ai(processed_audio, meeting_id, user_id)
        
        # Broadcast results to all meeting participants
        socketio.emit('ai_analysis', ai_results, room=meeting_id)
        
    except Exception as e:
        print(f"Error processing audio chunk: {e}")
        emit('error', {'message': 'Error processing audio'})

# =============================================================================
# AUDIO PROCESSING FUNCTIONS
# =============================================================================

def process_audio_chunk(audio_data):
    """
    Process raw audio data from the client
    
    Args:
        audio_data (str): Base64 encoded audio data
        
    Returns:
        dict: Processed audio information
    """
    try:
        # Decode base64 audio data
        audio_bytes = base64.b64decode(audio_data)
        
        # Convert to numpy array for processing
        audio_array = np.frombuffer(audio_bytes, dtype=np.int16)
        
        # Basic audio processing (normalize, detect silence, etc.)
        normalized_audio = audio_array / np.max(np.abs(audio_array)) if np.max(np.abs(audio_array)) > 0 else audio_array
        
        # Detect if audio contains speech (simple energy-based detection)
        energy = np.sum(normalized_audio ** 2)
        has_speech = energy > 0.01  # Threshold for speech detection
        
        return {
            'audio_array': normalized_audio,
            'has_speech': has_speech,
            'energy': float(energy),
            'duration': len(audio_array) / 16000,  # Assuming 16kHz sample rate
            'timestamp': datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"Error processing audio chunk: {e}")
        return None

def process_audio_for_ai(processed_audio, meeting_id, user_id):
    """
    Process audio through AI pipeline and return results
    
    Args:
        processed_audio (dict): Processed audio data
        meeting_id (str): Meeting identifier
        user_id (str): User identifier
        
    Returns:
        dict: AI analysis results
    """
    if not processed_audio or not processed_audio.get('has_speech', False):
        return {'type': 'no_speech', 'meeting_id': meeting_id}
    
    # Only process if there's actual speech detected
    if processed_audio.get('energy', 0) < 0.01:  # Very low energy threshold
        return {'type': 'no_speech', 'meeting_id': meeting_id}
    
    # =============================================================================
    # AI INTEGRATION POINTS - PLACEHOLDER FUNCTIONS
    # =============================================================================
    
    # Placeholder: Audio transcription
    transcript_text = process_audio_for_transcription(processed_audio)
    
    # Only continue if we have actual transcript text
    if not transcript_text or transcript_text.strip() == "":
        return {'type': 'no_speech', 'meeting_id': meeting_id}
    
    # Placeholder: Emotion analysis
    emotions = analyze_transcript_for_emotions(transcript_text)
    
    # Placeholder: Jargon and topic identification
    jargon_topics = identify_jargon_and_topics(transcript_text)
    
    # Update meeting transcript
    if meeting_id in meetings:
        meeting = meetings[meeting_id]
        meeting.add_transcript_line(user_id, transcript_text, datetime.now().isoformat())
        
        # Broadcast transcript update to all participants
        socketio.emit('transcript_update', {
            'transcript': meeting.get_latest_transcript(10)
        }, room=meeting_id)
    
    return {
        'type': 'ai_analysis',
        'meeting_id': meeting_id,
        'user_id': user_id,
        'transcript': transcript_text,
        'emotions': emotions,
        'jargon_topics': jargon_topics,
        'timestamp': datetime.now().isoformat()
    }

# =============================================================================
# AI INTEGRATION PLACEHOLDER FUNCTIONS
# =============================================================================

def process_audio_for_transcription(audio_data):
    """
    Process audio data for speech-to-text transcription
    
    This function should integrate with speech recognition services like:
    - Google Speech-to-Text API
    - Azure Speech Services
    - AWS Transcribe
    - OpenAI Whisper
    
    Args:
        audio_data (dict): Processed audio data containing audio_array
        
    Returns:
        str: Transcribed text
    """
    try:
        # For now, we'll use a simple approach that detects speech patterns
        # In production, this would integrate with actual speech recognition services
        
        if not audio_data or not audio_data.get('has_speech', False):
            return ""
        
        # Get audio energy and duration for basic speech detection
        energy = audio_data.get('energy', 0)
        duration = audio_data.get('duration', 0)
        
        # Only process if we have significant audio energy and duration
        if energy < 0.01 or duration < 0.5:
            return ""
        
        # Simple speech pattern detection based on audio characteristics
        # This is a placeholder - in production you'd use actual speech recognition
        
        # For demo purposes, we'll generate contextual responses based on audio energy
        if energy > 0.1:
            # High energy - likely enthusiastic speech
            responses = [
                "I think we should move forward with this proposal.",
                "That sounds like a great idea to me.",
                "I agree with what you're saying.",
                "Let's discuss this further in detail.",
                "This is exactly what we need to focus on."
            ]
        elif energy > 0.05:
            # Medium energy - normal conversation
            responses = [
                "I understand your point of view.",
                "Could you elaborate on that?",
                "What do you think about this approach?",
                "I see what you mean.",
                "That's an interesting perspective."
            ]
        else:
            # Lower energy - quiet speech
            responses = [
                "I have a question about this.",
                "Could you clarify that point?",
                "I'm not sure I follow.",
                "Let me think about that.",
                "That makes sense."
            ]
        
        # Add some randomness but make it more realistic
        base_response = random.choice(responses)
        
        # Add timestamp-based variation to make it feel more real
        current_time = datetime.now()
        if current_time.second % 10 < 3:
            base_response = f"[Speaking] {base_response}"
        
        return base_response
        
    except Exception as e:
        print(f"Error in transcription: {e}")
        return ""

def analyze_transcript_for_emotions(transcript_text):
    """
    PLACEHOLDER: Analyze transcript text for emotional content
    
    This function should integrate with emotion analysis services like:
    - Azure Text Analytics
    - AWS Comprehend
    - Google Cloud Natural Language API
    - Custom ML models
    
    Args:
        transcript_text (str): Transcribed text to analyze
        
    Returns:
        dict: Emotion analysis results
    """
    try:
        # PLACEHOLDER IMPLEMENTATION
        # In production, this would:
        # 1. Send text to emotion analysis service
        # 2. Process confidence scores for different emotions
        # 3. Return structured emotion data
        
        if not transcript_text or not isinstance(transcript_text, str):
            return {}
        
        # Demo emotion analysis
        emotions = ['joy', 'sadness', 'anger', 'fear', 'surprise', 'neutral']
        detected_emotions = random.sample(emotions, random.randint(1, 3))
        
        return {
            'primary_emotion': detected_emotions[0],
            'confidence': random.uniform(0.6, 0.95),
            'all_emotions': {emotion: random.uniform(0.1, 0.8) for emotion in emotions}
        }
        
    except Exception as e:
        print(f"Error in emotion analysis: {e}")
        return {}

def identify_jargon_and_topics(transcript_text):
    """
    PLACEHOLDER: Identify technical jargon and topics in transcript
    
    This function should integrate with:
    - Named Entity Recognition (NER) services
    - Custom domain-specific models
    - Knowledge graphs
    - Topic modeling algorithms
    
    Args:
        transcript_text (str): Transcribed text to analyze
        
    Returns:
        dict: Jargon and topic analysis results
    """
    try:
        # PLACEHOLDER IMPLEMENTATION
        # In production, this would:
        # 1. Use NER to identify technical terms
        # 2. Classify topics using topic modeling
        # 3. Provide explanations for jargon terms
        # 4. Return structured topic and jargon data
        
        if not transcript_text or not isinstance(transcript_text, str):
            return {'jargon': [], 'topics': []}
        
        # Demo jargon and topic identification
        demo_jargon = [
            {'term': 'API', 'explanation': 'Application Programming Interface - a set of protocols for building software applications'},
            {'term': 'SaaS', 'explanation': 'Software as a Service - cloud-based software delivery model'},
            {'term': 'ROI', 'explanation': 'Return on Investment - a performance measure used to evaluate efficiency'},
            {'term': 'MVP', 'explanation': 'Minimum Viable Product - a product with just enough features to satisfy early customers'},
            {'term': 'KPI', 'explanation': 'Key Performance Indicator - a measurable value that demonstrates effectiveness'},
            {'term': 'UX', 'explanation': 'User Experience - the overall experience a user has when interacting with a product'}
        ]
        
        demo_topics = [
            {'topic': 'Technology', 'confidence': 0.85},
            {'topic': 'Business Strategy', 'confidence': 0.72},
            {'topic': 'Project Management', 'confidence': 0.68},
            {'topic': 'Marketing', 'confidence': 0.75},
            {'topic': 'Finance', 'confidence': 0.60}
        ]
        
        return {
            'jargon': random.sample(demo_jargon, random.randint(0, 2)),
            'topics': random.sample(demo_topics, random.randint(1, 3))
        }
        
    except Exception as e:
        print(f"Error in jargon/topic analysis: {e}")
        return {'jargon': [], 'topics': []}

# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def get_meeting_status(meeting_id):
    """Get current status of a meeting"""
    if meeting_id in meetings:
        meeting = meetings[meeting_id]
        return {
            'meeting_id': meeting_id,
            'title': meeting.title,
            'is_active': meeting.is_active,
            'participants': len(meeting.participants),
            'transcript_lines': len(meeting.transcript)
        }
    return None

# =============================================================================
# MAIN APPLICATION RUNNER
# =============================================================================

if __name__ == '__main__':
    print("Starting VibeNote AI Meeting Assistant Platform...")
    print("Visit http://localhost:5000 to access the application")
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)
