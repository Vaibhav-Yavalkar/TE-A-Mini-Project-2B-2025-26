#!/usr/bin/env python3
"""
Test script for Voice Command Processor
Tests all command patterns and responses
"""

import logging
from voice_command_processor import VoiceCommandProcessor

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s'
)

def test_voice_commands():
    """Test all voice commands"""
    
    processor = VoiceCommandProcessor()
    
    # Test cases: (command, should_succeed)
    test_cases = [
        # Web Browser
        ("open google", True),
        ("search python tutorial", True),
        ("open youtube", True),
        ("search song imagine", True),
        ("play song beatles", True),
        
        # Social Media
        ("open twitter", True),
        ("open facebook", True),
        ("open linkedin", True),
        ("open reddit", True),
        
        # Developer
        ("open github", True),
        ("open stackoverflow", True),
        
        # Email
        ("open gmail", True),
        
        # Wikipedia
        ("tell me about python", True),
        ("who is elon musk", True),
        ("what is machine learning", True),
        
        # Time/Date
        ("what time is it", True),
        ("what date is it", True),
        
        # System
        ("system info", True),
        ("python version", True),
        ("docker status", True),
        
        # Math
        ("calculate 10 plus 5", True),
        
        # Help
        ("help", True),
        
        # Close
        ("close browser", True),
        
        # Invalid
        ("hello world", False),
        ("random gibberish", False),
    ]
    
    print("=" * 70)
    print("🧪 VOICE COMMAND PROCESSOR - TEST SUITE")
    print("=" * 70)
    
    passed = 0
    failed = 0
    
    for command, should_succeed in test_cases:
        success, response = processor.process_command(command)
        
        if should_succeed:
            if success:
                status = "✅ PASS"
                passed += 1
            else:
                status = "❌ FAIL"
                failed += 1
        else:
            if not success:
                status = "✅ PASS (correctly rejected)"
                passed += 1
            else:
                status = "⚠️ UNEXPECTED (should have failed)"
                failed += 1
        
        print(f"\n{status}")
        print(f"Command: {command}")
        print(f"Response: {response}")
    
    print("\n" + "=" * 70)
    print(f"📊 RESULTS: {passed} passed, {failed} failed")
    print(f"Success Rate: {passed}/{len(test_cases)} ({100*passed//len(test_cases)}%)")
    print("=" * 70)
    
    return failed == 0


def test_command_list():
    """Test getting available commands"""
    
    processor = VoiceCommandProcessor()
    commands = processor.get_commands_list()
    
    print("\n" + "=" * 70)
    print("📋 AVAILABLE COMMANDS LIST")
    print("=" * 70)
    print(f"\nTotal commands: {len(commands)}\n")
    
    for i, cmd in enumerate(commands, 1):
        print(f"{i:2}. {cmd}")
    
    print("\n" + "=" * 70)


def test_help_system():
    """Test help system"""
    
    processor = VoiceCommandProcessor()
    
    print("\n" + "=" * 70)
    print("❓ HELP SYSTEM TEST")
    print("=" * 70)
    
    success, response = processor.process_command("help")
    
    if success:
        print("\n✅ Help command works\n")
        print(response)
    else:
        print("❌ Help command failed")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    import sys
    
    print("\n🚀 STARTING VOICE COMMAND PROCESSOR TESTS\n")
    
    # Run test suite
    all_pass = test_voice_commands()
    
    # Show command list
    test_command_list()
    
    # Test help system
    test_help_system()
    
    # Summary
    print("\n" + "=" * 70)
    if all_pass:
        print("✅ ALL TESTS PASSED - Voice Command Processor is ready!")
    else:
        print("⚠️ Some tests failed - Check the output above")
    print("=" * 70)
    print("\n🎙️ You can now run: python main.py")
    print("   And click '🎙️ Voice Assistant' button to test with voice!\n")
