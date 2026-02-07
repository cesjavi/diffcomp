import sys
import os
import filecmp
import difflib

def is_text_file(filepath):
    """Check if a file appears to be text."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            f.read(1024)
        return True
    except UnicodeDecodeError:
        return False
    except Exception:
        return False

def compare_folders(dir1, dir2):
    """
    Compare two directories and return a dictionary with the results.
    """
    dcmp = filecmp.dircmp(dir1, dir2)
    return collect_diff_data(dcmp)

def collect_diff_data(dcmp):
    """
    recursively collect diff data
    """
    result = {
        'left': dcmp.left,
        'right': dcmp.right,
        'left_only': dcmp.left_only,
        'right_only': dcmp.right_only,
        'diff_files': dcmp.diff_files,
        'subdirs': {}
    }
    
    for sub_name, sub_dcmp in dcmp.subdirs.items():
        result['subdirs'][sub_name] = collect_diff_data(sub_dcmp)
        
    return result

def get_file_diff(path1, path2):
    """
    Get the unified diff for two files. Returns None if binary or error.
    """
    if not (is_text_file(path1) and is_text_file(path2)):
        return None
        
    try:
        with open(path1, 'r', encoding='utf-8') as f1, open(path2, 'r', encoding='utf-8') as f2:
            diff = difflib.unified_diff(
                f1.readlines(),
                f2.readlines(),
                fromfile=path1,
                tofile=path2,
            )
            return "".join(diff)
    except Exception:
        return None

def print_diff(diff_data):
    # Print unique files
    if diff_data['left_only']:
        print(f"Files only in {diff_data['left']}:")
        for f in diff_data['left_only']:
            print(f"\t{f}")

    if diff_data['right_only']:
        print(f"Files only in {diff_data['right']}:")
        for f in diff_data['right_only']:
            print(f"\t{f}")

    # Print differing files
    if diff_data['diff_files']:
        print(f"Files differing in {diff_data['left']} and {diff_data['right']}:")
        for f in diff_data['diff_files']:
            print(f"\t{f}")
            # Show diff
            path1 = os.path.join(diff_data['left'], f)
            path2 = os.path.join(diff_data['right'], f)
            
            diff_text = get_file_diff(path1, path2)
            if diff_text is not None:
                print(diff_text)
            else:
                 print("\t(Binary files differ)")

    # Recurse
    for sub_data in diff_data['subdirs'].values():
        print_diff(sub_data)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python folder_diff.py <folder1> <folder2>")
        sys.exit(1)

    folder1 = sys.argv[1]
    folder2 = sys.argv[2]

    if not os.path.isdir(folder1):
        print(f"Error: {folder1} is not a directory")
        sys.exit(1)

    if not os.path.isdir(folder2):
        print(f"Error: {folder2} is not a directory")
        sys.exit(1)

    diff_results = compare_folders(folder1, folder2)
    print_diff(diff_results)
