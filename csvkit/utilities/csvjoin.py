#!/usr/bin/env python

import agate

from csvkit.cli import CSVKitUtility, match_column_identifier


class CSVJoin(CSVKitUtility):
    description = 'Execute a SQL-like join to merge CSV files on a specified column or columns.'
    epilog = 'Note that the join operation requires reading all files into memory. Don\'t try this on very large files.'
    override_flags = ['f']

    def add_arguments(self):
        self.argparser.add_argument(metavar="FILE", nargs='*', dest='input_paths', default=['-'],
                                    help='The CSV files to operate on. If only one is specified, it will be copied to STDOUT.')
        self.argparser.add_argument('-c', '--columns', dest='columns',
                                    help='The column name(s) on which to join. Should be either one name (or index) or a comma-separated list with one name (or index) for each file, in the same order that the files were specified. May also be left unspecified, in which case the two files will be joined sequentially without performing any matching.')
        self.argparser.add_argument('--outer', dest='outer_join', action='store_true',
                                    help='Perform a full outer join, rather than the default inner join.')
        self.argparser.add_argument('--left', dest='left_join', action='store_true',
                                    help='Perform a left outer join, rather than the default inner join. If more than two files are provided this will be executed as a sequence of left outer joins, starting at the left.')
        self.argparser.add_argument('--right', dest='right_join', action='store_true',
                                    help='Perform a right outer join, rather than the default inner join. If more than two files are provided this will be executed as a sequence of right outer joins, starting at the right.')
        self.argparser.add_argument('-y', '--snifflimit', dest='sniff_limit', type=int,
                                    help='Limit CSV dialect sniffing to the specified number of bytes. Specify "0" to disable sniffing entirely.')
        self.argparser.add_argument('-I', '--no-inference', dest='no_inference', action='store_true',
                                    help='Disable type inference when parsing CSV input.')

    def main(self):
        """Execute a SQL-like join to merge CSV files on a specified column or columns."""
        if len(self.args.input_paths) < 2:
            self.argparser.error('You must specify at least two files to join.')

        tables = []
        for path in self.args.input_paths:
            table = agate.Table.from_csv(
                path,
                sniff_limit=self.args.sniff_limit,
                column_types=self.get_column_types(),
                line_numbers=self.args.line_numbers,
                **self.reader_kwargs
            )
            tables.append(table)

        if len(tables) < 2:
            self.argparser.error('You must specify at least two files to join.')

        join_columns = None
        if self.args.columns:
            join_columns = self._parse_join_column_names(self.args.columns)
            if len(join_columns) == 1:
                join_columns = join_columns * len(tables)
            elif len(join_columns) != len(tables):
                self.argparser.error('Number of join columns must match number of files.')

        result = tables[0]
        for i, table in enumerate(tables[1:]):
            if join_columns:
                left_key = join_columns[i]
                right_key = join_columns[i+1]
            else:
                left_key = right_key = None

            if self.args.outer_join:
                result = result.join(
                    table,
                    left_key,
                    right_key,
                    join_type=agate.JoinType.FULL_OUTER
                )
            elif self.args.left_join:
                result = result.join(
                    table,
                    left_key,
                    right_key,
                    join_type=agate.JoinType.LEFT_OUTER
                )
            elif self.args.right_join:
                result = result.join(
                    table,
                    left_key,
                    right_key,
                    join_type=agate.JoinType.RIGHT_OUTER
                )
            else:
                result = result.join(
                    table,
                    left_key,
                    right_key,
                    join_type=agate.JoinType.INNER
                )

        result.to_csv(self.output_file, **self.writer_kwargs)

    def _parse_join_column_names(self, join_string):
        """
        Parse a list of join columns.
        """
        return list(map(str.strip, join_string.split(',')))


def launch_new_instance():
    utility = CSVJoin()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
