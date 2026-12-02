# Mini Project Report: Text File Analyzer

## 1. Problem Statement
Manual inspection of text files to gather statistics, locate specific words, count frequencies, and extract contact email addresses is slow and error-prone. This project builds a menu-driven Python application that reads a plain-text file, safely creates user-named backups, performs normalized word analysis, extracts email IDs using regular expressions, and exports a timestamped summary report without altering the original file.

## 2. Method
The application follows a modular, object-oriented design using only the Python standard library:
- **User-Defined Module (`text_utils.py`):** Encapsulates text-processing logic. Email IDs are matched via the regular expression `[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}` using the `re` module. Before tokenizing words, emails are stripped out, tokens are lowercased, and surrounding punctuation is removed using `string.punctuation`. Frequencies are stored in a dictionary and sorted with `(-count, word)` to extract the top five words deterministically.
- **Core Class & Interface (`main.py`):** The `TextFileAnalyzer` class manages file loading, analysis methods, backup creation, and report export using `datetime.now()` for timestamps. An overwrite guard compares absolute file paths (`os.path.abspath`) to guarantee the original file is never overwritten.
- **Exception Handling:** Handles `FileNotFoundError` for missing files, a custom `EmptyFileError` for blank files, and `ValueError` for invalid menu selections or overwrite attempts.

## 3. Results
The program was tested against three scenarios:
1. **Normal File (`sample.txt`):** Accurately counted 6 lines, 47 cleaned words, and 370 characters (including spaces and newlines); listed 39 sorted unique words; identified the top 5 frequent words (`and: 3`, `for: 3`, `python: 3`, `easy: 2`, `is: 2`); matched case-insensitive word searches (`Python` -> 3 times); extracted all 3 email IDs; created `sample_backup.txt`; and exported `report.txt`.
2. **Empty File (`empty.txt`):** Raised and handled `EmptyFileError`, informing the user without crashing.
3. **Missing File & Invalid Input:** Gracefully caught `FileNotFoundError` for non-existent paths, rejected invalid menu choices (`9`, `abc`) with a clear prompt, and blocked attempts to overwrite `sample.txt`.

## 4. Conclusion
The Text File Analyzer satisfies all functional and technical requirements cleanly. Separating text-processing utilities into `text_utils.py` and file-management state into `TextFileAnalyzer` keeps the code maintainable, testable, and easy to extend with features such as CSV export or stop-word filtering.