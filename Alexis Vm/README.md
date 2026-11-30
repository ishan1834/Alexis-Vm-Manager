# Alexis — Memory Systems Laboratory

A local Streamlit sandbox for learning contiguous memory allocation. The simulator does **not** alter real RAM.

## Setup (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

Optional Groq speech transcription:

```powershell
python -m pip install -r requirements-voice.txt
$env:GROQ_API_KEY="your-key-here"
```

Never commit or share your API key. Alexis records a short microphone clip on button press and transcribes it using `whisper-large-v3-turbo`; it does not currently have wake-word listening or TTS.

## Pages
- Command Center: metrics, memory map, pressure indicator
- Memory Lab: arbitrary-sized allocations, release, compaction, typed commands
- Scenario Explorer: guided presets
- Algorithm Arena: identical workload comparisons
- Stress Lab: reproducible seeded synthetic workload
- Fragmentation Lab
- Alexis Assistant: command input and optional push-to-record transcription
- Diagnostics: executable engine checks
- Event Log

## Commands
`allocate 50 for alpha`, `allocate beta 275`, `free alpha`, `compact memory`, `show status`, `show fragmentation`, `show largest free block`, `reset memory`, `help`

## Tests
```powershell
python -m unittest discover -s tests -v
```
