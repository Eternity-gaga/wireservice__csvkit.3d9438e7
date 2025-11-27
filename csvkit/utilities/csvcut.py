#!/usr/bin/env python

"""
csvcut is originally the work of eminent hackers Joe Germuska and Aaron Bycoffe.

This code is forked from:
https://gist.github.com/561347/9846ebf8d0a69b06681da9255ffe3d3f59ec2c97

Used and modified with permission.
"""

import agate

from csvkit.cli import CSVKitUtility


class CSVCut(CSVKitUtility):
    description = 'Filter and truncate CSV files. Like the Unix "cut" command, but for tabular data.'
    override_flags = ['L', 'date-format', 'datetime-format']

    def add_arguments(self):
        self.argparser.add_argument('-n', '--names', dest='names_only', action='store_true',
                                    help='Display column names and indices from the input CSV and exit.')
        self.argparser.add_argument('-c', '--columns', dest='columns',
                                    help='A comma separated list of column indices or names to be extracted. Defaults to all columns.')
        self.argparser.add_argument('-C', '--not-columns', dest='not_columns',
                                    help='A comma separated list of column indices or names to be excluded. Defaults to no columns.')
        self.argparser.add_argument('-x', '--delete-empty-rows', dest='delete_empty', action='store_true',
                                    help='After cutting, delete rows which are completely empty.')

    def main(self):
        """TODO: Implement this function"""
        if self.args.names_only:
            self.print_column_names()
            return

        rows = agate.csv.reader(self.input_file, **self.reader_kwargs)
    
        column_indices = []
        if self.args.columns:
            column_names = self.args.columns.split(',')
            column_indices = self.get_column_indices(column_names)
        elif self.args.not_columns:
            column_names = self.args.not_columns.split(',')
            exclude_indices = self.get_column_indices(column_names)
            column_indices = [i for i in range(len(self.column_names)) if i not in exclude_indices]
        else:
            column_indices = list(range(len(self.column_names)))

        output = agate.csv.writer(self.output_file, **self.writer_kwargs)
    
        for row in rows:
            filtered_row = [row[i] for i in column_indices]
        
            if self.args.delete_empty:
                if any(field.strip() for field in filtered_row):
                    output.writerow(filtered_row)
            else:
                output.writerow(filtered_row)


def launch_new_instance():
    utility = CSVCut()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
