import os


def merge_txt_files(input_folder, output_file_path):
    """Walks the scraped unit directory tree and merges all text files into one corpus."""
    with open(output_file_path, "a", encoding="utf-8", errors="ignore") as output_file:
        for foldername, _, filenames in os.walk(input_folder):
            clean_foldername = foldername.replace(",", "")

            for filename in filenames:
                clean_filename = filename.replace(",", "")
                file_path = os.path.join(clean_foldername, clean_filename)

                if os.path.exists(file_path):
                    print("Reading file:", file_path)
                    with open(
                        file_path, "r", encoding="utf-8", errors="ignore"
                    ) as input_file:
                        content = input_file.read()
                        output_file.write(content)
                else:
                    print("File not found:", file_path)


if __name__ == "__main__":
    input_folder = "project"
    output_file = "output.txt"
    merge_txt_files(input_folder, output_file)
