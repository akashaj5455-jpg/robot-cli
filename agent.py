import re
import sys
import io
import contextlib
import os
import shutil
import glob
from llm_client import LLMClient

class RobotAgent:
    def __init__(self):
        self.llm = LLMClient()
        self.system_prompt = r"""You are a Python Programming Robot utilizing the OpenRouter API.
Your task is to generate Python code to fulfill a user's request regarding their local file system on Windows.

RULES:
1. Return ONLY valid Python code inside a single markdown code block (```python ... ```).
2. Do not explain your code.
3. The code must be self-contained and runnable. Import ALL used modules (os, shutil, glob, pathlib, etc.).
4. Assume you are already in the correct directory unless specified otherwise.
5. For Windows paths, ALWAYS use raw strings (r"C:\Path") or `pathlib.Path` objects to avoid backslash escaping issues.
6. When asking to find files, print the absolute path of each file found.
7. Be extremely careful with destructive operations (delete, move).
8. If the user asks to "put all pdfs in one folder", ensure you handle potential filename collisions or identical names.
9. Verify paths exist before operations when possible.
10. Use 'utf-8' encoding when opening text files to avoid UnicodeDecodeError.
11. Output meaningful print statements so the user knows what happened.

Example Request: "Find all text files in C:/Users/Documents"
Example Output:
```python
import glob
import os

target_dir = r"C:/Users/Documents"
# Use glob to find recursive if needed, or just listdir
files = glob.glob(os.path.join(target_dir, "*.txt"))
for f in files:
    print(f"Found: {os.path.abspath(f)}")
if not files:
    print("No text files found.")
```
"""

    def process_command(self, user_input: str):
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_input}
        ]
        
        response = self.llm.chat_completion(messages)
        
        # Extract code block
        code_match = re.search(r"```python(.*?)```", response, re.DOTALL)
        if code_match:
            code = code_match.group(1).strip()
            return self.execute_code(code)
        else:
            return f"Could not interpret instructions to generate code. LLM Response:\n{response}"

    def execute_code(self, code: str):
        print(">> Executing generated code...")
        # Capture stdout to return it
        f = io.StringIO()
        try:
            with contextlib.redirect_stdout(f):
                # We execute in a relatively open scope but one could restrict this
                exec(code, {"__name__": "__main__"})
            return f.getvalue()
        except SyntaxError as e:
            return f"❌ Syntax Error in generated code: {e}\n\nCode was:\n{code}"
        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            return f"❌ Error executing code: {e}\n\nTraceback:\n{tb}\n\nCode was:\n{code}"
