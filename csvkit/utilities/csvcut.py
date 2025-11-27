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
    description = (
        'Filter and truncate CSV files. Like the Unix "cut" command, but for tabular data.'
        )
    override_flags = ['L', 'date-format', 'datetime-format']

    def add_arguments(self):
        self.argparser.add_argument(
            '-n', '--names', dest='names_only', action='store_true',
            help='Display column names and indices from the input CSV and exit.'
        )
        self.argparser.add_argument(
            '-c', '--columns', dest='columns',
            help='A comma separated list of column indices or names to be extracted.'
        )
        self.argparser.add_argument(
            '-C', '--not-columns', dest='not_columns',
            help='A comma separated list of column indices or names to be excluded.'
        )
        self.argparser.add_argument(
            '-x', '--delete-empty-rows', dest='delete_empty', action='store_true',
            help='After cutting, delete rows which are completely empty.'
        )

    def main(self):
        if self.args.names_only:
            reader = agate.csv.reader(self.input_file, **self.reader_kwargs)
            for i, column in enumerate(next(reader)):
                self.output_file.write(f'{i}: {column}\n')
            return

        kwargs = dict(list(self.reader_kwargs.items()) + [('column_types', self.get_column_types())])
        table = agate.Table.from_csv(self.input_file, **kwargs)

        if self.args.columns or self.args.not_columns:
            column_ids = []
            
            if self.args.columns:
                column_ids = self.args.columns.split(',')
            
            if self.args.not_columns:
                not_columns = self.args.not_columns.split(',')
                all_columns = table.column_names
                column_ids = [
                    str(i) for i, name in enumerate(all_columns)
                    if name not in not_columns and str(i) not in not_columns
                ]
            
            try:
                table = table.select(column_ids)
            except KeyError:
                raise ValueError('One or more specified columns do not exist.')

        if self.args.delete_empty:
            table = table.where(lambda row: any(row.values()))

        table.to_csv(self.output_file)


def launch_new_instance():
    utility = CSVCut()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
