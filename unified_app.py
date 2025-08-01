"""
100MB File Processing & PGP Tool
Purpose: Split 100MB file into 1MB chunks, calculate MD5/SHA256/SHA512 hashes, and PGP encrypt/decrypt.
Single-page unified workflow application.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os, time
from pathlib import Path

from file_processor import FileProcessor
from pgp_handler import PGPHandler


class UnifiedFileProcessor:
    """
    Single-page unified file processing application.
    """
    
    def __init__(self, root: tk.Tk):
        """Initialize the unified application."""
        self.root = root
        self.root.title("File Processing & PGP Tool - Unified Workflow")
        self.root.geometry("1000x800")
        self.root.minsize(900, 700)
        
        # Initialize handlers
        self.file_processor: FileProcessor = None
        self.pgp_handler = PGPHandler()
        
        # Variables
        self.selected_file = tk.StringVar()
        self.output_directory = tk.StringVar(value=os.getcwd())
        self.progress_var = tk.DoubleVar()
        self.status_var = tk.StringVar(value="Ready - Select a file to begin")
        
        # Results storage
        self.processing_results = None
        self.encrypted_file = None
        
        # Current step tracking
        self.current_step = 1
        
        self.setup_ui()
        self.refresh_keys()
        
    def setup_ui(self):
        """Set up the unified user interface."""
        # Header
        self.create_header()
        
        # Main workflow area
        self.create_workflow_area()
        
        # Progress and status
        self.create_progress_section()
        
        # Results area
        self.create_results_section()
        
        # Status bar
        self.create_status_bar()
        
    def create_header(self):
        """Create application header."""
        header_frame = ttk.Frame(self.root)
        header_frame.pack(fill=tk.X, padx=10, pady=5)
        
        title_label = ttk.Label(header_frame, text="🔐 Unified File Processing & PGP Tool", 
                               font=('TkDefaultFont', 16, 'bold'))
        title_label.pack()
        
        subtitle_label = ttk.Label(header_frame, 
                                  text="100MB File → 1MB Chunks → MD5/SHA256/SHA512 → PGP Encrypt/Decrypt",
                                  font=('TkDefaultFont', 10), foreground='blue')
        subtitle_label.pack()
        
    def create_workflow_area(self):
        """Create the main workflow area."""
        # Main container with steps
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left side - Input and controls
        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))
        
        # Right side - Log and results
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.create_input_section(left_frame)
        self.create_pgp_section(left_frame)
        self.create_action_buttons(left_frame)
        self.create_log_section(right_frame)
        
    def create_input_section(self, parent):
        """Create file input section."""
        input_frame = ttk.LabelFrame(parent, text="📁 Step 1: File Input", padding=10)
        input_frame.pack(fill=tk.X, pady=5)
        
        # File selection
        ttk.Label(input_frame, text="Select File (up to 100MB):").pack(anchor=tk.W)
        file_frame = ttk.Frame(input_frame)
        file_frame.pack(fill=tk.X, pady=2)
        
        ttk.Entry(file_frame, textvariable=self.selected_file, width=40).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(file_frame, text="Browse", command=self.browse_file).pack(side=tk.RIGHT, padx=(5, 0))
        
        # Output directory
        ttk.Label(input_frame, text="Output Directory:").pack(anchor=tk.W, pady=(10, 0))
        output_frame = ttk.Frame(input_frame)
        output_frame.pack(fill=tk.X, pady=2)
        
        ttk.Entry(output_frame, textvariable=self.output_directory, width=40).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(output_frame, text="Browse", command=self.browse_output_dir).pack(side=tk.RIGHT, padx=(5, 0))
        
        # Options
        options_frame = ttk.Frame(input_frame)
        options_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.save_chunks_var = tk.BooleanVar(value=True)
        self.save_report_var = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(options_frame, text="Save 1MB chunks", variable=self.save_chunks_var).pack(anchor=tk.W)
        ttk.Checkbutton(options_frame, text="Save hash report", variable=self.save_report_var).pack(anchor=tk.W)
        
    def create_pgp_section(self, parent):
        """Create PGP section."""
        pgp_frame = ttk.LabelFrame(parent, text="🔐 Step 2: PGP Operations", padding=10)
        pgp_frame.pack(fill=tk.X, pady=5)
        
        # Key management
        key_mgmt_frame = ttk.Frame(pgp_frame)
        key_mgmt_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(key_mgmt_frame, text="Available Keys:").pack(anchor=tk.W)
        
        self.key_listbox = tk.Listbox(key_mgmt_frame, height=3)
        self.key_listbox.pack(fill=tk.X, pady=2)
        
        # Key buttons
        key_buttons = ttk.Frame(key_mgmt_frame)
        key_buttons.pack(fill=tk.X, pady=2)
        
        ttk.Button(key_buttons, text="Generate Key", command=self.generate_key_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(key_buttons, text="Refresh", command=self.refresh_keys).pack(side=tk.LEFT, padx=2)
        
        # Encryption target
        ttk.Label(pgp_frame, text="Recipient (for encryption):").pack(anchor=tk.W, pady=(10, 0))
        self.recipient_var = tk.StringVar()
        self.recipient_combo = ttk.Combobox(pgp_frame, textvariable=self.recipient_var, width=50)
        self.recipient_combo.pack(fill=tk.X, pady=2)
        
        # Decryption passphrase
        ttk.Label(pgp_frame, text="Passphrase (for decryption):").pack(anchor=tk.W, pady=(10, 0))
        self.passphrase_var = tk.StringVar()
        ttk.Entry(pgp_frame, textvariable=self.passphrase_var, show="*", width=50).pack(fill=tk.X, pady=2)
        
    def create_action_buttons(self, parent):
        """Create main action buttons."""
        action_frame = ttk.LabelFrame(parent, text="🚀 Actions", padding=10)
        action_frame.pack(fill=tk.X, pady=5)
        
        # Process button (main workflow)
        ttk.Button(action_frame, text="🔄 Process File (Chunk + Hash + Encrypt)", 
                  command=self.start_complete_workflow, style="Accent.TButton").pack(fill=tk.X, pady=2)
        
        # Individual actions
        ttk.Separator(action_frame, orient='horizontal').pack(fill=tk.X, pady=5)
        
        ttk.Button(action_frame, text="📊 Only Process & Hash", 
                  command=self.start_processing_only).pack(fill=tk.X, pady=1)
        
        ttk.Button(action_frame, text="🔐 Only Encrypt Processed File", 
                  command=self.encrypt_processed_file).pack(fill=tk.X, pady=1)
        
        ttk.Button(action_frame, text="🔓 Decrypt File (Test Encrypted File)", 
                  command=self.decrypt_file).pack(fill=tk.X, pady=1)
        
        # Store reference to action frame for dynamic updates
        self.action_frame = action_frame
        
        # Quick decrypt button for last encrypted file (will be added dynamically)
        
    def create_progress_section(self):
        """Create progress section."""
        progress_frame = ttk.LabelFrame(self.root, text="📈 Progress", padding=10)
        progress_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Step indicator
        self.step_label = ttk.Label(progress_frame, text="Step 1/4: Ready", font=('TkDefaultFont', 10, 'bold'))
        self.step_label.pack(anchor=tk.W)
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=5)
        
        # Current operation
        self.operation_label = ttk.Label(progress_frame, text="", foreground='blue')
        self.operation_label.pack(anchor=tk.W)
        
    def create_log_section(self, parent):
        """Create log section."""
        log_frame = ttk.LabelFrame(parent, text="📝 Process Log", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, width=60)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Log controls (simplified)
        ttk.Button(log_frame, text="Clear Log", command=self.clear_log).pack(pady=2)
        
    def create_results_section(self):
        """Create results section."""
        results_frame = ttk.LabelFrame(self.root, text="📊 Results Summary", padding=10)
        results_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Results display
        self.results_label = ttk.Label(results_frame, text="No results yet", wraplength=800)
        self.results_label.pack(anchor=tk.W)
        
        # Results button (simplified)
        ttk.Button(results_frame, text="View Full Results", command=self.view_full_results).pack(pady=2)
        
    def create_status_bar(self):
        """Create status bar."""
        status_frame = ttk.Frame(self.root)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        ttk.Label(status_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W).pack(fill=tk.X, padx=5, pady=2)
        
    def browse_file(self):
        """Browse and select input file."""
        filename = filedialog.askopenfilename(
            title="Select File to Process (up to 100MB)",
            filetypes=[("All files", "*.*")]
        )
        if filename:
            self.selected_file.set(filename)
            file_size = os.path.getsize(filename) / (1024 * 1024)  # MB
            self.log(f"📁 Selected file: {filename}")
            self.log(f"📏 File size: {file_size:.2f} MB")
            if file_size > 100:
                self.log("⚠️ Warning: File is larger than 100MB")
                
    def browse_output_dir(self):
        """Browse and select output directory."""
        directory = filedialog.askdirectory(title="Select Output Directory")
        if directory:
            self.output_directory.set(directory)
            self.log(f"📂 Output directory: {directory}")
            
    def log(self, message: str):
        """Add message to log."""
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
        
    def update_status(self, message: str):
        """Update status bar."""
        self.status_var.set(message)
        self.root.update_idletasks()
        
    def update_step(self, step: int, total: int, description: str):
        """Update step indicator."""
        self.current_step = step
        self.step_label.config(text=f"Step {step}/{total}: {description}")
        self.operation_label.config(text=description)
        
    def start_complete_workflow(self):
        """Start the complete workflow: Process + Hash + Encrypt."""
        if not self.validate_inputs():
            return
            
        thread = threading.Thread(target=self.complete_workflow_thread, daemon=True)
        thread.start()
        
    def start_processing_only(self):
        """Start only processing and hashing."""
        if not self.validate_inputs():
            return
            
        thread = threading.Thread(target=self.processing_only_thread, daemon=True)
        thread.start()
        
    def validate_inputs(self):
        """Validate inputs before processing."""
        if not self.selected_file.get():
            messagebox.showerror("Error", "Please select a file to process")
            return False
            
        if not os.path.exists(self.selected_file.get()):
            messagebox.showerror("Error", "Selected file does not exist")
            return False
            
        return True
        
    def complete_workflow_thread(self):
        """Complete workflow in separate thread."""
        try:
            # Step 1: Process file
            self.update_step(1, 4, "Processing file and calculating hashes")
            self.process_file_internal()
            
            # Step 2: Check if we have keys for encryption
            keys = self.pgp_handler.list_keys()
            if not keys or not self.recipient_var.get():
                self.log("⚠️ No PGP keys available - skipping encryption")
                self.update_step(4, 4, "Complete (no encryption - no keys)")
                self.finalize_workflow()
                return
                
            # Step 3: Encrypt processed file
            self.update_step(3, 4, "Encrypting processed file with PGP")
            self.encrypt_file_internal()
            
            # Step 4: Complete
            self.update_step(4, 4, "Workflow completed successfully")
            self.finalize_workflow()
            
        except Exception as e:
            self.log(f"❌ Workflow failed: {str(e)}")
            self.update_status("Workflow failed")
            messagebox.showerror("Workflow Error", f"Workflow failed: {str(e)}")
            
    def processing_only_thread(self):
        """Processing only in separate thread."""
        try:
            self.update_step(1, 2, "Processing file and calculating hashes")
            self.process_file_internal()
            self.update_step(2, 2, "Processing completed")
            self.finalize_workflow()
        except Exception as e:
            self.log(f"❌ Processing failed: {str(e)}")
            self.update_status("Processing failed")
            
    def process_file_internal(self):
        """Internal file processing method."""
        self.file_processor = FileProcessor(self.selected_file.get())
        
        output_dir = None
        if self.save_chunks_var.get():
            output_dir = os.path.join(self.output_directory.get(), "chunks")
            
        def progress_callback(message):
            self.log(message)
            # Extract progress if available
            if "%" in message:
                try:
                    progress = float(message.split("(")[1].split("%")[0])
                    self.progress_var.set(progress)
                except:
                    pass
                    
        # Process file
        self.processing_results = self.file_processor.split_file_and_calculate_hashes(
            output_dir=output_dir,
            progress_callback=progress_callback
        )
        
        # Save hash report
        if self.save_report_var.get():
            report_file = os.path.join(self.output_directory.get(), "hash_report.txt")
            self.file_processor.save_hash_report(report_file)
            self.log(f"📄 Hash report saved: {report_file}")
            
        self.log("✅ File processing completed successfully")
        self.update_results_summary()
        
    def encrypt_file_internal(self):
        """Internal file encryption method."""
        if not self.processing_results:
            self.log("❌ No processed file to encrypt")
            return
            
        # Encrypt the original file
        input_file = self.selected_file.get()
        file_name = Path(input_file).stem
        encrypted_file = os.path.join(self.output_directory.get(), f"{file_name}_encrypted.pgp")
        
        result = self.pgp_handler.encrypt_file(
            input_file,
            encrypted_file,
            [self.recipient_var.get()]
        )
        
        if result['success']:
            self.encrypted_file = encrypted_file
            self.log(f"🔐 File encrypted successfully: {encrypted_file}")
            # Refresh actions to show quick decrypt button
            self.refresh_action_buttons()
        else:
            self.log(f"❌ Encryption failed: {result['message']}")
            raise Exception(f"Encryption failed: {result['message']}")
            
    def encrypt_processed_file(self):
        """Encrypt already processed file."""
        if not self.processing_results:
            messagebox.showerror("Error", "Please process file first")
            return
            
        if not self.recipient_var.get():
            messagebox.showerror("Error", "Please select a recipient")
            return
            
        thread = threading.Thread(target=self.encrypt_only_thread, daemon=True)
        thread.start()
        
    def encrypt_only_thread(self):
        """Encrypt only in separate thread."""
        try:
            self.update_step(1, 1, "Encrypting file with PGP")
            self.encrypt_file_internal()
            self.log("✅ Encryption completed")
            self.update_status("Encryption completed")
        except Exception as e:
            self.log(f"❌ Encryption failed: {str(e)}")
            
    def decrypt_file(self):
        """Decrypt a PGP file."""
        encrypted_file = filedialog.askopenfilename(
            title="Select Encrypted File to Decrypt",
            filetypes=[("PGP files", "*.pgp"), ("GPG files", "*.gpg"), ("All files", "*.*")]
        )
        
        if not encrypted_file:
            return
            
        output_file = filedialog.asksaveasfilename(
            title="Save Decrypted File As",
            filetypes=[("All files", "*.*")]
        )
        
        if not output_file:
            return
            
        try:
            result = self.pgp_handler.decrypt_file(
                encrypted_file,
                output_file,
                self.passphrase_var.get() if self.passphrase_var.get() else None
            )
            
            if result['success']:
                self.log(f"🔓 File decrypted successfully: {output_file}")
                messagebox.showinfo("Success", f"File decrypted: {output_file}")
            else:
                self.log(f"❌ Decryption failed: {result['message']}")
                messagebox.showerror("Error", result['message'])
                
        except Exception as e:
            self.log(f"❌ Decryption error: {str(e)}")
            messagebox.showerror("Error", f"Decryption failed: {str(e)}")
    
    def quick_decrypt_last(self):
        """Quick decrypt the last encrypted file."""
        if not hasattr(self, 'encrypted_file') or not self.encrypted_file:
            messagebox.showerror("Error", "No encrypted file to decrypt")
            return
            
        if not os.path.exists(self.encrypted_file):
            messagebox.showerror("Error", f"Encrypted file not found: {self.encrypted_file}")
            return
            
        # Auto-generate output filename
        base_name = Path(self.encrypted_file).stem.replace('_encrypted', '')
        output_file = os.path.join(self.output_directory.get(), f"{base_name}_decrypted.bin")
        
        try:
            self.log(f"🔓 Quick decrypting: {self.encrypted_file}")
            self.log(f"📁 Output: {output_file}")
            
            result = self.pgp_handler.decrypt_file(
                self.encrypted_file,
                output_file,
                self.passphrase_var.get() if self.passphrase_var.get() else None
            )
            
            if result['success']:
                self.log(f"✅ File decrypted successfully: {output_file}")
                
                # Compare file sizes
                original_size = os.path.getsize(self.selected_file.get()) if self.selected_file.get() and os.path.exists(self.selected_file.get()) else 0
                decrypted_size = os.path.getsize(output_file)
                
                if original_size == decrypted_size:
                    self.log(f"✅ File sizes match! Original: {original_size:,} bytes, Decrypted: {decrypted_size:,} bytes")
                    messagebox.showinfo("Success!", 
                                      f"🎉 Decryption successful!\n\n"
                                      f"✅ File sizes match perfectly:\n"
                                      f"Original: {original_size:,} bytes\n"
                                      f"Decrypted: {decrypted_size:,} bytes\n\n"
                                      f"📁 Decrypted file: {output_file}")
                else:
                    self.log(f"⚠️ File size mismatch! Original: {original_size:,}, Decrypted: {decrypted_size:,}")
                    messagebox.showwarning("Size Mismatch", 
                                         f"Decryption completed but file sizes don't match:\n"
                                         f"Original: {original_size:,} bytes\n"
                                         f"Decrypted: {decrypted_size:,} bytes")
            else:
                self.log(f"❌ Decryption failed: {result['message']}")
                messagebox.showerror("Decryption Failed", 
                                   f"Failed to decrypt file:\n{result['message']}\n\n"
                                   f"💡 Make sure you entered the correct passphrase!")
                
        except Exception as e:
            self.log(f"❌ Quick decryption error: {str(e)}")
            messagebox.showerror("Error", f"Decryption failed: {str(e)}")
    
    def refresh_action_buttons(self):
        """Refresh action buttons to show/hide dynamic options."""
        # Add quick decrypt button if encrypted file exists
        if hasattr(self, 'encrypted_file') and self.encrypted_file and os.path.exists(self.encrypted_file):
            # Check if button already exists
            if not hasattr(self, 'quick_decrypt_button'):
                self.quick_decrypt_button = ttk.Button(
                    self.action_frame, 
                    text="🔓 Quick Decrypt Last File", 
                    command=self.quick_decrypt_last
                )
                self.quick_decrypt_button.pack(fill=tk.X, pady=1)
                self.log("🔓 Quick decrypt option now available!")
            
    def finalize_workflow(self):
        """Finalize workflow."""
        self.progress_var.set(100)
        self.update_status("Workflow completed")
        
    def update_results_summary(self):
        """Update results summary."""
        if not self.processing_results:
            return
            
        summary = (f"✅ Processed: {self.processing_results['chunk_count']} chunks, "
                  f"{self.processing_results['file_size']:,} bytes total")
        
        if self.encrypted_file:
            summary += f" | 🔐 Encrypted: {Path(self.encrypted_file).name}"
            
        self.results_label.config(text=summary)
        
    def refresh_keys(self):
        """Refresh PGP keys list."""
        try:
            keys = self.pgp_handler.list_keys()
            self.key_listbox.delete(0, tk.END)
            key_options = []
            
            for key in keys:
                user_info = key['uids'][0] if key['uids'] else 'No UID'
                key_info = f"🔐 {user_info}"
                self.key_listbox.insert(tk.END, key_info)
                key_options.append(key['keyid'])
                
            self.recipient_combo['values'] = key_options
            if key_options:
                self.recipient_combo.set(key_options[0])
                
            self.log(f"🔑 Found {len(keys)} PGP keys")
        except Exception as e:
            self.log(f"❌ Error refreshing keys: {str(e)}")
            
    def generate_key_dialog(self):
        """Generate new PGP key pair."""
        dialog = KeyGenerationDialog(self.root, self.pgp_handler, self.refresh_keys)
        
    def view_full_results(self):
        """View full results in separate window."""
        if not self.processing_results:
            messagebox.showinfo("No Results", "No processing results available")
            return
            
        # Create results window
        results_window = tk.Toplevel(self.root)
        results_window.title("📊 Full Processing Results")
        results_window.geometry("800x600")
        results_window.transient(self.root)
        
        text_widget = scrolledtext.ScrolledText(results_window, wrap=tk.WORD)
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Build results text
        results_text = "COMPLETE FILE PROCESSING RESULTS\n"
        results_text += "=" * 60 + "\n\n"
        
        results_text += f"📁 Source File: {self.selected_file.get()}\n"
        results_text += f"📏 File Size: {self.processing_results['file_size']:,} bytes\n"
        results_text += f"🔢 Chunk Count: {self.processing_results['chunk_count']}\n"
        results_text += f"📦 Chunk Size: {FileProcessor.CHUNK_SIZE:,} bytes\n\n"
        
        # File hashes
        results_text += "🔐 ENTIRE FILE HASHES:\n"
        results_text += "-" * 30 + "\n"
        for algorithm, hash_value in self.processing_results['file_hashes'].items():
            results_text += f"  {algorithm.upper()}: {hash_value}\n"
        results_text += "\n"
        
        # Chunk hashes
        results_text += "📦 CHUNK HASHES:\n"
        results_text += "-" * 30 + "\n"
        for chunk_index, hashes in self.processing_results['chunk_hashes'].items():
            results_text += f"Chunk {chunk_index:04d}:\n"
            for algorithm, hash_value in hashes.items():
                results_text += f"  {algorithm.upper()}: {hash_value}\n"
            results_text += "\n"
            
        text_widget.insert(1.0, results_text)
        text_widget.configure(state='disabled')
        
        ttk.Button(results_window, text="Close", command=results_window.destroy).pack(pady=5)
        
    def clear_log(self):
        """Clear log display."""
        self.log_text.delete(1.0, tk.END)
        



class KeyGenerationDialog:
    """Dialog for generating new PGP key pairs."""
    
    def __init__(self, parent, pgp_handler: PGPHandler, refresh_callback):
        self.pgp_handler = pgp_handler
        self.refresh_callback = refresh_callback
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Generate New Key Pair")
        self.dialog.geometry("400x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_dialog()
        
    def setup_dialog(self):
        """Set up the key generation dialog."""
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Name field
        ttk.Label(main_frame, text="Name:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.name_var, width=30).grid(row=0, column=1, padx=10, pady=5)
        
        # Email field
        ttk.Label(main_frame, text="Email:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.email_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.email_var, width=30).grid(row=1, column=1, padx=10, pady=5)
        
        # Passphrase field
        ttk.Label(main_frame, text="Passphrase:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.passphrase_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.passphrase_var, show="*", width=30).grid(row=2, column=1, padx=10, pady=5)
        
        # Key type
        ttk.Label(main_frame, text="Key Type:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.key_type_var = tk.StringVar(value="RSA")
        type_combo = ttk.Combobox(main_frame, textvariable=self.key_type_var, values=["RSA"], state="readonly")
        type_combo.grid(row=3, column=1, padx=10, pady=5)
        
        # Key length
        ttk.Label(main_frame, text="Key Length:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.key_length_var = tk.StringVar(value="2048")
        length_combo = ttk.Combobox(main_frame, textvariable=self.key_length_var, 
                                   values=["2048", "3072", "4096"], state="readonly")
        length_combo.grid(row=4, column=1, padx=10, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Generate", command=self.generate_key).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.dialog.destroy).pack(side=tk.LEFT, padx=5)
        
    def generate_key(self):
        """Generate the key pair."""
        if not all([self.name_var.get(), self.email_var.get(), self.passphrase_var.get()]):
            messagebox.showerror("Error", "Please fill in all fields")
            return
            
        try:
            result = self.pgp_handler.generate_key_pair(
                self.name_var.get(),
                self.email_var.get(),
                self.passphrase_var.get(),
                self.key_type_var.get(),
                int(self.key_length_var.get())
            )
            
            if result['success']:
                messagebox.showinfo("Success", f"Key pair generated successfully!\nFingerprint: {result['fingerprint']}")
                self.refresh_callback()
                self.dialog.destroy()
            else:
                messagebox.showerror("Error", result['message'])
        except Exception as e:
            messagebox.showerror("Error", f"Key generation failed: {str(e)}")


def main():
    """Main function."""
    root = tk.Tk()
    app = UnifiedFileProcessor(root)
    root.mainloop()


if __name__ == "__main__":
    main()