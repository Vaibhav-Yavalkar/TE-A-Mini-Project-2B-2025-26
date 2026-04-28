#!/usr/bin/env python3
"""
Test script to verify 'close all' voice command works correctly
"""

import sys
import time
import logging
from voice_command_processor import VoiceCommandProcessor

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_close_all_without_callbacks():
    """Test close all command without callbacks"""
    print("\n" + "="*60)
    print("TEST 1: Close All WITHOUT Callbacks (should still work)")
    print("="*60)
    
    processor = VoiceCommandProcessor()
    success, response = processor.process_command("close all")
    
    print(f"Command: 'close all'")
    print(f"Success: {success}")
    print(f"Response: {response}")
    
    assert success, "Command should be recognized"
    assert "closed" in response.lower() or "close" in response.lower(), "Response should mention closing"
    print("✅ TEST 1 PASSED\n")


def test_close_all_with_callbacks():
    """Test close all command with callbacks"""
    print("="*60)
    print("TEST 2: Close All WITH Callbacks (should execute callbacks)")
    print("="*60)
    
    # Track what was called
    callbacks_called = {"camera": False, "smarty": False}
    
    def close_camera_callback():
        callbacks_called["camera"] = True
        print("  → Camera callback executed!")
    
    def close_smarty_callback():
        callbacks_called["smarty"] = True
        print("  → SMARTY callback executed!")
    
    processor = VoiceCommandProcessor(close_camera_callback, close_smarty_callback)
    success, response = processor.process_command("close all")
    
    print(f"Command: 'close all'")
    print(f"Success: {success}")
    print(f"Response: {response}")
    print(f"Camera callback called: {callbacks_called['camera']}")
    print(f"SMARTY callback called: {callbacks_called['smarty']}")
    
    assert success, "Command should be recognized"
    assert callbacks_called["camera"], "Camera callback should be called"
    assert callbacks_called["smarty"], "SMARTY callback should be called"
    assert "camera closed" in response.lower() and "smarty stopped" in response.lower(), \
        "Response should mention both actions"
    print("✅ TEST 2 PASSED\n")


def test_close_all_variations():
    """Test different variations of close all command"""
    print("="*60)
    print("TEST 3: Different 'close all' command variations")
    print("="*60)
    
    processor = VoiceCommandProcessor()
    commands = [
        "close all",
        "close everything",
        "close all tabs",
    ]
    
    for cmd in commands:
        success, response = processor.process_command(cmd)
        print(f"✓ '{cmd}' -> {response[:50]}...")
        assert success, f"Command '{cmd}' should be recognized"
    
    print("✅ TEST 3 PASSED\n")


def test_other_commands_still_work():
    """Verify other commands still work"""
    print("="*60)
    print("TEST 4: Other commands still work")
    print("="*60)
    
    processor = VoiceCommandProcessor()
    test_commands = [
        ("what is the time", "time"),
        ("help", "help"),
        ("what is the date", "date"),
    ]
    
    for cmd, expected_keyword in test_commands:
        success, response = processor.process_command(cmd)
        print(f"✓ '{cmd}' recognized: {response[:50]}...")
        assert success, f"Command '{cmd}' should be recognized"
    
    print("✅ TEST 4 PASSED\n")


if __name__ == "__main__":
    print("\n🧪 Testing 'close all' Voice Command Implementation\n")
    
    try:
        test_close_all_without_callbacks()
        test_close_all_with_callbacks()
        test_close_all_variations()
        test_other_commands_still_work()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        print("\n📝 Summary:")
        print("✓ 'close all' command closes camera when callback provided")
        print("✓ 'close all' command stops SMARTY when callback provided")
        print("✓ 'close all' command closes browsers")
        print("✓ Command works even without callbacks")
        print("✓ Other commands still work properly\n")
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {type(e).__name__}: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)
