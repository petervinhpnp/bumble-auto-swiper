# Bumble Auto-Swiper

Automate swiping on Bumble dating app using Selenium and Python. This bot connects to an existing Chrome browser session and automatically likes/passes on profiles using keyboard arrow keys.

## Features

- 🤖 Automated profile swiping (like/pass)
- ⌨️ Uses arrow keys for reliable interaction (Right = Like, Left = Pass)
- 🎲 Configurable like/pass ratio
- ⏱️ Human-like random delays between swipes
- 📊 Statistics tracking (total swipes, likes, passes)
- 🔌 Attaches to existing Chrome session with Apple login support
- 📝 Detailed logging of all actions

## Requirements

- Python 3.7+
- Google Chrome browser
- pip (Python package manager)

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/bumble-auto-swiper.git
   cd bumble-auto-swiper
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Setup

### Step 1: Launch Chrome with Remote Debugging

Before running the script, start Chrome with remote debugging on a non-default profile:

```bash
google-chrome --remote-debugging-port=9222 --user-data-dir="$HOME/.config/google-chrome-remote"
```

**Note:** You must use a different data directory than your default Chrome profile. This is a Selenium requirement for remote debugging.

### Step 2: Log in to Bumble

1. Open Bumble in the Chrome window that just launched
2. Complete login (works with Apple login, email, phone, etc.)
3. Navigate to the discover/swipe page

### Step 3: Run the Script

```bash
python main.py
```

### Step 4: Configure Swiping

When prompted:
- **Debugger address**: Press Enter to use default `127.0.0.1:9222` (or enter custom port)
- **Number of profiles**: How many profiles to swipe (e.g., `50`)
- **Like ratio**: Percentage of likes vs passes (e.g., `0.7` for 70% likes, 30% passes)

## Usage Example

```bash
$ python main.py

Debugger address (default 127.0.0.1:9222): 
Press Enter after Bumble is open and logged in...
How many profiles do you want to swipe? 20
What percentage of likes? (0.0-1.0, e.g., 0.7 for 70%): 0.6

# Bot starts swiping...
# Final stats printed when complete
```

## How It Works

1. **Connects to Chrome**: Uses Selenium to attach to your existing Chrome instance via remote debugging port
2. **Keyboard Navigation**: Sends arrow keys to interact with Bumble UI
   - `RIGHT ARROW` = Like profile
   - `LEFT ARROW` = Pass on profile
3. **Random Timing**: Adds 2-4 second delays between swipes to mimic human behavior
4. **Statistics**: Tracks and displays final counts of likes, passes, and total swipes

## Project Structure

```
bumble-auto-swiper/
├── main.py              # Main automation script
├── README.md            # This file
├── requirements.txt     # Python dependencies
└── .gitignore          # Git ignore file
```

## Code Overview

### Key Classes and Methods

**BumbleAutoSwiper**
- `setup_driver()`: Initialize Selenium WebDriver
- `like_profile()`: Send right arrow key to like
- `pass_profile()`: Send left arrow key to pass
- `auto_swipe()`: Main loop that randomly swipes profiles
- `get_stats()`: Return swiping statistics

## Configuration

Modify these in `main.py` to customize behavior:

```python
# Default debugger address
debugger_address = "127.0.0.1:9222"

# Delay between swipes (in seconds)
delay = random.uniform(2, 4)  # 2-4 seconds

# Like ratio (0.0 to 1.0)
# 0.5 = 50% likes, 50% passes
# 0.8 = 80% likes, 20% passes
```

## Troubleshooting

### "Cannot reach Chrome debugging port"
- Make sure Chrome is running with `--remote-debugging-port=9222`
- Check that you're using a non-default user data directory
- Verify port 9222 is not blocked by firewall

### "Like button not found" or "Pass button not found"
- The script uses arrow keys, so button detection is a fallback
- Make sure you're on the Bumble discover/swipe page
- Try refreshing the page and running again

### Bot logs out after connecting
- This is normal if using attach mode without navigation
- Login is preserved in the Chrome session
- Make sure you stay logged in before pressing Enter in the script

### Port already in use
- Change the port to another number (e.g., 9223):
  ```bash
  google-chrome --remote-debugging-port=9223 --user-data-dir="$HOME/.config/google-chrome-remote-2"
  ```
- Then run: `python main.py` and enter `9223`

## Logging

The script logs all activity to console. Examples:

```
2026-02-04 03:10:45,123 - INFO - Liked profile using arrow key (Total likes: 15)
2026-02-04 03:10:50,456 - INFO - Passed on profile using arrow key (Total passes: 5)
2026-02-04 03:11:20,789 - INFO - Auto swipe completed. Total swipes: 20, Likes: 15, Passes: 5
```

## Disclaimer

⚠️ **Use responsibly!** 

- This tool is for educational purposes
- Respect Bumble's Terms of Service
- Using bots may violate Bumble's policies and result in account suspension
- Always use ethically and consider the impact on other users
- Test with small numbers of swipes first

## License

MIT License - see LICENSE file for details

## Contributing

Pull requests and suggestions are welcome! Feel free to:
- Report bugs
- Suggest improvements
- Share your modifications

## Author

Created as a learning project for Python, Selenium, and automation.

## Disclaimer

This project is not affiliated with Bumble or Match Group. Use at your own risk and in accordance with Bumble's terms of service.
