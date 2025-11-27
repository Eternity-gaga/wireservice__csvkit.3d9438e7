#!/usr/bin/env python

import agate

from csvkit.cli import CSVKitUtility


class CSVLook(CSVKitUtility):
    description = (
        'Render a CSV file in the console as a Markdown-compatible, fixed-width table.'
        )
    buffers_input = True

    def add_arguments(self):
        """Add command-line arguments for controlling table formatting."""
        self.argparser.add_argument('--max-rows', dest='max_rows', type=int,
                                  help='The maximum number of rows to display before truncating the output.')
        self.argparser.add_argument('--max-columns', dest='max_columns', type=int,
                                  help='The maximum number of columns to display before truncating the output.')
        self.argparser.add_argument('--max-column-width', dest='max_column_width', type=int,
                                  help='Truncate all columns to at most this width.')

    def main(self):
        """Read input CSV and print as formatted table."""
        table = agate.Table.from_csv(self.input_file, **self.reader_kwargs)
        
        # Apply any truncation options
        if self.args.max_rows:
            table = table.limit(self.args.max_rows)
        if self.args.max_columns:
            table = table.limit(columns=self.args.max_columns)
            
        # Print the table with Markdown formatting
        table.print_table(max_column_width=self.args.max_column_width, output=self.output_file)


def launch_new_instance():
    utility = CSVLook()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
