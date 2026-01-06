# Internet Tracker

A minimal, portable Windows application for tracking data usage on your PC. Perfect for monitoring mobile hotspot connections and keeping track of internet usage.

## Features

- **Real-time Monitoring**: Track upload and download speeds in real-time
- **Usage Statistics**: View session, daily, and all-time usage statistics
- **System Tray Integration**: Runs quietly in the system tray
- **Portable**: No installation required - just run the executable
- **Deep Freeze Compatible**: Stores data in the executable's directory

## Installation (Development)

If you want to build from source:

1. Install Python 3.8 or higher
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Building the Executable

To create a standalone `.exe` file:

1. Install PyInstaller (included in requirements.txt):
   ```bash
   pip install pyinstaller
   ```

2. Build the executable:
   ```bash
   pyinstaller --onefile --windowed --name InternetTracker main.py
   ```

3. The executable will be in the `dist` folder:
   - `dist/InternetTracker.exe`

4. Copy `InternetTracker.exe` to your D drive (or any location)

5. Run `InternetTracker.exe` - no installation needed!

## Usage

1. **Starting the Application**:
   - Double-click `InternetTracker.exe`
   - The main window will appear
   - An icon will appear in the system tray

2. **Main Window**:
   - View real-time upload/download speeds
   - Check session, daily, and all-time usage statistics
   - Click "Minimize to Tray" to hide the window
   - Click "Reset Session" to reset current session counters

3. **System Tray**:
   - Right-click the tray icon for options:
     - **Show Window**: Open the main window
     - **Exit**: Close the application

4. **Data Storage**:
   - Usage data is stored in `usage.db` (SQLite database)
   - Database is created in the same folder as the executable
   - Data persists between sessions

## Portability

This application is fully portable:
- No installation required
- No Python needed (when using the compiled .exe)
- Can run from any location (D drive, USB, etc.)
- All data stored relative to the executable
- Compatible with Deep Freeze (no C drive writes)

## Requirements (for running the .exe)

- Windows 7 or higher
- No additional software needed (all dependencies bundled in the .exe)

## Development

### Project Structure

```
Internet Tracker/
├── main.py                 # Application entry point
├── network_monitor.py      # Network monitoring logic
├── data_store.py           # Database operations
├── utils.py                # Utility functions
├── gui/
│   ├── main_window.py      # Main window GUI
│   └── tray_icon.py        # System tray icon
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

### Running from Source

```bash
python main.py
```

## Notes

- The application monitors all active network interfaces
- Usage is tracked in real-time and saved to the database every 10 seconds
- Session data resets when you click "Reset Session"
- Daily and all-time statistics are cumulative and persistent

## License

This is a personal project. Feel free to use and modify as needed.


