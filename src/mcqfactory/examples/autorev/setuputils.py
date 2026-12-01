import csv


def store_results(results, filename):
    with open(filename, "wt") as file_out:
        csvwriter = csv.writer(file_out)
        headers = list(results[0].keys())
        csvwriter.writerow(headers)
        for register in results:
            row = [register[param] for param in headers]
            csvwriter.writerow(row)
        pass


def threshold(text):
    if "SI" in text:
        return "SI"
    elif "NO" in text:
        return "NO"
    return ""


def evaluation_gate(value, threshold=1):
    if value >= threshold:
        return "NO"
    return "SI"