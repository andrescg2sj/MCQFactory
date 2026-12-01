import csv


def results_count(evaluation : dict):
    """
    results_count: count the number of results
    input: evaluation: dictionary that associates the user names with the values of the evaluation "0" or "1"
    output: number of errors detected
    """
    count = 0
    for name, value in evaluation.items():
        count += int(value)
    return count


def load_error_results(filename):
    """
    load_results: load results from a CSV file
    input: filename: name of the CSV file
    output: dictionary of dictionaries. The keys are the references (paths) to the exercises,
        and the values are dictionaries that associate the user names with the values of the evaluation (SI/NO)
    """
    with open(filename, "rt") as file_in:
        csvreader = csv.DictReader(file_in)
        number_of_columns = len(csvreader.fieldnames)
        data_fields = (number_of_columns - 1 )/2
        user_names = csvreader.fieldnames[-data_fields:]

        results = {}
        for row in csvreader:
            data = {}
            ref_path = row["exercise"]

            for name in user_names:
                if(row[name] == "1"):
                    index = csvreader.fieldnames.index(name)
                    key = "data" + str(index)
                    data[name] = row[key]
            #items.append(data)
            results[ref_path] = data
        return results
    


def load_simple_checkbox_results(filename, fieldname):
    """
    load_results: load results from a CSV file
    input: filename: name of the CSV file
              fieldname: name of the field to be extracted
    output: dictionary that associates the references (paths) to the exercises with the values of the field.
    """
    with open(filename, "rt") as file_in:
        csvreader = csv.DictReader(file_in)

        results = {}
        for row in csvreader:
            ref_path = row["exercise"]
            results[ref_path] = int(row[fieldname])
        return results  