import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.utils import ThinkingStripper

def test_stripper():
    stripper = ThinkingStripper()
    
    # Test case 1: No think blocks
    assert stripper.process("Hello world!") == "Hello world!"
    
    # Test case 2: Simple think block in one chunk
    stripper = ThinkingStripper()
    assert stripper.process("<think>thinking</think>Hello!") == "Hello!"
    
    # Test case 3: Split start tag
    stripper = ThinkingStripper()
    assert stripper.process("Hi <thi") == "Hi "
    assert stripper.process("nk>hidden</think>show") == "show"
    
    # Test case 4: Split content and end tag
    stripper = ThinkingStripper()
    assert stripper.process("<think>inside") == ""
    assert stripper.process(" still inside </thi") == ""
    assert stripper.process("nk>outside") == "outside"
    
    # Test case 5: Multiple blocks
    stripper = ThinkingStripper()
    assert stripper.process("<think>a</think>b<think>c</think>d") == "bd"

    # Test case 6: Partial tag at end of message (should stay in buffer)
    stripper = ThinkingStripper()
    assert stripper.process("Start <thin") == "Start "
    # Combined: "Start <think>mid</think> End"
    # Content "mid" is inside think block, so it should be stripped.
    assert stripper.process("k>mid</think> End") == " End"

    # Test case 7: <thinking> tag support
    stripper = ThinkingStripper()
    assert stripper.process("Hello <thinking>thought</thinking> World") == "Hello  World"
    
    # Test case 8: <thinking> split tag
    stripper = ThinkingStripper()
    assert stripper.process("Data <think") == "Data "
    # Should wait because it could be <thinking>
    assert stripper.process("ing>secret</thinking>Done") == "Done"

    print("All tests passed!")

if __name__ == "__main__":
    test_stripper()
