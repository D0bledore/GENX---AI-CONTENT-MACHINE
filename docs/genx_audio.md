# genx_audio.py

Generates a voiceover MP3 using ElevenLabs from a text script file.

---

## Input — Script File (`--script`)

The script to be spoken is read from a `.txt` file in the `copy/` folder.

**Default file:** `copy/genx_01.txt`

**To use a different file:**
```bash
python3 scripts/genx_audio.py --script copy/genx_02.txt
```

### Script file rules
- Plain text file (`.txt`)
- Write one line or one sentence per line
- Encoding: UTF-8 (required for Arabic/Darija)
- Place all script files in the `copy/` folder
- Naming convention: `genx_01.txt`, `genx_02.txt`, etc.

**Example — `copy/genx_01.txt`:**
```
الفراشة...
مجتمع ديالنا، ديال جيل اللي عاش الأصالة.
الرياضة، الموسيقى، والتعليم...
كل شي اللي كبرنا عليه.
انضم لينا. الفراشة، مجتمعك المغربي.
```

---

## Output — Audio Filename

Output files are saved to the `audio/` folder with an auto-generated filename:

```
DD-MM-WORD.mp3
```

| Part | Description | Example |
|------|-------------|---------|
| `DD` | Day of the month | `31` |
| `MM` | Month number | `03` |
| `WORD` | Random word from a 30-word list | `oasis` |

**Example output filenames:**
```
audio/31-03-oasis.mp3
audio/31-03-cedar.mp3
audio/01-04-velvet.mp3
```

The random word ensures multiple runs on the same day do not overwrite each other.

### Word list (30 words)
```
amber, cedar, dune, ember, falcon, grove, haven, indigo, jasper, kite,
lemon, maple, nectar, oasis, prism, quartz, raven, sage, terra, umbra,
velvet, walnut, xenon, yarrow, zenith, basalt, cobalt, drift, flint, gust
```

---

## All Commands

```bash
# Generate voiceover using default script (copy/genx_01.txt)
python3 scripts/genx_audio.py

# Generate voiceover using a specific script file
python3 scripts/genx_audio.py --script copy/genx_02.txt

# List available ElevenLabs voices
python3 scripts/genx_audio.py --list-voices
```

---

## Requirements

- `ELEVENLABS_API_KEY` set in `.env`
- Python packages: `requests`, `python-dotenv`
