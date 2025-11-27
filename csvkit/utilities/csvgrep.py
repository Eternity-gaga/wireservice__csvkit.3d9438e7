#!/usr/bin/env python

import re
from argparse import FileType

import agate

from csvkit.cli import CSVKitUtility
from csvkit.grep import FilteringCSVReader


class CSVGrep(CSVKitUtility):
    description = (
        'Search CSV files. Like the Unix "grep" command, but for tabular data.'
        )
    override_flags = ['L', 'date-format', 'datetime-format']

    def add_arguments(self):
        self.argparser.add_argument(
            '-c', '--columns', dest='columns',
            help='The column to search. Multiple columns can be specified as comma-separated list.')
        self.argparser.add_argument(
            '-m', '--match', dest='match', action='store_true',
            help='Match the pattern exactly (whole cell).')
        self.argparser.add_argument(
            '-r', '--regex', dest='regex', action='store_true',
            help='Treat pattern as a regular expression.')
        self.argparser.add_argument(
            '-i', '--invert-match', dest='invert_match', action='store_true',
            help='Select non-matching rows.')
        self.argparser.add_argument(
            '-n', '--names-only', dest='names_only', action='store_true',
            help='Output only the names of the matching columns.')
        self.argparser.add_argument(
            '-f', '--file', dest='file', type=FileType('r'),
            help='Read patterns from a file, one per line.')
        self.argparser.add_argument(
            'pattern', nargs='?',
            help='The pattern to search for.')
        self.argparser.add_argument(
            'file', nargs='?', type=FileType('r'),
            help='The CSV file to operate on. If omitted, will accept input on STDIN.')

    def main(self):
        if self.args.file and self.args.pattern:
            self.argparser.error('You must specify either a pattern or a pattern file, not both.')
        if not self.args.file and not self.args.pattern:
            self.argparser.error('You must specify a pattern or a pattern file.')

        patterns = []
        if self.args.file:
            patterns = [line.strip() for line in self.args.file]
        else:
            patterns = [self.args.pattern]

        if self.args.names_only and not self.args.columns:
            self.argparser.error('--names-only requires --columns')

        reader_kwargs = {
            'patterns': patterns,
            'columns': self.args.columns.split(',') if self.args.columns else None,
            'exact_match': self.args.match,
            'regex': self.args.regex,
            'inverse': self.args.invert_match,
            'names_only': self.args.names_only,
        }

        input_file = self.args.file if self.args.file else self.input_file
        reader = FilteringCSVReader(input_file, **reader_kwargs)

        if self.args.names_only:
            if self.args.columns:
                print(','.join(self.args.columns.split(',')))
        else:
            output = agate.csv.writer(self.output_file, **self.writer_kwargs)
            output.writerows(reader)


def launch_new_instance():
    utility = CSVGrep()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
