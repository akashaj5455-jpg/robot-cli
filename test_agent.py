import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add current dir to sys.path to import agent
sys.path.append(os.getcwd())

from agent import RobotAgent

class TestRobotAgent(unittest.TestCase):
    @patch('agent.LLMClient')
    def test_find_pdfs(self, MockLLMClient):
        # Setup mock
        mock_llm_instance = MockLLMClient.return_value
        # Mock response from LLM
        mock_llm_instance.chat_completion.return_value = """
Here is the code:
```python
print("Found: dummy.pdf")
```
"""
        
        agent = RobotAgent()
        # We mock the internal llm client which is set in __init__
        agent.llm = mock_llm_instance
        
        result = agent.process_command("Find all pdfs")
        
        self.assertIn("Found: dummy.pdf", result)

if __name__ == '__main__':
    unittest.main()
