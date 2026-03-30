# AI Code Review Assistant

AI Code Review Assistant is a small LangChain project that reviews Python code with a local Ollama model.

The workflow combines:

- a short explanation of what the code does
- a basic structured security scan
- a final review that changes tone depending on whether the code appears safe or unsafe

The original prototype is kept in `automated_code_review.ipynb`. The main runnable entrypoint is `main.py`.

## How it works

1. Accept Python code from a file or inline text.
2. Generate a one-sentence explanation of the code.
3. Run a structured security scan.
4. Route the result to one of two review paths:
   - constructive review for safe code
   - professional security warning for unsafe code
5. Return the result as text or JSON.

## Tech stack

- Python
- LangChain
- Ollama
- Jupyter Notebook

## Project structure

```text
.
|-- automated_code_review.ipynb
|-- main.py
|-- README.md
|-- requirements.txt
|-- samples/
|   |-- safe_example.py
|   `-- unsafe_example.py
`-- src/
    |-- __init__.py
    `-- ai_code_review_assistant.py
```

## Setup

```bash
pip install -r requirements.txt
```

Make sure [Ollama](https://ollama.com/) is installed and the model is available locally:

```bash
ollama pull llama3.1
```

## Run

Review a file:

```bash
python main.py --code-file samples/safe_example.py
```

Review inline code:

```bash
python main.py --code-text "import pandas as pd; print(pd.read_csv('data.csv').head())"
```

Get JSON output:

```bash
python main.py --code-file samples/unsafe_example.py --json
```

## Example output shape

```json
{
  "code": "import pandas as pd\n...",
  "explanation": "This code loads a CSV file and prints the first few rows.",
  "line_count": 3,
  "security_scan": {
    "is_safe": true,
    "severity": "low",
    "risk_reason": "None"
  },
  "review": "Short review text here."
}
```

## Notes

- The project uses a local Ollama model.
- The default model is `llama3.1`.
- This is a learning project, not a production security scanner.

## Possible improvements

- support more languages than Python
- expose the review flow in a small web UI
- add tests for the CLI and routing logic
- compare results across multiple local models
