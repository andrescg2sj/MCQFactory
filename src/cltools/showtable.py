import csv
import sys

from mcqfactory.utils.text.basic import unescape


def main():
    if len(sys.argv) < 2:
        print("Usage: python showtable.py <csv_filename> [row_number] [column_number]")
        sys.exit(1)

    csv_filename = sys.argv[1]
    row_number = int(sys.argv[2]) if len(sys.argv) > 2 else None
    column_number = int(sys.argv[3]) if len(sys.argv) > 3 else None

    try:
        with open(csv_filename, newline='', encoding='utf-8') as csvfile:
            reader = list(csv.reader(csvfile))
            
            if row_number is not None:
                if row_number < 0 or row_number >= len(reader):
                    print(f"Error: Row number {row_number} is out of range.")
                    sys.exit(1)
                if column_number is not None:
                    if column_number < 0 or column_number >= len(reader[row_number]):
                        print(f"Error: Column number {column_number} is out of range.")
                        sys.exit(1)
                    print(unescape(reader[row_number][column_number]))
                else:
                    print(','.join(reader[row_number]))
            else:
                print("Error: Please provide a row number.")
                sys.exit(1)
    except FileNotFoundError:
        print(f"Error: File '{csv_filename}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()