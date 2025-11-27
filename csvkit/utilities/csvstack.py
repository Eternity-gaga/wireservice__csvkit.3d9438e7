#!/usr/bin/env python

import os

import agate

from csvkit.cli import CSVKitUtility, make_default_headers


class CSVStack(CSVKitUtility):
    description = (
        'Stack up the rows from multiple CSV files, optionally adding a grouping value.'
        )
    override_flags = ['f', 'K', 'L', 'date-format', 'datetime-format']

    def add_arguments(self):
        self.argparser.add_argument(
            'files', metavar='FILE', nargs='+',
            help='The CSV files to operate on. If omitted, will accept input on STDIN.')
        self.argparser.add_argument(
            '-g', '--group-name', dest='group_name',
            help='The name of the grouping column to be added.')
        self.argparser.add_argument(
            '--skip-lines', dest='skip_lines', type=int, default=0,
            help='The number of initial lines to skip before the header row.')

    def main(self):
        if self.additional_input_expected():
            self.argparser.error('You must provide at least one file when not using pipes.')

        tables = []
        for filename in self.args.files:
            table = agate.Table.from_csv(
                filename,
                skip_lines=self.args.skip_lines,
                **self.reader_kwargs
            )
            if self.args.group_name:
                table = table.add_column(agate.Text(), self.args.group_name, [os.path.basename(filename)] * len(table.rows))
            tables.append(table)

        stacked = agate.Table.merge(tables)
        stacked.to_csv(self.output_file, **self.writer_kwargs)


def launch_new_instance():
    utility = CSVStack()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
