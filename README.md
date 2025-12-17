# 🎯 MotaVai File Organizer

**Professional duplicate media detection and file organization tool for Windows**

A powerful AI-powered Python application to clean up your PC by identifying and managing duplicate photos and videos based on their actual content (not filenames). Features both a modern GUI and AI-enhanced detection capabilities.

![Version](https://img.shields.io/badge/version-1.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.7+-green.svg)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

## ✨ Features

### 🎨 **Modern GUI Interface**
- Beautiful, user-friendly graphical interface
- Real-time progress tracking with visual feedback
- Interactive duplicate management
- One-click operations

### 🤖 **AI-Powered Detection** (Optional)
- Advanced perceptual hashing for near-duplicate detection
- Smart image similarity analysis
- Handles rotated, cropped, and slightly modified duplicates

### 🔍 **Accurate Detection**
- Uses SHA-256 hashing to compare actual file content, not just filenames
- Content-based comparison ensures zero false positives

### ⚡ **Performance Optimized**
- Reads files in 8MB chunks to handle large video files (4GB+) without crashing
- Multi-threaded scanning for faster processing
- Memory-efficient architecture

### 🛡️ **Safe Operation**
- Quarantine system - duplicates are moved, not deleted
- Review files before permanent deletion
- Comprehensive logging of all operations
- Undo-friendly workflow

### 📊 **Detailed Reporting**
- Visual duplicate groups
- Space savings calculator
- Comprehensive scan statistics
- Export results to CSV/JSON

## 📋 Supported File Formats

### Images
`.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.tiff`, `.webp`

### Videos
`.mp4`, `.mov`, `.mkv`, `.avi`, `.wmv`, `.flv`, `.webm`, `.m4v`

## 🚀 Quick Start

### Prerequisites
- Windows 10/11
- Python 3.7 or higher

### Installation

1. **Clone or download this repository**
   ```bash
   git clone https://github.com/yourusername/motavai-file-organizer.git
   cd motavai-file-organizer
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

   For AI features (optional):
   ```bash
   pip install -r requirements_ai.txt
   ```

### Running the Application

#### Option 1: GUI Version (Recommended)
Double-click `Launch MotaVai.vbs` or run:
```bash
python motavai_file_organizer.py
```

#### Option 2: Using Batch Launchers
- **GUI Mode**: `launch_gui.bat`
- **AI Mode**: `launch_ai.bat`

#### Option 3: Command Line
```bash
python motavai_file_organizer.py
```

## 💻 Usage

### GUI Mode

1. **Launch the application** using any method above
2. **Select target folder** to scan for duplicates
3. **Choose detection mode**:
   - **Standard**: Fast, hash-based exact duplicate detection
   - **AI-Enhanced**: Finds near-duplicates (requires AI dependencies)
4. **Start scan** and wait for results
5. **Review duplicates** in organized groups
6. **Take action**:
   - Move to Quarantine
   - Keep all
   - Selective deletion
7. **Review quarantined files** before permanent deletion

### Features in Detail

#### 🔍 **Smart Scanning**
- Recursive directory scanning
- Automatic file type detection
- Progress tracking with ETA
- Pause/Resume capability

#### 📊 **Duplicate Management**
- Visual grouping of duplicates
- Preview thumbnails (for images)
- File metadata display
- Batch operations

#### 🛡️ **Safety Features**
- No automatic deletion
- Quarantine folder system
- Confirmation dialogs
- Operation logging
- Rollback support

## 🔧 Building Standalone Executable

Create a standalone `.exe` file using the included build script:

```bash
BUILD.bat
```

This creates a distributable Windows executable in the `dist` folder using PyInstaller.

## 📦 Creating Windows Installer

Use the included Inno Setup script to create a professional installer:

1. Install [Inno Setup](https://jrsoftware.org/isinfo.php)
2. Open `installer.iss` in Inno Setup Compiler
3. Click "Build" > "Compile"
4. Find the installer in the `Output` folder

## 🎯 How It Works

### Hash-Based Detection (Standard Mode)
1. **Scanning**: Recursively scans directories for supported media files
2. **Hashing**: Calculates SHA-256 hash for each file (8MB chunks for efficiency)
3. **Comparison**: Files with identical hashes are exact duplicates
4. **Grouping**: Duplicates are organized into groups for easy management
5. **Action**: User chooses to quarantine or delete duplicates

### AI-Enhanced Detection (AI Mode)
1. **Perceptual Hashing**: Creates unique fingerprints based on visual content
2. **Similarity Analysis**: Compares images even if resized, cropped, or slightly edited
3. **Smart Grouping**: Clusters visually similar images together
4. **User Review**: Shows similarity scores for informed decisions

## ⚙️ Configuration

### Supported File Extensions
Edit the `SUPPORTED_EXTENSIONS` in the script:
```python
SUPPORTED_EXTENSIONS = {
    '.jpg', '.jpeg', '.png', '.gif', '.bmp'  # Modify as needed
}
```

### Performance Tuning
Adjust chunk size for different performance:
```python
CHUNK_SIZE = 8 * 1024 * 1024  # 8MB default
```

### AI Sensitivity
Adjust similarity threshold (AI mode):
```python
SIMILARITY_THRESHOLD = 0.9  # 0.0 to 1.0
```

## 📝 Project Structure

```
MotaVai File Organizer/
├── motavai_file_organizer.py   # Main GUI application
├── duplicate_finder_ai.py      # AI-enhanced version
├── Launch MotaVai.vbs          # Silent launcher
├── launch_gui.bat              # GUI launcher
├── launch_ai.bat               # AI launcher
├── BUILD.bat                   # Build script for .exe
├── installer.iss               # Inno Setup installer config
├── requirements.txt            # Python dependencies
├── requirements_ai.txt         # AI dependencies
├── README.md                   # Developer documentation
├── README_FOR_USERS.txt        # End-user guide
├── QUICK_START_GUIDE.md        # Quick start instructions
├── motavai_icon.ico            # Application icon
├── motavai_icon_256.png        # PNG icon
└── Create Desktop Shortcut.ps1 # Shortcut creator
```

## 🐛 Troubleshooting

### Dependencies Not Found
```bash
pip install -r requirements.txt
```

### Permission Errors
Run as Administrator or check folder permissions

### Slow Performance
- Use Standard mode instead of AI mode
- Reduce chunk size for limited RAM
- Close other applications

### AI Features Not Working
```bash
pip install -r requirements_ai.txt
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🌟 Acknowledgments

- Built with Python and Tkinter
- AI features powered by perceptual hashing algorithms
- Icons and branding by MotaVai

## 📧 Support

For bug reports, feature requests, or questions:
- Create an issue on GitHub
- Check the documentation files
- Review the Quick Start Guide

---

**⚠️ IMPORTANT**: Always review quarantined files before permanently deleting them. While this tool is highly accurate, you should verify results before taking irreversible actions.

---

**Made with ❤️ by MotaVai | Dhaka, Bangladesh**
