#!/usr/bin/env python

import agate

from csvkit.cli import CSVKitUtility, parse_column_identifiers


class CSVSort(CSVKitUtility):
    description = 'Sort CSV files. Like the Unix "sort" command, but for tabular data.'
    buffers_input = True

    def add_arguments(self):
        """TODO: Implement this function"""
        self.argparser.add_argument(
            '-n', '--names-only',
            dest='names_only',
            action='store_true',
            help='Display column names and indices from the input CSV and exit.'
        )
        self.argparser.add_argument(
            '-c', '--columns',
            dest='columns',
            type=str,
            help='A comma separated list of column indices, names or ranges to sort by, e.g. "1,id,3-5". Defaults to all columns.'
        )
        self.argparser.add_argument(
            '-r', '--reverse',
            dest='reverse',
            action='store_true',
            help='Sort in descending order.'
        )
        self.argparser.add_argument(
            '--skip-lines',
            dest='skip_lines',
            type=int,
            default=0,
            help='The number of lines to skip at the beginning of the input file.'
        )
        self.argparser.add_argument(
            '--sniff-limit',
            dest='sniff_limit',
            type=int,
            default=None,
            help='Limit CSV dialect sniffing to the specified number of bytes.'
        )

    def main(self):
        if self.args.names_only:
            self.print_column_names()
            return

        table = agate.Table.from_csv(
            self.input_file,
            skip_lines=self.args.skip_lines,
            sniff_limit=self.args.sniff_limit,
            column_types=self.get_column_types(),
            **self.reader_kwargs
        )

        column_ids = parse_column_identifiers(
            self.args.columns,
            table.column_names,
            self.get_column_offset()
        )

        table = table.order_by(column_ids, reverse=self.args.reverse)
        table.to_csv(self.output_file, **self.writer_kwargs)


def launch_new_instance():
    utility = CSVSort()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
