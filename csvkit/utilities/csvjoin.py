#!/usr/bin/env python

import agate

from csvkit.cli import CSVKitUtility, match_column_identifier


class CSVJoin(CSVKitUtility):
    description = (
        'Execute a SQL-like join to merge CSV files on a specified column or columns.'
        )
    epilog = (
        "Note that the join operation requires reading all files into memory. Don't try this on very large files."
        )
    override_flags = ['f']

    def add_arguments(self):
        self.argparser.add_argument(
            '--left', dest='left_filename',
            help='The left CSV file to join.'
        )
        self.argparser.add_argument(
            '--right', dest='right_filename',
            help='The right CSV file to join.'
        )
        self.argparser.add_argument(
            '--join', dest='join_columns',
            help='The column(s) to join on. If joining on multiple columns, separate with commas.'
        )
        self.argparser.add_argument(
            '--outer', dest='outer_join', action='store_true',
            help='Perform a full outer join (default is inner join).'
        )
        self.argparser.add_argument(
            '--left-outer', dest='left_outer', action='store_true',
            help='Perform a left outer join (default is inner join).'
        )
        self.argparser.add_argument(
            '--right-outer', dest='right_outer', action='store_true',
            help='Perform a right outer join (default is inner join).'
        )

    def main(self):
        if not self.args.left_filename or not self.args.right_filename:
            self.argparser.error('You must specify both left and right files to join.')

        if not self.args.join_columns:
            self.argparser.error('You must specify columns to join on.')

        left_table = agate.Table.from_csv(self.args.left_filename)
        right_table = agate.Table.from_csv(self.args.right_filename)

        join_columns = self._parse_join_column_names(self.args.join_columns)

        if self.args.outer_join:
            joined = left_table.join(
                right_table,
                join_columns,
                join_columns,
                'outer'
            )
        elif self.args.left_outer:
            joined = left_table.join(
                right_table,
                join_columns,
                join_columns,
                'left'
            )
        elif self.args.right_outer:
            joined = left_table.join(
                right_table,
                join_columns,
                join_columns,
                'right'
            )
        else:
            joined = left_table.join(
                right_table,
                join_columns,
                join_columns
            )

        joined.to_csv(self.output_file, **self.writer_kwargs)

    def _parse_join_column_names(self, join_string):
        """
        Parse a list of join columns.
        """
        return [col.strip() for col in join_string.split(',')]


def launch_new_instance():
    utility = CSVJoin()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
