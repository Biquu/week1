"""
PGP Handler Module for File Encryption and Decryption
This module provides PGP encryption and decryption functionality using python-gnupg.
"""

import gnupg
import os
import tempfile
from pathlib import Path
from typing import Optional, Dict, List
import logging


class PGPHandler:
    """
    A class to handle PGP encryption and decryption operations.
    """
    
    def __init__(self, gnupg_home: str = None):
        """
        Initialize PGP handler with optional custom GnuPG home directory.
        
        Args:
            gnupg_home (str): Custom GnuPG home directory path
        """
        self.gnupg_home = gnupg_home or os.path.expanduser("~/.gnupg")
        self.gpg = gnupg.GPG(gnupghome=self.gnupg_home)
        
        # Set up logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def generate_key_pair(self, name: str, email: str, passphrase: str, 
                         key_type: str = "RSA", key_length: int = 2048) -> Dict:
        """
        Generate a new PGP key pair.
        
        Args:
            name (str): Name for the key
            email (str): Email address for the key
            passphrase (str): Passphrase to protect the private key
            key_type (str): Type of key to generate (default: RSA)
            key_length (int): Length of the key in bits (default: 2048)
            
        Returns:
            Dict: Result of key generation with key fingerprint
        """
        input_data = self.gpg.gen_key_input(
            name_real=name,
            name_email=email,
            passphrase=passphrase,
            key_type=key_type,
            key_length=key_length
        )
        
        self.logger.info(f"Generating key pair for {name} <{email}>...")
        key = self.gpg.gen_key(input_data)
        
        if key.fingerprint:
            self.logger.info(f"Key pair generated successfully. Fingerprint: {key.fingerprint}")
            return {
                'success': True,
                'fingerprint': key.fingerprint,
                'message': 'Key pair generated successfully'
            }
        else:
            self.logger.error("Failed to generate key pair")
            return {
                'success': False,
                'fingerprint': None,
                'message': 'Failed to generate key pair'
            }
    
    def list_keys(self, secret: bool = False) -> List[Dict]:
        """
        List available PGP keys.
        
        Args:
            secret (bool): If True, list secret (private) keys, otherwise public keys
            
        Returns:
            List[Dict]: List of key information dictionaries
        """
        keys = self.gpg.list_keys(secret=secret)
        key_list = []
        
        for key in keys:
            key_info = {
                'fingerprint': key['fingerprint'],
                'keyid': key['keyid'],
                'uids': key['uids'],
                'length': key['length'],
                'algo': key['algo'],
                'created': key['date'],
                'expires': key['expires'] if key['expires'] else 'Never'
            }
            key_list.append(key_info)
        
        return key_list
    
    def import_key(self, key_data: str) -> Dict:
        """
        Import a PGP key from key data string.
        
        Args:
            key_data (str): PGP key data in ASCII armored format
            
        Returns:
            Dict: Import result information
        """
        import_result = self.gpg.import_keys(key_data)
        
        if import_result.count > 0:
            self.logger.info(f"Successfully imported {import_result.count} key(s)")
            return {
                'success': True,
                'count': import_result.count,
                'fingerprints': import_result.fingerprints,
                'message': f'Successfully imported {import_result.count} key(s)'
            }
        else:
            self.logger.error("Failed to import key")
            return {
                'success': False,
                'count': 0,
                'fingerprints': [],
                'message': 'Failed to import key'
            }
    
    def export_key(self, key_id: str, secret: bool = False) -> Optional[str]:
        """
        Export a PGP key in ASCII armored format.
        
        Args:
            key_id (str): Key ID or fingerprint to export
            secret (bool): If True, export private key, otherwise public key
            
        Returns:
            Optional[str]: ASCII armored key data, or None if export failed
        """
        try:
            key_data = self.gpg.export_keys(key_id, secret=secret)
            if key_data:
                self.logger.info(f"Key exported successfully: {key_id}")
                return key_data
            else:
                self.logger.error(f"Failed to export key: {key_id}")
                return None
        except Exception as e:
            self.logger.error(f"Error exporting key {key_id}: {str(e)}")
            return None
    
    def encrypt_file(self, input_file: str, output_file: str, recipients: List[str], 
                    sign: str = None, passphrase: str = None) -> Dict:
        """
        Encrypt a file using PGP.
        
        Args:
            input_file (str): Path to input file
            output_file (str): Path to output encrypted file
            recipients (List[str]): List of recipient key IDs or emails
            sign (str): Key ID to sign with (optional)
            passphrase (str): Passphrase for signing key (required if signing)
            
        Returns:
            Dict: Encryption result information
        """
        try:
            input_path = Path(input_file)
            output_path = Path(output_file)
            
            if not input_path.exists():
                return {
                    'success': False,
                    'message': f'Input file not found: {input_file}'
                }
            
            with open(input_path, 'rb') as f:
                encrypted_data = self.gpg.encrypt(
                    f.read(),
                    recipients=recipients,
                    sign=sign,
                    passphrase=passphrase,
                    armor=False  # Binary output for efficiency
                )
            
            if encrypted_data.ok:
                with open(output_path, 'wb') as f:
                    f.write(encrypted_data.data)
                
                self.logger.info(f"File encrypted successfully: {output_file}")
                return {
                    'success': True,
                    'message': 'File encrypted successfully',
                    'output_file': str(output_path)
                }
            else:
                self.logger.error(f"Encryption failed: {encrypted_data.status}")
                return {
                    'success': False,
                    'message': f'Encryption failed: {encrypted_data.status}'
                }
                
        except Exception as e:
            self.logger.error(f"Error encrypting file: {str(e)}")
            return {
                'success': False,
                'message': f'Error encrypting file: {str(e)}'
            }
    
    def decrypt_file(self, input_file: str, output_file: str, 
                    passphrase: str = None) -> Dict:
        """
        Decrypt a PGP encrypted file.
        
        Args:
            input_file (str): Path to encrypted input file
            output_file (str): Path to decrypted output file
            passphrase (str): Passphrase for decryption
            
        Returns:
            Dict: Decryption result information
        """
        try:
            input_path = Path(input_file)
            output_path = Path(output_file)
            
            if not input_path.exists():
                return {
                    'success': False,
                    'message': f'Input file not found: {input_file}'
                }
            
            with open(input_path, 'rb') as f:
                decrypted_data = self.gpg.decrypt(
                    f.read(),
                    passphrase=passphrase
                )
            
            if decrypted_data.ok:
                with open(output_path, 'wb') as f:
                    f.write(decrypted_data.data)
                
                self.logger.info(f"File decrypted successfully: {output_file}")
                return {
                    'success': True,
                    'message': 'File decrypted successfully',
                    'output_file': str(output_path),
                    'signature_info': {
                        'valid': decrypted_data.valid,
                        'fingerprint': decrypted_data.fingerprint,
                        'username': decrypted_data.username
                    }
                }
            else:
                self.logger.error(f"Decryption failed: {decrypted_data.status}")
                return {
                    'success': False,
                    'message': f'Decryption failed: {decrypted_data.status}'
                }
                
        except Exception as e:
            self.logger.error(f"Error decrypting file: {str(e)}")
            return {
                'success': False,
                'message': f'Error decrypting file: {str(e)}'
            }
    
    def encrypt_string(self, data: str, recipients: List[str], 
                      sign: str = None, passphrase: str = None) -> Dict:
        """
        Encrypt a string using PGP.
        
        Args:
            data (str): String data to encrypt
            recipients (List[str]): List of recipient key IDs or emails
            sign (str): Key ID to sign with (optional)
            passphrase (str): Passphrase for signing key (required if signing)
            
        Returns:
            Dict: Encryption result with encrypted data
        """
        try:
            encrypted_data = self.gpg.encrypt(
                data,
                recipients=recipients,
                sign=sign,
                passphrase=passphrase,
                armor=True  # ASCII armored output for string data
            )
            
            if encrypted_data.ok:
                return {
                    'success': True,
                    'encrypted_data': str(encrypted_data),
                    'message': 'String encrypted successfully'
                }
            else:
                return {
                    'success': False,
                    'message': f'Encryption failed: {encrypted_data.status}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'Error encrypting string: {str(e)}'
            }
    
    def decrypt_string(self, encrypted_data: str, passphrase: str = None) -> Dict:
        """
        Decrypt a PGP encrypted string.
        
        Args:
            encrypted_data (str): PGP encrypted string data
            passphrase (str): Passphrase for decryption
            
        Returns:
            Dict: Decryption result with decrypted data
        """
        try:
            decrypted_data = self.gpg.decrypt(encrypted_data, passphrase=passphrase)
            
            if decrypted_data.ok:
                return {
                    'success': True,
                    'decrypted_data': str(decrypted_data),
                    'message': 'String decrypted successfully',
                    'signature_info': {
                        'valid': decrypted_data.valid,
                        'fingerprint': decrypted_data.fingerprint,
                        'username': decrypted_data.username
                    }
                }
            else:
                return {
                    'success': False,
                    'message': f'Decryption failed: {decrypted_data.status}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'Error decrypting string: {str(e)}'
            }
    
    def get_key_info(self, key_id: str) -> Optional[Dict]:
        """
        Get detailed information about a specific key.
        
        Args:
            key_id (str): Key ID or fingerprint
            
        Returns:
            Optional[Dict]: Key information or None if not found
        """
        keys = self.gpg.list_keys()
        for key in keys:
            if key_id in [key['keyid'], key['fingerprint']] or any(key_id in uid for uid in key['uids']):
                return {
                    'fingerprint': key['fingerprint'],
                    'keyid': key['keyid'],
                    'uids': key['uids'],
                    'length': key['length'],
                    'algo': key['algo'],
                    'created': key['date'],
                    'expires': key['expires'] if key['expires'] else 'Never',
                    'trust': key.get('trust', 'Unknown')
                }
        return None
    
    def delete_key(self, key_id: str, delete_secret: bool = True) -> Dict:
        """
        Delete a PGP key pair or public key using force deletion.
        
        Args:
            key_id (str): Key ID or fingerprint to delete
            delete_secret (bool): If True, delete both secret and public keys
            
        Returns:
            Dict: Deletion result information
        """
        import subprocess
        import shutil
        
        try:
            # Get key info first
            key_info = self.get_key_info(key_id)
            if not key_info:
                return {
                    'success': False,
                    'message': f'Key not found: {key_id}'
                }
            
            fingerprint = key_info['fingerprint']
            
            # Check if gpg command is available
            gpg_cmd = shutil.which('gpg')
            if not gpg_cmd:
                return {
                    'success': False,
                    'message': 'GPG command not found in PATH'
                }
            
            success = True
            error_messages = []
            
            if delete_secret:
                # Delete secret key first using command line (more reliable)
                try:
                    cmd = [gpg_cmd, '--batch', '--yes', '--delete-secret-keys', fingerprint]
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                    
                    if result.returncode == 0:
                        self.logger.info(f"Secret key deleted successfully: {fingerprint}")
                    else:
                        # Try alternative method if first fails
                        self.logger.warning(f"First secret key deletion attempt failed: {result.stderr}")
                        error_messages.append(f"Secret key warning: {result.stderr.strip()}")
                        
                except subprocess.TimeoutExpired:
                    error_messages.append("Secret key deletion timed out")
                except Exception as e:
                    error_messages.append(f"Secret key deletion error: {str(e)}")
            
            # Delete public key using command line
            try:
                cmd = [gpg_cmd, '--batch', '--yes', '--delete-keys', fingerprint]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    self.logger.info(f"Public key deleted successfully: {fingerprint}")
                else:
                    error_messages.append(f"Public key deletion failed: {result.stderr.strip()}")
                    success = False
                    
            except subprocess.TimeoutExpired:
                error_messages.append("Public key deletion timed out")
                success = False
            except Exception as e:
                error_messages.append(f"Public key deletion error: {str(e)}")
                success = False
            
            # Verify deletion by checking if key still exists
            remaining_keys = self.gpg.list_keys()
            key_still_exists = any(key['fingerprint'] == fingerprint for key in remaining_keys)
            
            if key_still_exists:
                success = False
                error_messages.append("Key still exists after deletion attempt")
            
            if success and not key_still_exists:
                return {
                    'success': True,
                    'message': 'Key pair deleted successfully',
                    'fingerprint': fingerprint,
                    'keyid': key_info['keyid'],
                    'warnings': error_messages if error_messages else None
                }
            else:
                return {
                    'success': False,
                    'message': f'Key deletion failed: {"; ".join(error_messages)}' if error_messages else 'Unknown deletion error',
                    'fingerprint': fingerprint
                }
                
        except Exception as e:
            self.logger.error(f"Error deleting key {key_id}: {str(e)}")
            return {
                'success': False,
                'message': f'Error deleting key: {str(e)}'
            }
    
    def delete_all_keys(self) -> Dict:
        """
        Delete all keys from the keyring using force deletion.
        
        Returns:
            Dict: Deletion result information
        """
        import subprocess
        import shutil
        
        try:
            # Get all keys
            all_keys = self.gpg.list_keys()
            if not all_keys:
                return {
                    'success': True,
                    'message': 'No keys to delete',
                    'deleted_count': 0
                }
            
            # Check if gpg command is available
            gpg_cmd = shutil.which('gpg')
            if not gpg_cmd:
                return {
                    'success': False,
                    'message': 'GPG command not found in PATH'
                }
            
            deleted_count = 0
            failed_keys = []
            
            for key in all_keys:
                fingerprint = key['fingerprint']
                
                try:
                    # Delete secret key first using command line
                    try:
                        cmd = [gpg_cmd, '--batch', '--yes', '--delete-secret-keys', fingerprint]
                        subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                    except:
                        pass  # Secret key might not exist or fail
                    
                    # Delete public key using command line
                    cmd = [gpg_cmd, '--batch', '--yes', '--delete-keys', fingerprint]
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                    
                    # Verify deletion by checking if key still exists
                    current_keys = self.gpg.list_keys()
                    key_still_exists = any(k['fingerprint'] == fingerprint for k in current_keys)
                    
                    if not key_still_exists:
                        deleted_count += 1
                        self.logger.info(f"Key successfully deleted: {fingerprint}")
                    else:
                        failed_keys.append(fingerprint)
                        self.logger.error(f"Key deletion failed: {fingerprint}")
                        
                except Exception as e:
                    failed_keys.append(fingerprint)
                    self.logger.error(f"Error deleting key {fingerprint}: {str(e)}")
            
            # Final verification - check if any keys remain
            final_keys = self.gpg.list_keys()
            actual_deleted = len(all_keys) - len(final_keys)
            
            if len(final_keys) == 0:
                return {
                    'success': True,
                    'message': f'All keys deleted successfully',
                    'deleted_count': actual_deleted
                }
            elif actual_deleted > 0:
                return {
                    'success': True,
                    'message': f'Partially successful - {actual_deleted} of {len(all_keys)} keys deleted',
                    'deleted_count': actual_deleted,
                    'remaining_keys': len(final_keys)
                }
            else:
                return {
                    'success': False,
                    'message': f'Failed to delete any keys - {len(final_keys)} keys remain',
                    'deleted_count': 0,
                    'failed_keys': [key['fingerprint'] for key in final_keys]
                }
                
        except Exception as e:
            self.logger.error(f"Error deleting all keys: {str(e)}")
            return {
                'success': False,
                'message': f'Error deleting all keys: {str(e)}'
            }
    
    def nuclear_reset_keyring(self) -> Dict:
        """
        Nuclear option: Completely reset the GPG keyring by deleting keyring files.
        This is the most aggressive way to delete all keys when normal deletion fails.
        
        Returns:
            Dict: Reset result information
        """
        import shutil
        import os
        from pathlib import Path
        
        try:
            # Backup current state first
            gnupg_home = Path(self.gnupg_home)
            if not gnupg_home.exists():
                return {
                    'success': True,
                    'message': 'No keyring to reset - GPG home directory does not exist',
                    'deleted_count': 0
                }
            
            # Count existing keys before reset
            try:
                existing_keys = self.gpg.list_keys()
                key_count = len(existing_keys)
            except:
                key_count = 0
            
            # Create backup directory
            backup_dir = gnupg_home.parent / f".gnupg_backup_{int(__import__('time').time())}"
            
            # Files that contain keys and should be deleted for complete reset
            key_files = [
                'pubring.gpg',     # Old format public keyring
                'secring.gpg',     # Old format secret keyring  
                'pubring.kbx',     # New format keyring
                'trustdb.gpg',     # Trust database
                'random_seed',     # Random seed file
                'gpg.conf',        # Configuration (optional)
            ]
            
            deleted_files = []
            
            # Try to backup first
            try:
                if not backup_dir.exists():
                    backup_dir.mkdir(parents=True)
                shutil.copytree(gnupg_home, backup_dir / 'gnupg', dirs_exist_ok=True)
                self.logger.info(f"Backup created at: {backup_dir}")
            except Exception as e:
                self.logger.warning(f"Backup failed, proceeding anyway: {str(e)}")
            
            # Delete key files
            for filename in key_files:
                file_path = gnupg_home / filename
                if file_path.exists():
                    try:
                        file_path.unlink()
                        deleted_files.append(filename)
                        self.logger.info(f"Deleted keyring file: {filename}")
                    except Exception as e:
                        self.logger.error(f"Failed to delete {filename}: {str(e)}")
            
            # Verify reset by checking if keys still exist
            try:
                # Reinitialize GPG after file deletion
                self.gpg = __import__('gnupg').GPG(gnupghome=self.gnupg_home)
                remaining_keys = self.gpg.list_keys()
                remaining_count = len(remaining_keys)
            except:
                remaining_count = 0
            
            if remaining_count == 0:
                return {
                    'success': True,
                    'message': f'Nuclear reset successful - All keyring files deleted',
                    'deleted_count': key_count,
                    'deleted_files': deleted_files,
                    'backup_location': str(backup_dir) if backup_dir.exists() else None
                }
            else:
                return {
                    'success': False,
                    'message': f'Nuclear reset partially failed - {remaining_count} keys still remain',
                    'deleted_count': key_count - remaining_count,
                    'remaining_keys': remaining_count
                }
                
        except Exception as e:
            self.logger.error(f"Nuclear reset failed: {str(e)}")
            return {
                'success': False,
                'message': f'Nuclear reset failed: {str(e)}'
            }