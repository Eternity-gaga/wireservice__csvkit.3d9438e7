#!/usr/bin/env python

import agate

from csvkit.cli import CSVKitUtility


class CSVLook(CSVKitUtility):
    description = 'Render a CSV file in the console as a Markdown-compatible, fixed-width table.'
    buffers_input = True

    def add_arguments(self):
        """TODO: Implement this function"""
        self.argparser.add_argument('--max-rows', dest='max_rows', type=int,
                                  help='The maximum number of rows to display.')
        self.argparser.add_argument('--max-columns', dest='max_columns', type=int,
                                  help='The maximum number of columns to display.')
        self.argparser.add_argument('--max-column-width', dest='max_column_width', type=int,
                                  help='The maximum width of columns to display.')
        self.argparser.add_argument('--skip-lines', dest='skip_lines', type=int, default=0,
                                  help='The number of initial lines to skip before parsing.')
        self.argparser.add_argument('--sniff-limit', dest='sniff_limit', type=int,
                                  help='Limit CSV dialect sniffing to the specified number of bytes.')
        self.argparser.add_argument('-n', '--line-numbers', dest='line_numbers', action='store_true',
                                  help='Include line numbers in the output.')

    def main(self):
        table = agate.Table.from_csv(
            self.input_file,
            skip_lines=self.args.skip_lines,
            sniff_limit=self.args.sniff_limit,
            column_types=self.get_column_types(),
            line_numbers=self.args.line_numbers,
            **self.reader_kwargs
        )

        table.print_table(
            output=self.output_file,
            max_rows=self.args.max_rows,
            max_columns=self.args.max_columns,
            max_column_width=self.args.max_column_width
        )


def launch_new_instance():
    utility = CSVLook()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
