#!/usr/bin/env python

import re
from argparse import FileType

import agate

from csvkit.cli import CSVKitUtility
from csvkit.grep import FilteringCSVReader


class CSVGrep(CSVKitUtility):
    description = 'Search CSV files. Like the Unix "grep" command, but for tabular data.'
    override_flags = ['L', 'date-format', 'datetime-format']

    def add_arguments(self):
        self.argparser.add_argument('-n', '--names', dest='names_only', action='store_true',
                                    help='Display column names and indices from the input CSV and exit.')
        self.argparser.add_argument('-c', '--columns', dest='columns',
                                    help='A comma separated list of column indices or names to be searched.')
        self.argparser.add_argument('-m', '--match', dest="pattern", action='store',
                                    help='The string to search for.')
        self.argparser.add_argument('-r', '--regex', dest='regex', action='store',
                                    help='If specified, must be followed by a regular expression which will be tested against the specified columns.')
        self.argparser.add_argument('-f', '--file', dest='matchfile', type=FileType('r'), action='store',
                                    help='If specified, must be the path to a file. For each tested row, if any line in the file (stripped of line separators) is an exact match for the cell value, the row will pass.')
        self.argparser.add_argument('-i', '--invert-match', dest='inverse', action='store_true',
                                    help='If specified, select non-matching instead of matching rows.')

    def main(self):
        """TODO: Implement this function"""
        if self.args.names_only:
            self.print_column_names()
            return

        if not (self.args.pattern or self.args.regex or self.args.matchfile):
            self.argparser.error('You must specify at least one of -m/--match, -r/--regex or -f/--file.')

        reader = agate.csv.reader(self.input_file, **self.reader_kwargs)
        writer = agate.csv.writer(self.output_file, **self.writer_kwargs)

        if self.args.columns:
            column_ids = parse_column_identifiers(
                self.args.columns,
                reader.next(),
                self.args.zero_based
            )
        else:
            column_ids = None

        if self.args.matchfile:
            patterns = [line.strip() for line in self.args.matchfile]
            self.args.matchfile.close()
        else:
            patterns = None

        filtering_reader = FilteringCSVReader(
            reader,
            patterns=patterns,
            regex=self.args.regex,
            match=self.args.pattern,
            columns=column_ids,
            inverse=self.args.inverse,
            zero_based=self.args.zero_based
        )

        writer.writerow(next(filtering_reader))  # Write headers
        writer.writerows(filtering_reader)


def launch_new_instance():
    utility = CSVGrep()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
