"""
File Processing Module for File Chunking and Hash Calculation
This module handles splitting large files into chunks and calculating various hash algorithms.
"""

import hashlib
import os
from pathlib import Path
from typing import List, Tuple, Dict
import threading


class FileProcessor:
    """
    A class to handle file operations including chunking and hash calculations.
    """
    
    CHUNK_SIZE = 1024 * 1024  # 1MB chunk size
    SUPPORTED_HASH_ALGORITHMS = ['md5', 'sha256', 'sha512']
    
    def __init__(self, file_path: str):
        """
        Initialize FileProcessor with the target file path.
        
        Args:
            file_path (str): Path to the file to be processed
        """
        self.file_path = Path(file_path)
        self.file_size = 0
        self.chunk_count = 0
        self.chunk_hashes: Dict[int, Dict[str, str]] = {}
        self.file_hashes: Dict[str, str] = {}
        
        if self.file_path.exists():
            self.file_size = self.file_path.stat().st_size
            self.chunk_count = (self.file_size + self.CHUNK_SIZE - 1) // self.CHUNK_SIZE
    
    def calculate_file_hash(self, algorithm: str) -> str:
        """
        Calculate hash for the entire file using specified algorithm.
        
        Args:
            algorithm (str): Hash algorithm ('md5', 'sha256', 'sha512')
            
        Returns:
            str: Hexadecimal hash string
        """
        if algorithm not in self.SUPPORTED_HASH_ALGORITHMS:
            raise ValueError(f"Unsupported hash algorithm: {algorithm}")
        
        hasher = hashlib.new(algorithm)
        
        with open(self.file_path, 'rb') as file:
            while chunk := file.read(8192):  # Read in 8KB blocks for efficiency
                hasher.update(chunk)
        
        return hasher.hexdigest()
    
    def calculate_chunk_hash(self, chunk_data: bytes, algorithm: str) -> str:
        """
        Calculate hash for a specific chunk of data.
        
        Args:
            chunk_data (bytes): The chunk data to hash
            algorithm (str): Hash algorithm ('md5', 'sha256', 'sha512')
            
        Returns:
            str: Hexadecimal hash string
        """
        if algorithm not in self.SUPPORTED_HASH_ALGORITHMS:
            raise ValueError(f"Unsupported hash algorithm: {algorithm}")
        
        hasher = hashlib.new(algorithm)
        hasher.update(chunk_data)
        return hasher.hexdigest()
    
    def split_file_and_calculate_hashes(self, output_dir: str = None, 
                                      progress_callback=None) -> Dict:
        """
        Split file into chunks and calculate hashes for each chunk and the entire file.
        
        Args:
            output_dir (str): Directory to save chunks (optional)
            progress_callback: Callback function to report progress
            
        Returns:
            Dict: Dictionary containing chunk hashes and file hashes
        """
        if not self.file_path.exists():
            raise FileNotFoundError(f"File not found: {self.file_path}")
        
        if output_dir:
            output_path = Path(output_dir)
            output_path.mkdir(exist_ok=True)
        
        # Calculate file hashes first
        for algorithm in self.SUPPORTED_HASH_ALGORITHMS:
            self.file_hashes[algorithm] = self.calculate_file_hash(algorithm)
            if progress_callback:
                progress_callback(f"Calculated {algorithm.upper()} hash for entire file")
        
        # Split file into chunks and calculate chunk hashes
        with open(self.file_path, 'rb') as input_file:
            chunk_index = 0
            
            while True:
                chunk_data = input_file.read(self.CHUNK_SIZE)
                if not chunk_data:
                    break
                
                # Calculate hashes for this chunk
                chunk_hash_dict = {}
                for algorithm in self.SUPPORTED_HASH_ALGORITHMS:
                    chunk_hash_dict[algorithm] = self.calculate_chunk_hash(chunk_data, algorithm)
                
                self.chunk_hashes[chunk_index] = chunk_hash_dict
                
                # Save chunk to file if output directory is specified
                if output_dir:
                    chunk_filename = f"{self.file_path.stem}_chunk_{chunk_index:04d}.bin"
                    chunk_path = output_path / chunk_filename
                    with open(chunk_path, 'wb') as chunk_file:
                        chunk_file.write(chunk_data)
                
                chunk_index += 1
                
                if progress_callback:
                    progress = (chunk_index / self.chunk_count) * 100
                    progress_callback(f"Processed chunk {chunk_index}/{self.chunk_count} ({progress:.1f}%)")
        
        return {
            'file_hashes': self.file_hashes,
            'chunk_hashes': self.chunk_hashes,
            'chunk_count': chunk_index,
            'file_size': self.file_size
        }
    
    def save_hash_report(self, output_file: str) -> None:
        """
        Save hash calculation results to a text file.
        
        Args:
            output_file (str): Path to output file
        """
        with open(output_file, 'w') as f:
            f.write("FILE HASH REPORT\n")
            f.write("=" * 50 + "\n\n")
            
            f.write(f"Source File: {self.file_path}\n")
            f.write(f"File Size: {self.file_size:,} bytes\n")
            f.write(f"Chunk Count: {len(self.chunk_hashes)}\n")
            f.write(f"Chunk Size: {self.CHUNK_SIZE:,} bytes\n\n")
            
            # File hashes
            f.write("ENTIRE FILE HASHES:\n")
            f.write("-" * 30 + "\n")
            for algorithm, hash_value in self.file_hashes.items():
                f.write(f"{algorithm.upper()}: {hash_value}\n")
            f.write("\n")
            
            # Chunk hashes
            f.write("CHUNK HASHES:\n")
            f.write("-" * 30 + "\n")
            for chunk_index, hashes in self.chunk_hashes.items():
                f.write(f"Chunk {chunk_index:04d}:\n")
                for algorithm, hash_value in hashes.items():
                    f.write(f"  {algorithm.upper()}: {hash_value}\n")
                f.write("\n")
    
    def get_file_info(self) -> Dict:
        """
        Get basic information about the file.
        
        Returns:
            Dict: File information including size, chunk count, etc.
        """
        return {
            'file_path': str(self.file_path),
            'file_size': self.file_size,
            'chunk_count': self.chunk_count,
            'chunk_size': self.CHUNK_SIZE,
            'exists': self.file_path.exists()
        }