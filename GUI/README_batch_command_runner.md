# Batch Command Runner

Run the UI from the repository root:

```bash
python GUI/batch_command_runner.py
```

To run every configured batch without opening the UI, use
`run_all_command_batches.command`. On macOS, make it executable once and
double-click it in Finder. On Ubuntu, make it executable once, then double-click
it in your file manager (choose **Run** if prompted):

```bash
chmod +x GUI/run_all_command_batches.command
```

It uses the same `COMMAND_BATCHES` configuration and stops at the first failed
command.

`run_echo_and_list_examples.command` is a plain Bash example which runs its
`echo` and `ls` commands directly, without Python.

The same example is also available as `run_echo_and_list_examples.sh`. Run it
from the `GUI` folder with `./run_echo_and_list_examples.sh`.

Click one of the three buttons to run its commands in sequence. Only one batch can run at a time, and its live output appears in the window. A failing command stops the rest of that batch.

Edit `COMMAND_BATCHES` at the top of `batch_command_runner.py` to use your commands. Each command is a list of arguments:

```python
"Run daily import": [
    ["python", "scripts/download.py", "--source", "sales"],
    ["python", "scripts/process.py"],
]
```

For a command that needs shell operators such as `|`, `>`, or `&&`, put that logic in a `.sh`/`.bat` script and use the script as the command. This keeps the launcher safer and works consistently with command arguments.
