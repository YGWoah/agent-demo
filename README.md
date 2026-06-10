```bash
source .venv/bin/activate
pip install -r requirements.txt
.venv/bin/python src/demo.py

```

## Interactive CLI

Start the app once, then type questions:

```bash
.venv/bin/python src/demo.py
```

Commands:

- `/help`: show commands
- `/clear`: reset conversation context
- `/exit` or `/quit`: close the app

One-shot mode still works:

```bash
.venv/bin/python src/demo.py "What files are in the workspace? Use the available tools."
```

Tool names are printed by default whenever the agent runs a tool.

## Step 4: Permission Layer

Safe tools run automatically:

- `list_files`
- `read_file`
- `search_files`

Risky tools require user approval:

- `write_file`
- `edit_file`
- `run_command`

When Gemini requests a risky tool, the CLI prints the tool name and arguments, then asks:

```bash
Approve? [y/N]
```

## Step 3: Agent Loop and Context Management

```bash
.venv/bin/python src/demo.py "What files are in the workspace? Use the available tools."     
```
