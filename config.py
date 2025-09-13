"""
VibeNote Configuration Settings
"""

import os

class Config:
    """Base configuration class"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'vibenote_secret_key_2024_dev'
    SOCKETIO_ASYNC_MODE = 'eventlet'
    
    # Audio processing settings
    AUDIO_SAMPLE_RATE = 16000
    AUDIO_CHUNK_SIZE = 1000  # milliseconds
    MAX_AUDIO_DURATION = 300  # seconds
    
    # Meeting settings
    MAX_MEETING_DURATION = 3600  # 1 hour
    MAX_PARTICIPANTS = 50
    
    # AI processing settings
    TRANSCRIPTION_LANGUAGE = 'en-US'
    EMOTION_CONFIDENCE_THRESHOLD = 0.6
    JARGON_CONFIDENCE_THRESHOLD = 0.7
    
    # Database settings (for future use)
    DATABASE_URL = os.environ.get('DATABASE_URL') or 'sqlite:///vibenote.db'
    
    # Redis settings (for production scaling)
    REDIS_URL = os.environ.get('REDIS_URL') or 'redis://localhost:6379/0'

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'change_this_in_production'

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    WTF_CSRF_ENABLED = False

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
