# Talk Python FM Podcast Downloader

A powerful command-line tool to download podcast episodes from [Talk Python FM](https://talkpython.fm/). Features progress bars, interactive menus, and flexible episode selection options.

## 🚀 Features

- 🚀 **Progress bars** for each download with file size and speed indicators
- 📁 **Smart duplicate detection** - skips already downloaded files
- 🎯 **Flexible episode selection** - ranges, latest episodes, or interactive mode
- 📝 **Detailed failure reporting** - shows which episodes failed and why
- 🔧 **Professional filename format** - `Episode_XXX_Episode_Title.mp3`
- 💻 **CLI and interactive modes** - suitable for automation and manual use
- 🛡️ **Robust error handling** - graceful handling of network issues
- 🌐 **Web scraping** with requests and regex for reliable episode extraction

## 🔍 Popular Keywords

Python podcast downloader, Talk Python FM download, MP3 downloader CLI, audio scraping tool, Python CLI tool, podcast automation, episode downloader with progress bars

## Installation

1. Clone or download the `talkpython_downloader.py` script
2. Install required dependencies:

```bash
pip install requests tqdm
```

## Usage

### Command Line Options

```bash
# Interactive mode (recommended for beginners)
python talkpython_downloader.py --interactive
python talkpython_downloader.py -i

# Download first 10 episodes
python talkpython_downloader.py --range 10

# Download episodes 5-15
python talkpython_downloader.py --range 5-15

# Download latest 5 episodes
python talkpython_downloader.py --latest 5

# Download to custom directory
python talkpython_downloader.py --dir my_podcasts --max 20

# Download all episodes (use with caution!)
python talkpython_downloader.py
```

### Interactive Mode

Run `python talkpython_downloader.py -i` for a user-friendly menu:

```
==================================================
TALK PYTHON FM PODCAST DOWNLOADER
==================================================
1. Download first 5 episodes (for testing)
2. Download first 10 episodes
3. Download first 25 episodes
4. Download custom range (e.g., 1-20)
5. Download all episodes
6. Download latest N episodes
0. Exit
==================================================
```

### Command Line Arguments

| Argument | Short | Description | Example |
|----------|-------|-------------|---------|
| `--dir` | `-d` | Download directory | `--dir my_podcasts` |
| `--max` | `-m` | Maximum episodes (newest first) | `--max 10` |
| `--range` | `-r` | Episode range or count | `--range 5-15` or `--range 10` |
| `--latest` | `-l` | Latest N episodes | `--latest 5` |
| `--interactive` | `-i` | Interactive menu mode | `-i` |

## Output

### Progress Bar
Each download shows a real-time progress bar:
```
Episode_537_Datastar__Modern_web_dev,_simplified.mp3: 100%|██████████| 73.8M/73.8M [00:12<00:00, 6.1MB/s]
```

### Summary Report
After completion, you'll see a detailed summary:
```
Download complete!
Successful: 23
Failed: 2

Failed episodes:
  - Episode #526: Building Data Science with Foundation LLM Models
  - Episode #524: 38 things Python developers should learn in 2025

Files saved to: /path/to/talkpython_podcasts
```

## File Organization

Episodes are saved with consistent naming:
```
talkpython_podcasts/
├── Episode_000_Introducing_the_show!.mp3
├── Episode_001_EVE_RESTful_APIs_for_humans.mp3
├── Episode_002_Python_and_MongoDB.mp3
└── Episode_537_Datastar__Modern_web_dev,_simplified.mp3
```

- **Leading zeros**: 3-digit format (000, 001, 002) for proper sorting
- **Clean titles**: Invalid characters removed, spaces converted to underscores
- **Episode numbers**: Extracted from actual episode IDs

## Features in Detail

### Smart Duplicate Detection
- Checks if files already exist before downloading
- Shows "File already exists" message for skipped files
- Saves bandwidth and time on repeated runs

### Failure Reporting
- Identifies episodes with missing download links
- Shows episode numbers and titles for failed downloads
- Helps troubleshoot website-specific issues

### Progress Tracking
- Real-time download speed
- Estimated time remaining
- File size information
- Clean completion indicators

## Troubleshooting

### Common Issues

1. **"Could not find download link"**
   - Some episodes may not have MP3 files available
   - Check the failure report for specific episodes
   - These are usually website-specific issues

2. **Network errors**
   - The tool automatically retries failed downloads
   - Check your internet connection
   - Try running the command again

3. **Permission errors**
   - Ensure write permissions to the download directory
   - Use `--dir` to specify a different location

### Tips

- Start with small ranges (5-10 episodes) to test
- Use interactive mode for exploring episodes
- Check the failure report for problematic episodes
- Episodes are sorted newest first (highest numbers first)

## Requirements

- Python 3.6+
- `requests` library for HTTP requests
- `tqdm` library for progress bars

## License

This tool is for personal use only. Please respect the terms of service of Talk Python FM and consider supporting the podcast.

---

**Enjoy downloading amazing Python content from Talk Python FM! 🐍🎙️**
