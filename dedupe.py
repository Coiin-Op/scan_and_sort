import os
import hashlib
import csv
from multiprocessing import Pool, cpu_count, Manager
import time
import sys

# Configurations (Adjust paths to your environment)
BASE_DIR = r"K:\\The Library"
LOG_CSV = os.path.join(BASE_DIR, "dedupe_log.csv")
CACHE_PATH = os.path.join(BASE_DIR, "dedupe_cache.jsonl")

# Number of processes for parallel deduplication
MAX_PROCESSES = min(5, max(1, cpu_count() - 1))

# Helper functions

def get_file_hash(file_path):
    """ Generate a hash for the file to identify duplicates. """
    hash_sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        while chunk := f.read(8192):  # Read in 8KB chunks for efficiency
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()

def get_file_metadata(file_path):
    """ Get the basic metadata (size, name, last modified) of a file. """
    return {
        "name": os.path.basename(file_path),
        "size": os.path.getsize(file_path),
        "modified_time": os.path.getmtime(file_path)
    }

def dedupe_files(file_list, total_files, progress_list):
    """ Deduplicate files by comparing hashes and metadata. """
    hash_cache = {}
    metadata_cache = {}
    duplicates = []
    
    processed_files = 0  # Keep track of processed files

    # Loop through each file and process
    for file in file_list:
        # Check metadata for obvious duplicates (same name, size, timestamp)
        metadata = get_file_metadata(file)
        metadata_key = (metadata['size'], metadata['name'], metadata['modified_time'])

        if metadata_key in metadata_cache:
            # If metadata match is found, hash-check the content
            existing_file = metadata_cache[metadata_key]
            file_hash = get_file_hash(file)

            if file_hash == hash_cache.get(existing_file):
                # Found a duplicate (same hash and metadata)
                duplicates.append((file, existing_file))
        else:
            # If no metadata match, store the metadata and hash
            metadata_cache[metadata_key] = file
            hash_cache[file] = get_file_hash(file)

        processed_files += 1

        # Calculate percentage progress
        progress = (processed_files / total_files) * 100

        # Send progress to the main process
        progress_list.append(f"Processing: {processed_files}/{total_files} files. {len(duplicates)} duplicates found. ({progress:.2f}% complete)")

    return duplicates

def process_files_parallel(file_list):
    """ Process files in parallel using multiprocessing. """
    with Manager() as manager:
        progress_list = manager.list()

        # Use Pool to process files in parallel
        chunk_size = len(file_list) // MAX_PROCESSES + 1
        with Pool(processes=MAX_PROCESSES) as pool:
            results = pool.starmap(dedupe_files, [(file_list[i:i+chunk_size], len(file_list), progress_list) for i in range(0, len(file_list), chunk_size)])

        # Flatten the result from each chunk
        all_duplicates = [item for sublist in results for item in sublist]

        # Print progress updates as they arrive
        while len(progress_list) > 0:
            sys.stdout.write("\r" + progress_list.pop(0))  # Overwrite the line
            sys.stdout.flush()

        return all_duplicates

def log_duplicates(duplicates):
    """ Log duplicate files in a CSV for later reference. """
    with open(LOG_CSV, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        for duplicate, original in duplicates:
            writer.writerow([duplicate, original])

def delete_files_from_log(log_file):
    """ Read the log and delete the duplicates listed. """
    with open(log_file, 'r', newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        for row in reader:
            duplicate, original = row
            try:
                if os.path.exists(duplicate):
                    print(f"Deleting: {duplicate}")
                    os.remove(duplicate)
                else:
                    print(f"File not found: {duplicate}")
            except Exception as e:
                print(f"Error deleting {duplicate}: {e}")

# Main Function
def main():
    # Get a list of all files to process
    all_files = []
    for root, dirs, files in os.walk(BASE_DIR):
        for file in files:
            all_files.append(os.path.join(root, file))
    
    print(f"Found {len(all_files)} files to check for duplicates.")
    
    # Deduplicate files using multiprocessing
    duplicates = process_files_parallel(all_files)
    
    # Log duplicates for reference
    log_duplicates(duplicates)

    print(f"\nCompleted deduplication. {len(duplicates)} duplicates found.")
    print(f"Duplicate files are logged in {LOG_CSV}")

    # Prompt user to delete duplicates based on the log
    user_input = input("Do you want to delete all duplicates logged? (yes/no): ").strip().lower()
    if user_input == 'yes':
        delete_files_from_log(LOG_CSV)
    else:
        print("No files were deleted. You can manually delete them later.")

if __name__ == "__main__":
    main()