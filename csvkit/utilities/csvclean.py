#!/usr/bin/env python

import sys
from os.path import splitext

import agate

from csvkit.cli import CSVKitUtility
from csvkit.cleanup import RowChecker


class CSVClean(CSVKitUtility):
    description = 'Fix common errors in a CSV file.'
    override_flags = ['H', 'L', 'date-format', 'datetime-format']

    def add_arguments(self):
        self.argparser.add_argument('--strip-whitespace', dest='strip_whitespace', action='store_true',
                                  help='Strip whitespace from all values.')
        self.argparser.add_argument('--remove-empty', dest='remove_empty', action='store_true',
                                  help='Remove rows with empty values.')
        self.argparser.add_argument('--fix-encoding', dest='fix_encoding', action='store_true',
                                  help='Attempt to fix common encoding issues.')
        self.argparser.add_argument('--replace', dest='replace', action='append', nargs=2,
                                  help='Replace all occurrences of first string with second (format: --replace old new).')

    def main(self):
        checker = RowChecker(
            strip_whitespace=self.args.strip_whitespace,
            remove_empty=self.args.remove_empty,
            fix_encoding=self.args.fix_encoding,
            replace=self.args.replace
        )

        input_file = self.input_file
        output_file = self.output_file

        with open(input_file, 'r') as f_in, open(output_file, 'w') as f_out:
            reader = agate.csv.reader(f_in)
            writer = agate.csv.writer(f_out)

            headers = next(reader)
            writer.writerow(headers)

            for row in reader:
                try:
                    cleaned_row = checker.check_row(row)
                    if cleaned_row is not None:
                        writer.writerow(cleaned_row)
                except Exception as e:
                    error_row = self._format_error_row(e)
                    writer.writerow(error_row)

    def _format_error_row(self, error):
        return ['ERROR', str(error)]


def launch_new_instance():
    utility = CSVClean()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
