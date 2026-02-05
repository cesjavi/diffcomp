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
    dcmp = filecmp.dircmp(dir1, dir2)
    print_diff(dcmp)

def print_diff(dcmp):
    # Print unique files
    if dcmp.left_only:
        print(f"Files only in {dcmp.left}:")
        for f in dcmp.left_only:
            print(f"\t{f}")

    if dcmp.right_only:
        print(f"Files only in {dcmp.right}:")
        for f in dcmp.right_only:
            print(f"\t{f}")

    # Print differing files
    if dcmp.diff_files:
        print(f"Files differing in {dcmp.left} and {dcmp.right}:")
        for f in dcmp.diff_files:
            print(f"\t{f}")
            # Show diff
            path1 = os.path.join(dcmp.left, f)
            path2 = os.path.join(dcmp.right, f)

            if is_text_file(path1) and is_text_file(path2):
                with open(path1, 'r', encoding='utf-8') as f1, open(path2, 'r', encoding='utf-8') as f2:
                    diff = difflib.unified_diff(
                        f1.readlines(),
                        f2.readlines(),
                        fromfile=path1,
                        tofile=path2,
                    )
                    for line in diff:
                        print(line, end='')
                    print() # Ensure newline after diff
            else:
                print("\t(Binary files differ)")

    # Recurse
    for sub_dcmp in dcmp.subdirs.values():
        print_diff(sub_dcmp)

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

    compare_folders(folder1, folder2)
