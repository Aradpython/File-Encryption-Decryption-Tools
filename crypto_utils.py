'''
The tools and utilities for cryptography and file encryption/decryption. 
Uses the Fernet algorithm
'''
from cryptography.fernet import Fernet, InvalidToken
import os


# Error class for specific and readible errors
class CryptoError(Exception):
    pass


# Cryptography class 
class Crypto:
    ''' A class designed to create keys and use them for encryption and decryption of files. '''
    def generate_key() -> bytes:
        ''' Creates a key with the Fernet algorithm. '''
        return Fernet.generate_key()

    def save_key(key:bytes, path:os.PathLike, filename:str, allow_override:bool=False) -> bool:
        ''' 
        Attempts to saves the key to the given path as the given filename with the '.key' appended to it. 
        Path must lead to a folder, not a file.
        On success will return True.
        If any errors occur will raise CryptoError.
        '''
        filepath = os.path.join(path, f'{filename}.key')
        if os.path.exists(filepath) and not allow_override:
            raise CryptoError("A key with that name already exists. Choose another name or allow override.")
        if not os.path.isdir(path):
            raise CryptoError("The key save folder does not exist. Please check the path.")
        try:
            with open(filepath, mode='wb') as file:
                file.write(key)
        except TypeError:
            raise CryptoError("Internal error: encrypted data type error.")
        except PermissionError:
            raise CryptoError("Permission denied. Cannot save to this location.")       
        except OSError as e:
            raise CryptoError(f"File write failed: {e}")
        return True

    def load_key(filepath:os.PathLike) -> bytes:
        ''' Will get the key from the given filepath. '''
        if not os.path.exists(filepath):
            raise CryptoError("The read path does not exist. Please check the folder.")

        try:
            with open(filepath, mode='rb') as file:
                return file.read()
        except PermissionError:
            raise CryptoError("Permission denied. Cannot read from this location.")
        except IsADirectoryError:
            raise CryptoError("The given path leads to a folder not a file.")
        except OSError as e:
            raise CryptoError(f"File read failed: {e}")

    def encrypt_file(in_path, out_path, key) -> None:
        ''' Encrypts a file from the given filepath with the given key and saves it to the given new path. '''
        if os.path.isdir(in_path):
            raise CryptoError("The file does not exist or is a folder. Please check the filepath.")

        try:
            f = Fernet(key)

            with open(in_path, mode='rb') as file:
                encrypted_file = f.encrypt(file.read())
            with open(out_path, mode='wb') as file:
                file.write(encrypted_file)
        except PermissionError:
            raise CryptoError("Permission denied. Cannot read or write in this location.")
        except IsADirectoryError:
            raise CryptoError("The encrypted file save path is a folder, not a file. Please check the filepath.")
        except OSError as e:
            raise CryptoError(f"File write/read failed: {e}")
        except ValueError:
            raise CryptoError('Invalid key. Make sure you loaded a valid ".key" file.')

    def decrypt_file(in_path, out_path, key) -> None: 
        ''' Decrypts a file from the given filepath with the key and saves the file '''
        if os.path.isdir(in_path):
            raise CryptoError("The file does not exist or is a folder. Please check the filepath.")

        try:
            f = Fernet(key)

            with open(in_path, mode='rb') as file:
                decrypted_file = f.decrypt(file.read())
            with open(out_path, mode='wb') as file:
                file.write(decrypted_file)
        except PermissionError:
            raise CryptoError("Permission denied. Cannot read or write in this location.")
        except IsADirectoryError:
            raise CryptoError("The decrypted file save path is a folder, not a file. Please check the filepath.")
        except OSError as e:
            raise CryptoError(f"File write/read failed: {e}")
        except ValueError:
            raise CryptoError('Invalid key. Make sure you loaded a valid ".key" file.')
        except InvalidToken:
            raise CryptoError(f'Incorrect key for the encrypted file at {in_path}. Please check file or key.')

        
# Tests
if __name__ == '__main__':
    # Key creation test
    tests_folder = os.path.join(os.getcwd(), 'tests_files',)
    try: 
        Crypto.save_key(Crypto.generate_key(), tests_folder, 'encryption',)
    except CryptoError as err:
        print('Notice: Key already exists and has not been overridden.')

    # Key loading test 
    key = Crypto.load_key(os.path.join(tests_folder, 'encryption.key'),)

    # File encryption test
    Crypto.encrypt_file(
        os.path.join(os.getcwd(), 'bg.jpg'),
        os.path.join(tests_folder, 'bg.jpg.encrypted'),
        key,
    )
    print('Successful encryption.')

    # File decryption test
    Crypto.decrypt_file(
        os.path.join(tests_folder, 'bg.jpg.encrypted'),
        os.path.join(tests_folder, 'bg-decrypted.jpg'),
        key,
    )
    print('Successful decryption.')
