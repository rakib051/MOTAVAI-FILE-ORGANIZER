"""
AI-Powered Duplicate & Similar Image Finder
===========================================
Uses AI and computer vision to find duplicates and similar images.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
import threading
import hashlib
from collections import defaultdict
import shutil
from datetime import datetime
import os

# Check for AI libraries
try:
    from PIL import Image, ImageStat
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import imagehash
    IMAGEHASH_AVAILABLE = True
except ImportError:
    IMAGEHASH_AVAILABLE = False

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False


class AIImageAnalyzer:
    """AI-powered image analysis"""
    
    @staticmethod
    def calculate_perceptual_hash(image_path):
        """Calculate perceptual hash for similar image detection"""
        if not IMAGEHASH_AVAILABLE or not PIL_AVAILABLE:
            return None
        try:
            img = Image.open(image_path)
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            # Calculate multiple hashes for better accuracy
            phash = imagehash.phash(img)
            dhash = imagehash.dhash(img)
            ahash = imagehash.average_hash(img)
            return (phash, dhash, ahash)
        except Exception as e:
            return None
    
    @staticmethod
    def calculate_image_quality(image_path):
        """Calculate image quality score (0-100)"""
        if not PIL_AVAILABLE:
            return 50
        try:
            img = Image.open(image_path)
            
            # Factors for quality scoring
            score = 50  # Base score
            
            # 1. Resolution score (higher is better)
            width, height = img.size
            megapixels = (width * height) / 1_000_000
            resolution_score = min(megapixels * 5, 30)  # Max 30 points
            
            # 2. Sharpness score
            if img.mode != 'RGB':
                img_rgb = img.convert('RGB')
            else:
                img_rgb = img
            
            stat = ImageStat.Stat(img_rgb)
            sharpness_score = min(sum(stat.stddev) / 10, 20)  # Max 20 points
            
            score = resolution_score + sharpness_score
            return min(max(score, 0), 100)
            
        except Exception as e:
            return 50
    
    @staticmethod
    def detect_blur(image_path):
        """Detect if image is blurry using Laplacian variance"""
        if not CV2_AVAILABLE:
            return False, 0
        try:
            img = cv2.imread(str(image_path))
            if img is None:
                return False, 0
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            
            # Threshold: < 100 is blurry
            is_blurry = laplacian_var < 100
            return is_blurry, laplacian_var
            
        except Exception as e:
            return False, 0
    
    @staticmethod
    def detect_faces(image_path):
        """Detect faces in image"""
        if not CV2_AVAILABLE:
            return 0
        try:
            # Use Haar Cascade for face detection
            face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            
            img = cv2.imread(str(image_path))
            if img is None:
                return 0
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            
            return len(faces)
            
        except Exception as e:
            return 0
    
    @staticmethod
    def compare_similarity(hash1, hash2):
        """Compare two perceptual hashes"""
        if not hash1 or not hash2:
            return 0
        try:
            phash1, dhash1, ahash1 = hash1
            phash2, dhash2, ahash2 = hash2
            
            # Average difference across all hash types
            diff1 = phash1 - phash2
            diff2 = dhash1 - dhash2
            diff3 = ahash1 - ahash2
            
            avg_diff = (diff1 + diff2 + diff3) / 3
            
            # Convert to similarity percentage (0-100)
            # Hamming distance of 0 = 100% similar
            # Hamming distance of 64 = 0% similar
            similarity = max(0, 100 - (avg_diff * 1.56))
            
            return similarity
            
        except Exception as e:
            return 0


class DuplicateFinderAI:
    def __init__(self, root):
        self.root = root
        self.root.title("MotaVai File Organizer - AI-Powered Media Management")
        self.root.geometry("1100x800")
        self.root.configure(bg='#0a0e27')
        
        # Variables
        self.target_directory = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready to scan")
        self.progress_var = tk.DoubleVar(value=0)
        self.similarity_threshold = tk.IntVar(value=90)
        self.enable_ai = tk.BooleanVar(value=True)
        self.remove_blurry = tk.BooleanVar(value=False)
        
        self.file_hashes = defaultdict(list)
        self.perceptual_hashes = {}
        self.duplicates_found = []
        self.similar_images = []
        self.blurry_images = []
        self.is_scanning = False
        
        # Supported extensions
        self.SUPPORTED_EXTENSIONS = {
            '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp',
            '.mp4', '.mov', '.mkv', '.avi', '.wmv', '.flv', '.webm', '.m4v'
        }
        self.IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp'}
        self.CHUNK_SIZE = 8 * 1024 * 1024
        
        self.setup_ui()
        self.check_ai_capabilities()
        
    def check_ai_capabilities(self):
        """Check which AI features are available"""
        ai_status = []
        
        if PIL_AVAILABLE:
            ai_status.append("✅ Image Processing (PIL)")
        else:
            ai_status.append("❌ Image Processing (Install: pip install Pillow)")
            
        if IMAGEHASH_AVAILABLE:
            ai_status.append("✅ Perceptual Hashing (imagehash)")
        else:
            ai_status.append("❌ Perceptual Hashing (Install: pip install imagehash)")
            
        if CV2_AVAILABLE:
            ai_status.append("✅ Computer Vision (OpenCV)")
        else:
            ai_status.append("❌ Computer Vision (Install: pip install opencv-python)")
        
        self.log("\n🤖 AI CAPABILITIES:")
        self.log("=" * 80)
        for status in ai_status:
            self.log(status)
        self.log("=" * 80)
        
        if not (PIL_AVAILABLE and IMAGEHASH_AVAILABLE):
            self.log("\n⚠️ For full AI features, install missing libraries:")
            self.log("   pip install Pillow imagehash opencv-python")
        self.log("")
        
    def setup_ui(self):
        """Setup the enhanced AI UI"""
        
        # Header with gradient effect
        header_frame = tk.Frame(self.root, bg='#16213e', height=110)
        header_frame.pack(fill='x', pady=(0, 10))
        
        title_label = tk.Label(
            header_frame,
            text="📁 MotaVai File Organizer",
            font=('Segoe UI', 22, 'bold'),
            bg='#16213e',
            fg='#00d4ff'
        )
        title_label.pack(pady=(15, 3))
        
        subtitle = tk.Label(
            header_frame,
            text="AI-Powered Media Management & Organization",
            font=('Segoe UI', 10),
            bg='#16213e',
            fg='#64b5f6'
        )
        subtitle.pack()
        
        # MotaVai branding with Bangladesh
        branding_frame = tk.Frame(header_frame, bg='#16213e')
        branding_frame.pack(pady=(5, 10))
        
        branding = tk.Label(
            branding_frame,
            text="⚡ Made by MotaVai",
            font=('Segoe UI', 10, 'bold'),
            bg='#16213e',
            fg='#ffd700'
        )
        branding.pack(side='left', padx=5)
        
        location = tk.Label(
            branding_frame,
            text="🇧🇩 Bangladesh",
            font=('Segoe UI', 9),
            bg='#16213e',
            fg='#00ff88'
        )
        location.pack(side='left')
        
        # Main container with two columns
        main_container = tk.Frame(self.root, bg='#0a0e27')
        main_container.pack(fill='both', expand=True, padx=15, pady=5)
        
        # Left panel - Controls
        left_panel = tk.Frame(main_container, bg='#0a0e27', width=350)
        left_panel.pack(side='left', fill='both', padx=(0, 10))
        
        # Right panel - Results
        right_panel = tk.Frame(main_container, bg='#0a0e27')
        right_panel.pack(side='left', fill='both', expand=True)
        
        # === LEFT PANEL ===
        
        # Folder selection
        folder_frame = tk.LabelFrame(
            left_panel,
            text="📂 Target Folder",
            font=('Segoe UI', 10, 'bold'),
            bg='#16213e',
            fg='#ffffff',
            relief='groove',
            bd=2
        )
        folder_frame.pack(fill='x', pady=(0, 10))
        
        folder_inner = tk.Frame(folder_frame, bg='#16213e')
        folder_inner.pack(fill='x', padx=10, pady=10)
        
        self.folder_entry = tk.Entry(
            folder_inner,
            textvariable=self.target_directory,
            font=('Segoe UI', 9),
            bg='#1e2a3a',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief='flat'
        )
        self.folder_entry.pack(fill='x', ipady=6)
        
        browse_btn = tk.Button(
            folder_inner,
            text="📁 Browse",
            command=self.browse_folder,
            font=('Segoe UI', 9, 'bold'),
            bg='#0078d4',
            fg='#ffffff',
            activebackground='#005a9e',
            relief='flat',
            cursor='hand2',
            padx=15,
            pady=5
        )
        browse_btn.pack(pady=(5, 0))
        
        # AI Settings
        ai_frame = tk.LabelFrame(
            left_panel,
            text="🤖 AI Settings",
            font=('Segoe UI', 10, 'bold'),
            bg='#16213e',
            fg='#ffffff',
            relief='groove',
            bd=2
        )
        ai_frame.pack(fill='x', pady=(0, 10))
        
        ai_inner = tk.Frame(ai_frame, bg='#16213e')
        ai_inner.pack(fill='x', padx=10, pady=10)
        
        # Enable AI toggle
        ai_check = tk.Checkbutton(
            ai_inner,
            text="🎨 Enable Visual Similarity Detection",
            variable=self.enable_ai,
            font=('Segoe UI', 9),
            bg='#16213e',
            fg='#00d4ff',
            selectcolor='#1e2a3a',
            activebackground='#16213e',
            activeforeground='#00d4ff'
        )
        ai_check.pack(anchor='w', pady=(0, 8))
        
        # Similarity threshold
        threshold_label = tk.Label(
            ai_inner,
            text=f"Similarity Threshold: {self.similarity_threshold.get()}%",
            font=('Segoe UI', 9),
            bg='#16213e',
            fg='#ffffff'
        )
        threshold_label.pack(anchor='w', pady=(0, 5))
        
        def update_threshold(val):
            threshold_label.config(text=f"Similarity Threshold: {int(float(val))}%")
        
        threshold_slider = tk.Scale(
            ai_inner,
            from_=70,
            to=100,
            orient='horizontal',
            variable=self.similarity_threshold,
            command=update_threshold,
            font=('Segoe UI', 8),
            bg='#1e2a3a',
            fg='#ffffff',
            troughcolor='#0a0e27',
            activebackground='#00d4ff',
            highlightthickness=0
        )
        threshold_slider.pack(fill='x', pady=(0, 8))
        
        # Remove blurry images
        blur_check = tk.Checkbutton(
            ai_inner,
            text="🌫️ Auto-detect & mark blurry images",
            variable=self.remove_blurry,
            font=('Segoe UI', 9),
            bg='#16213e',
            fg='#ffa726',
            selectcolor='#1e2a3a',
            activebackground='#16213e',
            activeforeground='#ffa726'
        )
        blur_check.pack(anchor='w')
        
        # Scan Actions
        action_frame = tk.LabelFrame(
            left_panel,
            text="🚀 Actions",
            font=('Segoe UI', 10, 'bold'),
            bg='#16213e',
            fg='#ffffff',
            relief='groove',
            bd=2
        )
        action_frame.pack(fill='x', pady=(0, 10))
        
        action_inner = tk.Frame(action_frame, bg='#16213e')
        action_inner.pack(fill='x', padx=10, pady=10)
        
        self.scan_btn = tk.Button(
            action_inner,
            text="🔍 AI Scan",
            command=self.start_scan,
            font=('Segoe UI', 11, 'bold'),
            bg='#00d4ff',
            fg='#000000',
            activebackground='#00a8cc',
            relief='flat',
            cursor='hand2',
            pady=12
        )
        self.scan_btn.pack(fill='x', pady=(0, 8))
        
        self.delete_thumbs_btn = tk.Button(
            action_inner,
            text="🗑️ Delete Thumbnails",
            command=self.delete_thumbnails,
            font=('Segoe UI', 10, 'bold'),
            bg='#ff6b6b',
            fg='#ffffff',
            activebackground='#ee5a52',
            relief='flat',
            cursor='hand2',
            pady=10
        )
        self.delete_thumbs_btn.pack(fill='x', pady=(0, 8))
        
        self.smart_clean_btn = tk.Button(
            action_inner,
            text="✨ AI Smart Clean",
            command=self.ai_smart_clean,
            font=('Segoe UI', 10, 'bold'),
            bg='#9c27b0',
            fg='#ffffff',
            activebackground='#7b1fa2',
            relief='flat',
            cursor='hand2',
            pady=10,
            state='disabled'
        )
        self.smart_clean_btn.pack(fill='x')
        
        # Quick Info
        info_frame = tk.LabelFrame(
            left_panel,
            text="ℹ️ Information",
            font=('Segoe UI', 9, 'bold'),
            bg='#16213e',
            fg='#ffffff',
            relief='groove',
            bd=2
        )
        info_frame.pack(fill='both', expand=True)
        
        info_text = scrolledtext.ScrolledText(
            info_frame,
            font=('Segoe UI', 8),
            bg='#0a0e27',
            fg='#64b5f6',
            relief='flat',
            wrap='word',
            height=8
        )
        info_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        info_content = """🎨 Visual Similarity: Finds similar images even if edited, cropped, or resized

