#!/usr/bin/env python3
"""
Test script to verify VibeNote application works correctly
"""

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    try:
        import flask
        print("✅ Flask imported successfully")
    except ImportError as e:
        print(f"❌ Flask import failed: {e}")
        return False
    
    try:
        import flask_socketio
        print("✅ Flask-SocketIO imported successfully")
    except ImportError as e:
        print(f"❌ Flask-SocketIO import failed: {e}")
        return False
    
    try:
        import numpy
        print("✅ NumPy imported successfully")
    except ImportError as e:
        print(f"❌ NumPy import failed: {e}")
        return False
    
    return True

def test_app_creation():
    """Test if the Flask app can be created"""
    print("\nTesting app creation...")
    
    try:
        from app import app
        print("✅ VibeNote app imported successfully")
        
        # Test if app has required attributes
        if hasattr(app, 'config'):
            print("✅ App has config")
        else:
            print("❌ App missing config")
            return False
            
        if hasattr(app, 'route'):
            print("✅ App has route decorator")
        else:
            print("❌ App missing route decorator")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ App creation failed: {e}")
        return False

def test_templates():
    """Test if templates can be loaded"""
    print("\nTesting templates...")
    
    try:
        from app import app
        
        with app.test_client() as client:
            # Test login page
            response = client.get('/login')
            if response.status_code == 200:
                print("✅ Login page loads successfully")
            else:
                print(f"❌ Login page failed: {response.status_code}")
                return False
                
        return True
        
    except Exception as e:
        print(f"❌ Template test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 VibeNote Application Test Suite")
    print("=" * 60)
    
    all_passed = True
    
    # Test imports
    if not test_imports():
        all_passed = False
    
    # Test app creation
    if not test_app_creation():
        all_passed = False
    
    # Test templates
    if not test_templates():
        all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 All tests passed! VibeNote is ready to run.")
        print("\nTo start the application:")
        print("   python app.py")
        print("\nOr use the launcher:")
        print("   python run.py")
    else:
        print("❌ Some tests failed. Please check the errors above.")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
