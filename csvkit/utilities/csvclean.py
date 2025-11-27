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
        self.argparser.add_argument('-n', '--dry-run', dest='dryrun', action='store_true',
                                    help='Do not create output files. Information about what would have been done will be printed to STDERR.')

    def main(self):
        """TODO: Implement this function"""
        checker = RowChecker()
        errors = []
        cleaned_rows = []

        try:
            table = agate.Table.from_csv(self.input_file, sniff_limit=None)
        except Exception as e:
            self.error_message('Error reading input file: %s' % e)
            return 1

        for i, row in enumerate(table.rows, start=1):
            try:
                cleaned_row = checker.check_row(row)
                cleaned_rows.append(cleaned_row)
            except Exception as e:
                errors.append({'line_number': i, 'msg': str(e), 'row': row})

        if self.args.dryrun:
            if errors:
                error_table = agate.Table([self._format_error_row(e) for e in errors])
                error_table.print_table(output=self.error_file)
            return 0

        if cleaned_rows:
            output_table = agate.Table(cleaned_rows, column_names=table.column_names)
            output_table.to_csv(self.output_file)

        return 0

    def _format_error_row(self, error):
        row = [error.line_number, error.msg]
        row.extend(error.row)

        return row


def launch_new_instance():
    utility = CSVClean()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
