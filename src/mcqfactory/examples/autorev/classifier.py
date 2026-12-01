

import os
from mcqfactory.postproc.report.tables import Table

REPORTS_PATH = "data/examples/autorev/classifier/reports/"

EXAMPLE_CSV = "data/examples/autorev/test/wp-cbx-sample1.json"

REVIEW_DATA = os.path.join(REPORTS_PATH,"out/rnd2-allusrs-dft-cbx-cmt.csv")

if __name__ == "__main__":

    table = Table.from_csv(REVIEW_DATA)

    print(table.headers())

    part = table.get_columns(["exercise", "wrong-proposed", "username"])

    print("part:" ,part.headers())
    print("rows:" ,part.count_rows())

    username ="test-user"
    user = part.filter("username", )
    print(f"rows(user:{username}):" ,user.count_rows())

    pass
