from pathlib import Path

from download import download_audio_from_youtube


def main():
    
    print("\nChoose an option:\n")
    print("1. Enter a single YouTube URL")
    print("2. Load URLs from a text file")
    print("3. Exit program")
    choice = input("\nEnter your choice: ").strip()

    match choice:
        case "1":
            url = input("Enter the YouTube URL: ").strip()
            if not url:
                print("No URL was entered.")
                main()
                return
            urls = [url]
        case "2":
            file_path = input("Enter the path to the URL text file: ").strip().strip('"')
            if not file_path:
                print("No file path was entered.")
                main()
                return

            path = Path(file_path).expanduser()
            try:
                urls = [
                    line.strip()
                    for line in path.read_text(encoding="utf-8").splitlines()
                    if line.strip()
                ]
            except OSError as error:
                print(f"Could not read {path}: {error}")
                main()
                return

            if not urls:
                print(f"No URLs found in {path}.")
                main()
                return
        case "3":
            print("Exiting program.")
            return
        case _:
            print("Invalid option. Enter 1, 2 or 3.")
            main()
            return

    download_audio_from_youtube(urls)
    print("\n\n-- SP2LA Youtube Audio Downloader --")
    main()


if __name__ == "__main__":
    print("\n-- SP2LA Youtube Audio Downloader --")
    main()
