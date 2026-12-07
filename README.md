# 📝 Git Repository Analysis Thesis Project

This project was developed as part of a **thesis project** and analyzes one or more Git repositories, generating structured data in **JSON** and then **charts and statistics**.
The analysis uses the [PyDriller](https://pydriller.readthedocs.io/) library, a tool for mining the history of Git repositories.

---

## 🚀 Main Features

✅ Reads the repositories listed in a text file and checks that every URL answers
✅ Writes one JSON file per repository (commits, authors, dates, and the commits that touch a given kind of file)
✅ Turns all the JSON files into charts, saved in a PDF, for the *before*, *after* and *nearest* time strategies
✅ Safe to run: an existing output folder is deleted **only after you confirm**, unreachable URLs and empty repositories are skipped, and one broken repository does not stop the others

---

## 📂 Project Structure

- **Estra1.py** – Extraction used by the analysis: for every repository it saves the commits that touch a `README` file
- **ESTRAZIONE.py** – Generalised extraction: you choose the word to look for in the file names (not only `readme`) and it reads each repository only once
- **Ispeziona_git.py** – Reads the JSON files written by `Estra1.py` and produces the charts (PDF)
- **test.txt** – The list of Git repository URLs to analyze (one per line)
- **Grafici_before.pdf, Grafici_after.pdf, Grafici_nearest.pdf** – The resulting charts for the three strategies
- **test_extraction.py** – Automated tests for `ESTRAZIONE.py`

> ℹ️ `Ispeziona_git.py` works with the output of `Estra1.py`. The JSON of `ESTRAZIONE.py` uses different key names (`SELECTED_commits` instead of `README_commits`).

---

## ⚙️ Requirements

- **Python 3.8+**
- Install the libraries: `pip install pydriller requests pandas matplotlib numpy`
- `git` installed (PyDriller clones the repositories)

---

## 💡 How to Run the Project

1. **Preparation** – Put the repository URLs in `test.txt`, one per line.

2. **Extract the JSON data**
   - `python Estra1.py test.txt json_output`
   - or, to choose the word to look for in file names: `python ESTRAZIONE.py test.txt json_output readme`

   Without arguments both scripts ask for them. Add `--yes` to `ESTRAZIONE.py` to skip the question about an existing output folder.

3. **Create the charts** – `python Ispeziona_git.py json_output before` (the second argument is the strategy: `before`, `after` or `nearest`)

⚠️ Always run the scripts in this order: `Ispeziona_git.py` needs the JSON files that the extraction creates.

To run the tests: `python -m unittest -v`

---

## 📌 Usage Tips

- Check that `test.txt` contains valid and accessible repository URLs.
- Cloning many repositories takes time and disk space.

---

## ✨ Possible Future Improvements

1. Export the data to other formats (Excel, databases)
2. A graphical interface to make the scripts easier to use
3. Make `Ispeziona_git.py` read the output of `ESTRAZIONE.py` too

---

## 📬 Contact & Support

For questions, suggestions, or collaboration requests, feel free to contact me:

📧 **luca.linari@gmail.com**