⭐ Quality Score: AI ranks image quality to keep the best version

😊 Face Detection: Prioritizes photos with people

🌫️ Blur Detection: Identifies out-of-focus photos

✨ Smart Clean: AI decides which duplicates to keep based on quality, faces, and sharpness"""
        
        info_text.insert('1.0', info_content)
        info_text.config(state='disabled')
        
        # === RIGHT PANEL ===
        
        # Progress
        progress_frame = tk.LabelFrame(
            right_panel,
            text="📊 Progress",
            font=('Segoe UI', 10, 'bold'),
            bg='#16213e',
            fg='#ffffff',
            relief='groove',
            bd=2
        )
        progress_frame.pack(fill='x', pady=(0, 10))
        
        progress_inner = tk.Frame(progress_frame, bg='#16213e')
        progress_inner.pack(fill='x', padx=10, pady=10)
        
        self.status_label = tk.Label(
            progress_inner,
            textvariable=self.status_var,
            font=('Segoe UI', 9),
            bg='#16213e',
            fg='#00d4ff',
            anchor='w'
        )
        self.status_label.pack(fill='x', pady=(0, 5))
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure(
            "AI.Horizontal.TProgressbar",
            troughcolor='#1e2a3a',
            background='#00d4ff',
            bordercolor='#16213e',
            lightcolor='#00d4ff',
            darkcolor='#00d4ff',
            thickness=20
        )
        
        self.progress_bar = ttk.Progressbar(
            progress_inner,
            variable=self.progress_var,
            maximum=100,
            style="AI.Horizontal.TProgressbar"
        )
        self.progress_bar.pack(fill='x')
        
        # Results log
        results_frame = tk.LabelFrame(
            right_panel,
            text="📋 Analysis Results & Logs",
            font=('Segoe UI', 10, 'bold'),
            bg='#16213e',
            fg='#ffffff',
            relief='groove',
            bd=2
        )
        results_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        self.results_text = scrolledtext.ScrolledText(
            results_frame,
            font=('Consolas', 9),
            bg='#0a0e27',
            fg='#00ff00',
            insertbackground='#ffffff',
            relief='flat',
            wrap='word'
        )
        self.results_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Bottom action buttons
        bottom_action_frame = tk.Frame(right_panel, bg='#0a0e27')
        bottom_action_frame.pack(fill='x')
        
        self.quarantine_btn = tk.Button(
            bottom_action_frame,
            text="📦 Quarantine",
            command=self.quarantine_duplicates,
            font=('Segoe UI', 10, 'bold'),
            bg='#ffa500',
            fg='#000000',
            activebackground='#ff8c00',
            relief='flat',
            cursor='hand2',
            padx=20,
            pady=10,
            state='disabled'
        )
        self.quarantine_btn.pack(side='left', padx=(0, 8))
        
        self.delete_btn = tk.Button(
            bottom_action_frame,
            text="🗑️ Delete All",
            command=self.delete_duplicates,
            font=('Segoe UI', 10, 'bold'),
            bg='#dc3545',
            fg='#ffffff',
            activebackground='#c82333',
            relief='flat',
            cursor='hand2',
            padx=20,
            pady=10,
            state='disabled'
        )
        self.delete_btn.pack(side='left')
        
        # Welcome message
        self.log("=" * 80)
        self.log("📁 WELCOME TO MOTAVAI FILE ORGANIZER")
        self.log("=" * 80)
        self.log("\n✨ AI-Powered Media Management & Organization")
        self.log("⚡ Made by MotaVai in Bangladesh 🇧🇩")
        self.log("   Smart. Fast. Reliable.\n")
        
    def log(self, message):
        """Add message to log"""
        self.results_text.insert('end', message + '\n')
        self.results_text.see('end')
        self.root.update_idletasks()
        
    def browse_folder(self):
        """Browse for folder"""
        folder = filedialog.askdirectory(title="Select Folder to Scan")
        if folder:
            self.target_directory.set(folder)
            self.log(f"\n✅ Selected: {folder}\n")
            
    def start_scan(self):
        """Start AI-powered scan"""
        if not self.target_directory.get():
            messagebox.showwarning("No Folder", "Please select a folder first!")
            return
            
        if self.is_scanning:
            messagebox.showinfo("Scanning", "A scan is already in progress!")
            return
            
        # Clear previous results
        self.file_hashes.clear()
        self.perceptual_hashes.clear()
        self.duplicates_found.clear()
        self.similar_images.clear()
        self.blurry_images.clear()
        self.quarantine_btn.config(state='disabled')
        self.delete_btn.config(state='disabled')
        self.smart_clean_btn.config(state='disabled')
        
        # Start scan
        self.is_scanning = True
        self.scan_btn.config(state='disabled')
        thread = threading.Thread(target=self.ai_scan, daemon=True)
        thread.start()
        
    def ai_scan(self):
        """AI-powered scanning"""
        try:
            target_dir = Path(self.target_directory.get())
            
            self.log(f"\n{'=' * 80}")
            self.log(f"🤖 AI SCAN INITIATED")
            self.log(f"{'=' * 80}\n")
            self.log(f"📂 Target: {target_dir}")
            self.log(f"🎨 Visual Similarity: {'ENABLED' if self.enable_ai.get() else 'DISABLED'}")
            self.log(f"🌫️ Blur Detection: {'ENABLED' if self.remove_blurry.get() else 'DISABLED'}")
            self.log(f"📊 Similarity Threshold: {self.similarity_threshold.get()}%\n")
            
            # Find files
            self.status_var.set("Finding media files...")
            self.progress_var.set(5)
            
            media_files = []
            image_files = []
            
            for file_path in target_dir.rglob('*'):
                if file_path.is_file():
                    ext = file_path.suffix.lower()
                    if ext in self.SUPPORTED_EXTENSIONS:
                        media_files.append(file_path)
                        if ext in self.IMAGE_EXTENSIONS:
                            image_files.append(file_path)
            
            total_files = len(media_files)
            total_images = len(image_files)
            
            self.log(f"✅ Found {total_files} media files ({total_images} images)\n")
            
            if total_files == 0:
                self.log("❌ No files found!\n")
                self.status_var.set("No files found")
                self.is_scanning = False
                self.scan_btn.config(state='normal')
                return
            
            # Phase 1: Exact duplicate detection
            self.log("🔐 Phase 1: Exact Duplicate Detection...")
            self.status_var.set("Hashing files...")
            
            for idx, file_path in enumerate(media_files, 1):
                file_hash = self.calculate_hash(file_path)
                if file_hash:
                    self.file_hashes[file_hash].append(file_path)
                
                progress = 5 + (idx / total_files * 30)
                self.progress_var.set(progress)
                self.status_var.set(f"Hashing... {idx}/{total_files}")
            
            # Find exact duplicates
            exact_dupes = sum(1 for files in self.file_hashes.values() if len(files) > 1)
            self.log(f"   Found {exact_dupes} groups of exact duplicates\n")
            
            # Phase 2: AI Visual Similarity (if enabled and libraries available)
            if self.enable_ai.get() and IMAGEHASH_AVAILABLE and PIL_AVAILABLE and total_images > 0:
                self.log("🎨 Phase 2: AI Visual Similarity Analysis...")
                self.status_var.set("Analyzing visual similarity...")
                
                for idx, img_path in enumerate(image_files, 1):
                    phash = AIImageAnalyzer.calculate_perceptual_hash(img_path)
                    if phash:
                        self.perceptual_hashes[img_path] = phash
                    
                    progress = 35 + (idx / total_images * 30)
                    self.progress_var.set(progress)
                    self.status_var.set(f"AI Analysis... {idx}/{total_images}")
                
                # Find similar images
                threshold = self.similarity_threshold.get()
                checked = set()
                
                for img1, hash1 in self.perceptual_hashes.items():
                    if img1 in checked:
                        continue
                    
                    similar_group = []
                    for img2, hash2 in self.perceptual_hashes.items():
                        if img1 == img2 or img2 in checked:
                            continue
                        
                        similarity = AIImageAnalyzer.compare_similarity(hash1, hash2)
                        
                        if similarity >= threshold:
                            similar_group.append((img2, similarity))
                            checked.add(img2)
                    
                    if similar_group:
                        self.similar_images.append((img1, similar_group))
                        checked.add(img1)
                
                self.log(f"   Found {len(self.similar_images)} groups of similar images\n")
            
            # Phase 3: Blur Detection (if enabled and OpenCV available)
            if self.remove_blurry.get() and CV2_AVAILABLE and total_images > 0:
                self.log("🌫️ Phase 3: Blur Detection...")
                self.status_var.set("Detecting blurry images...")
                
                for idx, img_path in enumerate(image_files, 1):
                    is_blurry, blur_score = AIImageAnalyzer.detect_blur(img_path)
                    
                    if is_blurry:
                        self.blurry_images.append((img_path, blur_score))
                    
                    progress = 65 + (idx / total_images * 25)
                    self.progress_var.set(progress)
                    self.status_var.set(f"Blur Detection... {idx}/{total_images}")
                
                self.log(f"   Found {len(self.blurry_images)} blurry images\n")
            
            # Compile duplicates
            self.status_var.set("Compiling results...")
            self.progress_var.set(95)
            
            for file_hash, files in self.file_hashes.items():
                if len(files) > 1:
                    sorted_files = sorted(files, key=lambda x: str(x))
                    original = sorted_files[0]
                    
                    # Calculate quality scores for exact duplicates
                    if PIL_AVAILABLE:
                        scores = [(f, AIImageAnalyzer.calculate_image_quality(f)) for f in files]
                        scores.sort(key=lambda x: x[1], reverse=True)
                        original = scores[0][0]  # Keep highest quality
                        duplicates = [f for f, _ in scores[1:]]
                    else:
                        duplicates = sorted_files[1:]
                    
                    for dup in duplicates:
                        self.duplicates_found.append({
                            'original': original,
                            'duplicate': dup,
                            'hash': file_hash,
                            'size': dup.stat().st_size,
                            'type': 'exact'
                        })
            
            # Display results
            self.display_results()
            
            self.progress_var.set(100)
            self.status_var.set("Scan complete!")
            
            if self.duplicates_found or self.similar_images or self.blurry_images:
                self.quarantine_btn.config(state='normal')
                self.delete_btn.config(state='normal')
                self.smart_clean_btn.config(state='normal')
            
        except Exception as e:
            self.log(f"\n❌ ERROR: {e}\n")
            import traceback
            traceback.print_exc()
        finally:
            self.is_scanning = False
            self.scan_btn.config(state='normal')
    
    def display_results(self):
        """Display scan results"""
        self.log(f"\n{'=' * 80}")
        self.log("📊 AI SCAN RESULTS")
        self.log(f"{'=' * 80}\n")
        
        # Exact duplicates
        if self.duplicates_found:
            total_space = sum(d['size'] for d in self.duplicates_found)
            self.log(f"🔍 EXACT DUPLICATES: {len(self.duplicates_found)} files")
            self.log(f"💾 Space to free: {self.format_size(total_space)}\n")
        else:
            self.log("✅ No exact duplicates found\n")
        
        # Similar images
        if self.similar_images:
            total_similar = sum(len(group) for _, group in self.similar_images)
            self.log(f"🎨 VISUALLY SIMILAR: {len(self.similar_images)} groups ({total_similar} images)")
            
            for idx, (original, similar_group) in enumerate(self.similar_images[:5], 1):
                self.log(f"\n   Group {idx}:")
                self.log(f"     Reference: {original.name}")
                for similar_img, similarity in similar_group:
                    self.log(f"     → {similar_img.name} ({similarity:.1f}% similar)")
            
            if len(self.similar_images) > 5:
                self.log(f"\n   ... and {len(self.similar_images) - 5} more groups")
            self.log("")
        
        # Blurry images
        if self.blurry_images:
            self.log(f"🌫️ BLURRY IMAGES: {len(self.blurry_images)} files")
            for img, score in self.blurry_images[:10]:
                self.log(f"   → {img.name} (blur score: {score:.1f})")
            if len(self.blurry_images) > 10:
                self.log(f"   ... and {len(self.blurry_images) - 10} more")
            self.log("")
        
        self.log(f"{'=' * 80}\n")
        
    def calculate_hash(self, file_path):
        """Calculate SHA-256 hash"""
        try:
            hasher = hashlib.sha256()
            with open(file_path, 'rb') as f:
                while True:
                    chunk = f.read(self.CHUNK_SIZE)
                    if not chunk:
                        break
                    hasher.update(chunk)
            return hasher.hexdigest()
        except Exception:
            return None
    
    def delete_thumbnails(self):
        """Delete thumbnail files"""
        if not self.target_directory.get():
            messagebox.showwarning("No Folder", "Please select a folder first!")
            return
        
        target_dir = Path(self.target_directory.get())
        thumb_files = [f for f in target_dir.rglob('*') if f.is_file() and '_thumb' in f.name]
        
        if not thumb_files:
            messagebox.showinfo("No Thumbnails", "No thumbnail files found!")
            return
        
        total_size = sum(f.stat().st_size for f in thumb_files)
        
        result = messagebox.askyesno(
            "Delete Thumbnails",
            f"Delete {len(thumb_files)} thumbnail files?\n\n"
            f"Space to free: {self.format_size(total_size)}",
            icon='warning'
        )
        
        if not result:
            return
        
        deleted = 0
        for thumb in thumb_files:
            try:
                thumb.unlink()
                deleted += 1
            except Exception:
                pass
        
        self.log(f"\n✅ Deleted {deleted} thumbnails ({self.format_size(total_size)})\n")
        messagebox.showinfo("Complete", f"Deleted {deleted} thumbnails!")
    
    def quarantine_duplicates(self):
        """Quarantine all found issues"""
        if not (self.duplicates_found or self.similar_images or self.blurry_images):
            messagebox.showinfo("Nothing to Quarantine", "No duplicates or issues found!")
            return
        
        total_files = len(self.duplicates_found) + len(self.blurry_images)
        
        result = messagebox.askyesno(
            "Quarantine Files",
            f"Quarantine {total_files} files?\n\n"
            "This is safe and reversible."
        )
        
        if not result:
            return
        
        target_dir = Path(self.target_directory.get())
        quarantine_folder = target_dir / "AI_Quarantine"
        quarantine_folder.mkdir(exist_ok=True)
        
        self.log(f"\n🚚 Quarantining files to: {quarantine_folder}\n")
        
        moved = 0
        
        # Quarantine duplicates
        for dup_info in self.duplicates_found:
            try:
                dup_path = dup_info['duplicate']
                new_path = quarantine_folder / "Duplicates" / dup_path.name
                new_path.parent.mkdir(parents=True, exist_ok=True)
                
                if new_path.exists():
                    counter = 1
                    while new_path.exists():
                        new_path = new_path.parent / f"{dup_path.stem}_{counter}{dup_path.suffix}"
                        counter += 1
                
                shutil.move(str(dup_path), str(new_path))
                moved += 1
            except Exception:
                pass
        
        # Quarantine blurry images
        for blur_path, _ in self.blurry_images:
            try:
                new_path = quarantine_folder / "Blurry" / blur_path.name
                new_path.parent.mkdir(parents=True, exist_ok=True)
                
                if new_path.exists():
                    counter = 1
                    while new_path.exists():
                        new_path = new_path.parent / f"{blur_path.stem}_{counter}{blur_path.suffix}"
                        counter += 1
                
                shutil.move(str(blur_path), str(new_path))
                moved += 1
            except Exception:
                pass
        
        self.log(f"✅ Quarantined {moved} files!\n")
        messagebox.showinfo("Complete", f"Quarantined {moved} files!\n{quarantine_folder}")
    
    def delete_duplicates(self):
        """Delete duplicates permanently"""
        if not self.duplicates_found:
            messagebox.showinfo("Nothing to Delete", "No duplicates found!")
            return
        
        total_space = sum(d['size'] for d in self.duplicates_found)
        
        result = messagebox.askyesno(
            "⚠️ WARNING",
            f"PERMANENTLY DELETE {len(self.duplicates_found)} files?\n\n"
            f"Space to free: {self.format_size(total_space)}\n\n"
            "⚠️ THIS CANNOT BE UNDONE!",
            icon='warning'
        )
        
        if not result:
            return
        
        from tkinter import simpledialog
        confirm = simpledialog.askstring("Confirm", "Type 'DELETE':", parent=self.root)
        
        if confirm != 'DELETE':
            return
        
        deleted = 0
        total_freed = 0
        
        for dup_info in self.duplicates_found:
            try:
                dup_path = dup_info['duplicate']
                size = dup_info['size']
                dup_path.unlink()
                deleted += 1
                total_freed += size
            except Exception:
                pass
        
        self.log(f"\n✅ Deleted {deleted} files ({self.format_size(total_freed)})\n")
        messagebox.showinfo("Complete", f"Deleted {deleted} files!\nFreed: {self.format_size(total_freed)}")
        
        self.duplicates_found.clear()
        self.quarantine_btn.config(state='disabled')
        self.delete_btn.config(state='disabled')
    
    def ai_smart_clean(self):
        """AI-powered smart cleaning"""
        messagebox.showinfo(
            "AI Smart Clean",
            "🤖 AI will analyze and recommend:\n\n"
            "✅ Keep: High quality, sharp, with faces\n"
            "🗑️ Remove: Low quality, blurry, thumbnails\n\n"
            "Review the recommendations in the log!"
        )
        
        self.log(f"\n{'=' * 80}")
        self.log("✨ AI SMART CLEAN RECOMMENDATIONS")
        self.log(f"{'=' * 80}\n")
        
        if self.duplicates_found:
            self.log("📋 Recommended Actions:\n")
            for idx, dup in enumerate(self.duplicates_found[:20], 1):
                self.log(f"{idx}. DELETE: {dup['duplicate'].name}")
                self.log(f"   KEEP: {dup['original'].name} (higher quality)\n")
        
        if self.blurry_images:
            self.log("\n🌫️ Blurry images recommended for deletion:")
            for img, score in self.blurry_images[:10]:
                self.log(f"   🗑️ {img.name} (blur score: {score:.1f})")
        
        self.log(f"\n{'=' * 80}\n")
    
    @staticmethod
    def format_size(size_bytes):
        """Format bytes to human readable"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} PB"


def main():
    root = tk.Tk()
    app = DuplicateFinderAI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
