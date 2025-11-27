#!/usr/bin/env python

import agate

from csvkit.cli import CSVKitUtility, parse_column_identifiers


class CSVSort(CSVKitUtility):
    description = (
        'Sort CSV files. Like the Unix "sort" command, but for tabular data.')
    buffers_input = True

    def add_arguments(self):
        self.argparser.add_argument(
            '-c', '--columns', dest='columns',
            help='Columns to sort by. Can be either column names or indices.')
        self.argparser.add_argument(
            '-r', '--reverse', dest='reverse',
            action='store_true',
            help='Sort in descending order.')
        self.argparser.add_argument(
            '--case-sensitive', dest='case_sensitive',
            action='store_true',
            help='Sort case-sensitively.')
        self.argparser.add_argument(
            '--nulls-first', dest='nulls_first',
            action='store_true',
            help='Sort nulls before other values.')

    def main(self):
        if self.args.columns is None:
            self.argparser.error('You must specify at least one column to sort by using -c.')

        column_ids = parse_column_identifiers(
            self.args.columns, self.input_file.column_names, self.args.zero_based)

        table = self.input_file

        for column_id in reversed(column_ids):
            column_name = table.column_names[column_id]
            table = table.order_by(
                column_name,
                reverse=self.args.reverse,
                case_sensitive=self.args.case_sensitive,
                nulls_first=self.args.nulls_first)

        table.to_csv(self.output_file)


def launch_new_instance():
    utility = CSVSort()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
